"""Executa o pipeline completo e define o formato de ``resultado_framework.json``."""
import hashlib
import platform
from collections import defaultdict
from dataclasses import asdict, dataclass, is_dataclass

import matplotlib
import numpy as np
import pandas as pd

from lentes.comum.caminhos import CAMINHO_VENDAS, ENTRADAS
from lentes.comum.dados import carregar_registros, ler_json
from lentes.framework import apriori, cenarios
from lentes.framework.ahp import Hierarquia, Matriz, montar_hierarquia
from lentes.framework.parametros import (
    CONFIANCA_MINIMA,
    CORTES_LIFT,
    CRITERIOS,
    SUPORTE_MINIMO,
    TOTAL_CLASSE_A,
    TOTAL_REGISTROS,
)
from lentes.framework.produtos import (
    Agregado,
    Produto,
    agregar_por,
    agregar_produtos,
    classificar_abc,
    ordenar_por_faturamento,
)

QUADRANTES = ("Alto volume e alta margem", "Baixo volume e alta margem",
              "Alto volume e baixa margem", "Baixo volume e baixa margem")


@dataclass(frozen=True)
class ClasseABC:
    """Totais de uma classe ABC. Os campos são chaves do JSON."""

    families: int
    revenue: float
    revenue_pct: float
    units: int
    gross_margin: float
    gross_margin_pct: float | None
    start_cum_pct: int
    end_cum_pct: int


@dataclass(frozen=True)
class ComparacaoABC:
    """Ranking WSM contra o ABC na Classe A. Os campos são chaves do JSON."""

    spearman: float
    top10_common: int
    top20_common: int
    subiram: int
    desceram: int
    mesma_posicao: int
    posicoes_abc: dict[str, int]
    posicoes_wsm: dict[str, int]
    movimento_por_familia: dict[str, int]


@dataclass(frozen=True)
class GrupoIdentico:
    """Famílias indistinguíveis pelo vetor de atributos."""

    atributos: list[str]
    familias: list[str]


@dataclass(frozen=True)
class Portfolio:
    """Caracterização do portfólio completo (todas as famílias)."""

    produtos: dict[str, Produto]
    ranking_abc: list[tuple[str, float]]
    faturamento_total: float
    classes: dict[str, str]
    acumulado: dict[str, float]
    totais_classes: dict[str, ClasseABC]
    mediana_volume: float
    mediana_margem_pct: float
    quadrantes: dict[str, str]
    tipo_material: dict[tuple, Agregado]
    tipo_material_revestimento: dict[tuple, Agregado]


@dataclass(frozen=True)
class Analise:
    """Tudo o que uma rodada calcula; figuras, tabelas e textos partem daqui."""

    registros: list[dict]
    notas: dict
    qualificacao: dict
    portfolio: Portfolio
    familias: list[str]
    produtos: dict[str, Produto]
    regras: list[apriori.Regra]
    ahp: Hierarquia
    cenarios: dict[str, cenarios.Cenario]
    comparacoes: dict[str, cenarios.Comparacao]
    rodadas_s1: list[cenarios.PerturbacaoPeso]
    resumo_s1: cenarios.ResumoS1
    movimento: np.ndarray
    abc_wsm: ComparacaoABC
    grupos_identicos: list[GrupoIdentico]

    @property
    def s0(self) -> cenarios.Cenario:
        return self.cenarios["S0"]

    @property
    def total_pares(self) -> int:
        return len(self.familias) * (len(self.familias) - 1) // 2

    @property
    def desconectadas(self) -> int:
        """Famílias sem relação em nenhuma das duas redes."""
        positiva, negativa = self.s0.positiva.d, self.s0.negativa.d
        return int(((positiva.sum(axis=1) == 0) & (negativa.sum(axis=1) == 0)).sum())


def caracterizar_portfolio(registros: list[dict]) -> Portfolio:
    """ABC, matriz BCG adaptada (cortes nas medianas) e recortes por atributo."""
    produtos = agregar_produtos(registros)
    ranking = ordenar_por_faturamento(produtos)
    total = sum(valor for _, valor in ranking)
    classes, acumulado = classificar_abc(ranking, total)
    familias = [familia for familia, _ in ranking]

    totais = {}
    for classe, inicio, fim in (("A", 0, 80), ("B", 80, 95), ("C", 95, 100)):
        membros = [produtos[f] for f in familias if classes[f] == classe]
        faturamento = sum(p.faturamento for p in membros)
        margem = sum(p.margem for p in membros)
        totais[classe] = ClasseABC(
            len(membros), faturamento, 100 * faturamento / total,
            sum(p.quantidade for p in membros), margem,
            100 * margem / faturamento if faturamento else None, inicio, fim)

    mediana_volume = float(np.median([produtos[f].quantidade for f in familias]))
    mediana_margem = float(np.median([produtos[f].margem_pct for f in familias]))
    quadrantes = {}
    for f in familias:
        alto_volume = produtos[f].quantidade >= mediana_volume
        alta_margem = produtos[f].margem_pct >= mediana_margem
        quadrantes[f] = QUADRANTES[(0 if alta_margem else 2) + (0 if alto_volume else 1)]

    return Portfolio(
        produtos, ranking, total, classes, acumulado, totais, mediana_volume, mediana_margem,
        quadrantes, agregar_por(registros, ("Tipo", "Material")),
        agregar_por(registros, ("Tipo", "Material", "Revestimento")))


def comparar_com_abc(
    produtos: dict[str, Produto], classe_a: list[str], notas_finais: np.ndarray
) -> tuple[ComparacaoABC, np.ndarray]:
    """Devolve o resumo e o deslocamento (posição ABC - posição WSM) de cada família."""
    familias = list(produtos)
    ordem = cenarios.ordem_decrescente(notas_finais)
    posicao_wsm = {familias[i]: posicao for posicao, i in enumerate(ordem, 1)}
    posicao_abc = {familia: posicao for posicao, familia in enumerate(classe_a, 1)}
    abc = np.array([posicao_abc[f] for f in familias], dtype=float)
    wsm = np.array([posicao_wsm[f] for f in familias], dtype=float)
    movimento = abc - wsm
    topo_abc = {n: {i for i, f in enumerate(familias) if posicao_abc[f] <= n} for n in (10, 20)}
    resumo = ComparacaoABC(
        spearman=cenarios.spearman(abc, wsm),
        top10_common=len(set(ordem[:10]) & topo_abc[10]),
        top20_common=len(set(ordem[:20]) & topo_abc[20]),
        subiram=int((movimento > 0).sum()),
        desceram=int((movimento < 0).sum()),
        mesma_posicao=int((movimento == 0).sum()),
        posicoes_abc=posicao_abc,
        posicoes_wsm=posicao_wsm,
        movimento_por_familia={f: int(m) for f, m in zip(familias, movimento, strict=True)},
    )
    return resumo, movimento


def maiores_deslocamentos(movimento: np.ndarray, n: int) -> tuple[list[int], list[int]]:
    """Índices das ``n`` maiores subidas e das ``n`` maiores quedas do ABC para o WSM."""
    return list(np.argsort(-movimento)[:n]), list(np.argsort(movimento)[:n])


def agrupar_identicos(produtos: dict[str, Produto]) -> list[GrupoIdentico]:
    grupos = defaultdict(list)
    for familia, produto in produtos.items():
        grupos[frozenset(produto.atributos)].append(familia)
    return [GrupoIdentico(sorted(atributos), sorted(familias))
            for atributos, familias in grupos.items() if len(familias) > 1]


def calcular() -> Analise:
    """Roda AHP, Apriori, DEMATEL, WSM e os cenários sobre as entradas do projeto."""
    registros = carregar_registros()
    if len(registros) != TOTAL_REGISTROS:
        raise ValueError(
            f"A base deveria conter {TOTAL_REGISTROS} registros; contém {len(registros)}.")
    portfolio = caracterizar_portfolio(registros)
    classe_a = [familia for familia, _ in portfolio.ranking_abc[:TOTAL_CLASSE_A]]
    qualificacao = ler_json(ENTRADAS / "familias_qualificadas.json")
    if set(qualificacao["families"]) != set(classe_a):
        raise ValueError(
            f"A coorte Classe A diverge das {TOTAL_CLASSE_A} famílias qualificadas.")
    # O ranking do framework usa só a Classe A, na ordem de primeira aparição na base.
    produtos = {f: p for f, p in portfolio.produtos.items() if f in set(classe_a)}
    familias = list(produtos)

    transacoes = apriori.converter_para_transacoes(registros)
    frequentes = apriori.encontrar_frequentes(transacoes, SUPORTE_MINIMO)
    regras = apriori.gerar_regras(transacoes, frequentes, CONFIANCA_MINIMA)
    notas = ler_json(ENTRADAS / "entradas_notas_painel.json")
    ahp = montar_hierarquia(ler_json(ENTRADAS / "entradas_julgamentos_ahp.json"))

    rodados = cenarios.executar_cenarios(list(produtos.values()), regras, notas, ahp)
    base = rodados["S0"].wsm
    rodadas_s1 = cenarios.perturbar_pesos(familias, base)
    abc_wsm, movimento = comparar_com_abc(produtos, classe_a, base.final)
    return Analise(
        registros=registros, notas=notas, qualificacao=qualificacao, portfolio=portfolio,
        familias=familias, produtos=produtos, regras=regras, ahp=ahp, cenarios=rodados,
        comparacoes={nome: cenarios.comparar(familias, base.final, rodados[nome].wsm.final)
                     for nome in cenarios.UNICOS},
        rodadas_s1=rodadas_s1, resumo_s1=cenarios.resumir_s1(rodadas_s1),
        movimento=movimento, abc_wsm=abc_wsm, grupos_identicos=agrupar_identicos(produtos))


def serializar(valor):
    """Converte dataclasses, arrays e escalares NumPy em tipos aceitos pelo JSON."""
    if is_dataclass(valor):
        return serializar(asdict(valor))
    if isinstance(valor, np.ndarray):
        return valor.tolist()
    if isinstance(valor, np.integer):
        return int(valor)
    if isinstance(valor, np.floating):
        return float(valor)
    if isinstance(valor, dict):
        return {str(k): serializar(v) for k, v in valor.items()}
    if isinstance(valor, (tuple, list)):
        return [serializar(v) for v in valor]
    return valor


def sha256_base() -> str:
    return hashlib.sha256(CAMINHO_VENDAS.read_bytes()).hexdigest()


def versoes_software() -> dict[str, str]:
    return {"python": platform.python_version(), "numpy": np.__version__,
            "pandas": pd.__version__, "matplotlib": matplotlib.__version__}


def _matriz_json(m: Matriz) -> dict:
    return {"nomes": m.nomes, "matriz": m.valores, "pesos_locais": m.pesos,
            "lambda_max": m.lambda_max, "CI": m.ci, "CR": m.cr}


def _rodada_valor_json(rodada) -> dict:
    informado, m = rodada.informado, rodada.matriz
    return {"id": informado.get("id"), "matrix": m.valores, "local_weights": m.pesos,
            "lambda_max": m.lambda_max, "CI": m.ci, "CR": m.cr,
            "reported_CR": informado.get("CR_informado"), "valid": informado.get("valida")}


def _parametros_json(c: cenarios.Cenario) -> dict:
    o, bloco = c.opcoes, c.bloco_alternativo
    alternativo = None if bloco is None else {
        "order": bloco.nomes, "matrix": bloco.valores, "weights": bloco.pesos,
        "lambda_max": bloco.lambda_max, "CI": bloco.ci, "CR": bloco.cr}
    return {"lift_cuts": o.cortes_lift, "negative_quantiles": o.quantis_negativa,
            "proximity_price": o.proximidade_preco, "volume_weighting": o.ponderar_volume,
            "requirement_direction": "custo" if o.exigencia_como_custo else "beneficio",
            "weights": c.wsm.pesos, "alternative_value_block": alternativo}


def _sensibilidade_json(a: Analise) -> dict:
    rodadas = [{"criterion": r.criterio, "index": r.indice, "delta": r.variacao,
                "weights": r.pesos, "scores": r.notas_finais, **asdict(r.comparacao)}
               for r in a.rodadas_s1]
    return {"S1": rodadas, "S1_summary": a.resumo_s1,
            **{nome: {"comparison_to_S0": c} for nome, c in a.comparacoes.items()}}


def _s0_json(a: Analise) -> dict:
    s0 = a.s0
    ranking = []
    for posicao, i in enumerate(cenarios.ordem_decrescente(s0.wsm.final), 1):
        familia = a.familias[i]
        ranking.append({
            "rank": posicao, "family": familia, "final_score": s0.wsm.final[i],
            "abc_rank": a.abc_wsm.posicoes_abc[familia],
            "movement_abc_minus_wsm": int(a.movimento[i]),
            "criteria_scores": dict(zip(CRITERIOS, s0.wsm.notas[i], strict=True)),
            "positive_R_exerted": s0.positiva.r[i],
            "positive_C_received": s0.positiva.c[i],
            "positive_prominence_R_plus_C": s0.positiva.rc[i],
            "negative_R_exerted": s0.negativa.r[i],
            "negative_C_received": s0.negativa.c[i],
            "negative_prominence_R_plus_C": s0.negativa.rc[i]})
    return {"weights": s0.wsm.pesos, "criteria": CRITERIOS, "scores": s0.wsm.final,
            "ranking": ranking,
            "positive_D": s0.positiva.d, "positive_T": s0.positiva.t,
            "negative_D": s0.negativa.d, "negative_T": s0.negativa.t,
            "positive_R": s0.positiva.r, "positive_C": s0.positiva.c,
            "negative_R": s0.negativa.r, "negative_C": s0.negativa.c}


def para_json(a: Analise) -> dict:
    """Contrato de ``resultado_framework.json``, já em tipos nativos."""
    p = a.portfolio
    s0 = a.s0
    datas = [r["Data_Venda"] for r in a.registros]
    return serializar({
        "base": {"file": "dados_vendas.json", "records": len(a.registros),
                 "fields": list(a.registros[0]), "first_date": min(datas),
                 "last_date": max(datas),
                 "sha256": sha256_base()},
        "qualification": {"source": "familias_qualificadas.json",
                          "source_sha256": a.qualificacao["source_result_sha256"],
                          "family_count": len(a.familias), "families": sorted(a.familias)},
        "parameters": {"support_min": SUPORTE_MINIMO, "confidence_min": CONFIANCA_MINIMA,
                       "lift_fixed_cuts": CORTES_LIFT,
                       "lift_quartile_cuts": a.cenarios["S2"].opcoes.cortes_lift,
                       "cannibalization": "Jaccard × relative price difference",
                       "negative_volume_weighting_S0": False, "positive_matrix_symmetric": True,
                       "requirement_S0": "benefit", "negative_cost_criterion": "cost",
                       "analysis_unit": "83 families of ABC class A"},
        "records": len(a.registros), "family_count_total": len(p.produtos),
        "family_count_class_a": len(a.familias),
        "class_abc": p.totais_classes, "revenue_total": p.faturamento_total,
        "association_rules": len(a.regras), "rules": a.regras,
        "families_analyzed": len(a.familias), "positive_pairs_evaluated": a.total_pares,
        "positive_pairs_related": s0.positiva.pares,
        "negative_pairs_related": s0.negativa.pares,
        "positive_coverage": s0.positiva.pares / a.total_pares,
        "negative_coverage": s0.negativa.pares / a.total_pares,
        "disconnected_families": a.desconectadas,
        "identical_attribute_groups": a.grupos_identicos,
        "ahp": {"matrices": {k: _matriz_json(m) for k, m in a.ahp.matrizes.items()},
                "global_weights": a.ahp.pesos_globais,
                "value_rounds": [_rodada_valor_json(r) for r in a.ahp.rodadas]},
        "scenario_definitions": cenarios.NOMES_CENARIOS,
        "sensitivity": _sensibilidade_json(a),
        "scenario_parameters": {k: _parametros_json(c) for k, c in a.cenarios.items()
                                if k != "S0"},
        "comparison_abc": a.abc_wsm,
        "spearman_S0_vs_07_10_configuration": a.comparacoes["S5"].spearman,
        "S0": _s0_json(a),
        "scenario_results": {
            k: {"spearman_vs_S0": c.spearman, "top10_overlap_pct": c.top10_overlap_pct,
                "top20_overlap_pct": c.top20_overlap_pct, "enter_top10": c.entram_top10,
                "leave_top10": c.saem_top10, "weights": a.cenarios[k].wsm.pesos,
                "scores": a.cenarios[k].wsm.final}
            for k, c in a.comparacoes.items()},
        "bcg_adapted": {"population": len(p.produtos),
                        "median_volume_units": p.mediana_volume,
                        "median_gross_margin_pct": p.mediana_margem_pct,
                        "quadrants": p.quadrantes},
        "aggregates_type_material": _agregados_json(p.tipo_material),
        "aggregates_type_material_coating": _agregados_json(p.tipo_material_revestimento),
        "software_versions": versoes_software(),
    })


def _agregados_json(grupos: dict[tuple, Agregado]) -> dict:
    return {"|".join(chave): {**asdict(a), "margin_pct": a.margin_pct}
            for chave, a in grupos.items()}
