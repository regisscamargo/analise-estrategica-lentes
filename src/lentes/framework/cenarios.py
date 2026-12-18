"""Cenários de sensibilidade S0-S8 e métricas de comparação entre rankings."""
from collections.abc import Sequence
from dataclasses import dataclass, replace

import numpy as np
import pandas as pd

from lentes.framework.ahp import Hierarquia, Matriz, analisar, exigir_consistencia
from lentes.framework.apriori import Regra
from lentes.framework.dematel import Rede, dematel, matriz_negativa, matriz_positiva
from lentes.framework.parametros import CORTES_LIFT, QUANTIS_NEGATIVA, ROTULOS
from lentes.framework.produtos import Produto
from lentes.framework.wsm import Avaliacao, avaliar, nota_final

NOMES_CENARIOS = {
    "S1": "Pesos ±20% (18 rodadas)",
    "S2": "Cortes do lift por quartis na matriz positiva",
    "S3": "Cortes da matriz negativa: 0,20; 0,40; 0,60",
    "S4": "Canibalização por proximidade de preço",
    "S5": "S4 com ponderação por volume",
    "S6": "Ordem alternativa no bloco de valor (volume, faturamento, margem)",
    "S7": "Sem disponibilidade (nota constante 9; renormalização dos demais pesos)",
    "S8": "Exigência técnica como custo",
}
# Cenários de rodada única, todos menos o S1.
UNICOS = tuple(nome for nome in NOMES_CENARIOS if nome != "S1")

ORDEM_ALTERNATIVA = ("volume", "faturamento", "margem")
MATRIZ_ALTERNATIVA = ((1, 3, 7), (1 / 3, 1, 5), (1 / 7, 1 / 5, 1))


@dataclass(frozen=True)
class Opcoes:
    """Escolhas metodológicas que variam entre cenários (o padrão é o S0)."""

    cortes_lift: tuple[float, ...] = CORTES_LIFT
    quantis_negativa: tuple[float, ...] = QUANTIS_NEGATIVA
    proximidade_preco: bool = False
    ponderar_volume: bool = False
    exigencia_como_custo: bool = False


@dataclass(frozen=True)
class Cenario:
    opcoes: Opcoes
    positiva: Rede
    negativa: Rede
    wsm: Avaliacao
    bloco_alternativo: Matriz | None = None


@dataclass(frozen=True)
class Comparacao:
    """Ranking candidato contra o ranking base. Os campos são chaves do JSON."""

    spearman: float
    top10_overlap_pct: float
    top20_overlap_pct: float
    entram_top10: list[str]
    saem_top10: list[str]


@dataclass(frozen=True)
class PerturbacaoPeso:
    """Uma das 18 rodadas do S1."""

    criterio: str
    indice: int
    variacao: float
    pesos: np.ndarray
    notas_finais: np.ndarray
    comparacao: Comparacao


@dataclass(frozen=True)
class ResumoS1:
    """Faixas das 18 rodadas do S1. Os campos são chaves do JSON."""

    spearman_min: float
    spearman_max: float
    top10_min_pct: float
    top10_max_pct: float
    top20_min_pct: float
    top20_max_pct: float
    entram_top10: list[str]
    saem_top10: list[str]


def ordem_decrescente(valores: Sequence[float]) -> np.ndarray:
    """Índices do maior para o menor, com empates na ordem original."""
    return np.argsort(-np.asarray(valores), kind="mergesort")


def spearman(a: Sequence[float], b: Sequence[float]) -> float:
    """Correlação de Spearman, com postos médios para empates."""
    postos = [pd.Series(np.asarray(v, dtype=float)).rank(method="average").to_numpy()
              for v in (a, b)]
    return float(np.corrcoef(*postos)[0, 1])


def comparar(familias: Sequence[str], base: np.ndarray, candidato: np.ndarray) -> Comparacao:
    i0, i1 = ordem_decrescente(base), ordem_decrescente(candidato)
    top10_base, top10_novo = set(i0[:10]), set(i1[:10])
    return Comparacao(
        spearman=spearman(base, candidato),
        top10_overlap_pct=100 * len(top10_base & top10_novo) / 10,
        top20_overlap_pct=100 * len(set(i0[:20]) & set(i1[:20])) / 20,
        entram_top10=[familias[i] for i in i1[:10] if i not in top10_base],
        saem_top10=[familias[i] for i in i0[:10] if i not in top10_novo],
    )


def executar_cenario(
    produtos: Sequence[Produto],
    regras: list[Regra],
    notas: dict,
    pesos_globais: dict[str, float],
    opcoes: Opcoes,
) -> Cenario:
    positiva = dematel(matriz_positiva(produtos, regras, opcoes.cortes_lift))
    negativa = dematel(matriz_negativa(
        produtos, opcoes.quantis_negativa,
        proximidade_preco=opcoes.proximidade_preco, ponderar_volume=opcoes.ponderar_volume))
    wsm = avaliar(produtos, pesos_globais, positiva.rc, negativa.rc, notas,
                  exigencia_como_custo=opcoes.exigencia_como_custo)
    return Cenario(opcoes, positiva, negativa, wsm)


def cortes_por_quartis(regras: list[Regra]) -> tuple[float, ...]:
    """Cortes do S2: nível 0 abaixo de 1,0 e os quartis observados do lift."""
    quartis = np.quantile([r["lift"] for r in regras], [.25, .50, .75])
    return (1.0, *(float(q) for q in quartis))


def bloco_de_valor_alternativo(ahp: Hierarquia) -> tuple[Matriz, dict[str, float]]:
    """S6: os mesmos julgamentos reordenados como volume, faturamento, margem."""
    bloco = analisar(ORDEM_ALTERNATIVA, np.array(MATRIZ_ALTERNATIVA, dtype=float))
    exigir_consistencia({"valor (ordem alternativa)": bloco})
    peso_valor = ahp.pesos_dimensoes["valor"]
    pesos = dict(ahp.pesos_globais)
    for criterio, peso in zip(bloco.nomes, bloco.pesos, strict=True):
        pesos[criterio] = float(peso * peso_valor)
    return bloco, pesos


def sem_disponibilidade(base: Cenario) -> Cenario:
    """S7: zera o peso da disponibilidade e renormaliza os demais."""
    pesos = base.wsm.pesos.copy()
    pesos[-1] = 0
    pesos, final = nota_final(base.wsm.notas, pesos)
    return replace(base, wsm=Avaliacao(base.wsm.notas, pesos, final))


def executar_cenarios(
    produtos: Sequence[Produto], regras: list[Regra], notas: dict, ahp: Hierarquia
) -> dict[str, Cenario]:
    """S0 e os cenários de rodada única, na ordem de apresentação."""
    def rodar(opcoes: Opcoes, pesos: dict[str, float] = ahp.pesos_globais) -> Cenario:
        return executar_cenario(produtos, regras, notas, pesos, opcoes)

    s0 = rodar(Opcoes())
    bloco, pesos_s6 = bloco_de_valor_alternativo(ahp)
    return {
        "S0": s0,
        "S2": rodar(Opcoes(cortes_lift=cortes_por_quartis(regras))),
        "S3": rodar(Opcoes(quantis_negativa=(.20, .40, .60))),
        "S4": rodar(Opcoes(proximidade_preco=True)),
        "S5": rodar(Opcoes(proximidade_preco=True, ponderar_volume=True)),
        "S6": replace(rodar(Opcoes(), pesos_s6), bloco_alternativo=bloco),
        "S7": sem_disponibilidade(s0),
        "S8": rodar(Opcoes(exigencia_como_custo=True)),
    }


def perturbar_pesos(familias: Sequence[str], base: Avaliacao) -> list[PerturbacaoPeso]:
    """S1: cada peso em -20% e +20%, mantendo a proporção entre os outros oito."""
    rodadas = []
    for indice, rotulo in enumerate(ROTULOS):
        for variacao in (-.20, .20):
            pesos = base.pesos.copy()
            pesos[indice] *= 1 + variacao
            pesos, final = nota_final(base.notas, pesos)
            rodadas.append(PerturbacaoPeso(rotulo, indice, variacao, pesos, final,
                                           comparar(familias, base.final, final)))
    return rodadas


def resumir_s1(rodadas: list[PerturbacaoPeso]) -> ResumoS1:
    comparacoes = [r.comparacao for r in rodadas]
    faixas = {}
    for nome, campo in (("spearman", "spearman"), ("top10", "top10_overlap_pct"),
                        ("top20", "top20_overlap_pct")):
        valores = [getattr(c, campo) for c in comparacoes]
        sufixo = "" if nome == "spearman" else "_pct"
        faixas[f"{nome}_min{sufixo}"] = min(valores)
        faixas[f"{nome}_max{sufixo}"] = max(valores)
    return ResumoS1(
        **faixas,
        entram_top10=sorted({f for c in comparacoes for f in c.entram_top10}),
        saem_top10=sorted({f for c in comparacoes for f in c.saem_top10}),
    )
