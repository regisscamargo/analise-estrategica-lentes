"""Tabelas T1-T10, apêndices E/F e planilha rastreável (valores, sem fórmulas)."""
from dataclasses import dataclass, field

from lentes.comum.formatacao import br
from lentes.framework.ahp import Matriz, media_geometrica
from lentes.framework.cenarios import NOMES_CENARIOS, UNICOS, ordem_decrescente
from lentes.framework.parametros import ROTULOS
from lentes.framework.resultado import QUADRANTES, Analise

DINHEIRO, DECIMAL2, DECIMAL3, DECIMAL4 = "#,##0.00", "0.00", "0.000", "0.0000"
NOTAS_CRITERIOS = tuple(f"Nota: {rotulo}" for rotulo in ROTULOS)
PAINEL = (("Fornecedor", "fornecedor_material", "Material"),
          ("Personalização", "personalizacao_tipo", "Tipo de lente"),
          ("Exigência técnica", "exigencia_tipo", "Tipo de lente"),
          ("Disponibilidade", "disponibilidade_tipo", "Tipo de lente"))


@dataclass
class Secao:
    """Bloco adicional abaixo da tabela principal de uma aba."""

    titulo: str
    cabecalhos: list
    linhas: list
    formatos: dict = field(default_factory=dict)
    formatos_linha: dict = field(default_factory=dict)
    nota: str = ""


@dataclass
class Aba:
    """``formatos`` é por coluna; ``formatos_linha`` é {linha de dados: {coluna: formato}}."""

    nome: str
    cabecalhos: list
    linhas: list
    nota: str
    formatos: dict = field(default_factory=dict)
    formatos_linha: dict = field(default_factory=dict)
    secoes: list[Secao] = field(default_factory=list)


@dataclass
class Livro:
    arquivo: str
    abas: list[Aba]


def _colunas(inicio: int, fim: int, formato: str) -> dict[int, str]:
    return {coluna: formato for coluna in range(inicio, fim)}


def _item_pt(item: str) -> str:
    atributo, valor = item.split("=", 1)
    if atributo == "Tipo":
        return f"Tipo {valor.capitalize()}"
    if atributo == "Indice":
        return f"Índice {valor.replace('.', ',')}"
    return f"{atributo} {valor}"


def _nomes(familias: list[str]) -> str:
    return "; ".join(familias) or "nenhuma"


# ---------------------------------------------------------------- Capítulo 4 (T1-T10)
def _t1(a: Analise) -> Aba:
    limites = {"A": "até 80,00%", "B": "acima de 80,00% até 95,00%", "C": "acima de 95,00%"}
    linhas = [[classe, limites[classe], t.families, t.revenue, t.revenue_pct, t.units,
               t.gross_margin, t.gross_margin_pct]
              for classe, t in a.portfolio.totais_classes.items()]
    return Aba("T1", ["Classe", "Critério de corte (% acumulado)", "Nº de famílias",
                      "Faturamento (R$)", "Participação no faturamento (%)", "Unidades",
                      "Margem bruta (R$)", "Margem média (%)"], linhas,
               "ABC = classificação por faturamento acumulado por família. Margem média = "
               "margem bruta dividida pelo faturamento.",
               {3: DINHEIRO, 4: DECIMAL2, 6: DINHEIRO, 7: DECIMAL2})


def _t2(a: Analise) -> Aba:
    linhas = [[n, ", ".join(map(_item_pt, r["antecedente"])),
               ", ".join(map(_item_pt, r["consequente"])),
               100 * r["suporte"], 100 * r["confianca"], r["lift"]]
              for n, r in enumerate(a.regras, 1)]
    return Aba("T2", ["Nº", "Antecedente", "Consequente", "Suporte (%)", "Confiança (%)", "Lift"],
               linhas,
               f"Apriori em {len(a.registros)} registros; suporte mínimo 5%, confiança mínima "
               "30%. Lift = confiança dividida pelo suporte do consequente.",
               _colunas(3, 6, DECIMAL2))


def _t3(a: Analise) -> Aba:
    p = a.portfolio
    linhas = []
    for quadrante in QUADRANTES:
        membros = [p.produtos[f] for f, q in p.quadrantes.items() if q == quadrante]
        faturamento = sum(m.faturamento for m in membros)
        margem = sum(m.margem for m in membros)
        maior = max(membros, key=lambda m: m.faturamento).familia if membros else "n.a."
        linhas.append([quadrante, len(membros), faturamento,
                       100 * margem / faturamento if faturamento else None, maior])
    return Aba("T3", ["Quadrante", "Nº de famílias", "Faturamento (R$)", "Margem média (%)",
                      "Família de maior faturamento no quadrante"], linhas,
               f"193 famílias; medianas: volume {br(p.mediana_volume, 0)} unidades e margem "
               f"bruta {br(p.mediana_margem_pct)}%; alto = igual ou acima. Margem média = margem "
               "bruta dividida pelo faturamento.",
               {2: DINHEIRO, 3: DECIMAL2})


def _t4(a: Analise) -> Aba:
    # Todas as combinações são elegíveis; n fica visível para as combinações raras.
    combinacoes = sorted(a.portfolio.tipo_material_revestimento.items(),
                         key=lambda par: par[1].margin_pct)
    linhas = [[rotulo, *chave, g.n, g.revenue, g.margin_pct]
              for rotulo, grupo in (("Maior margem", combinacoes[-5:][::-1]),
                                    ("Menor margem", combinacoes[:5]))
              for chave, g in grupo]
    return Aba("T4", ["Grupo", "Tipo", "Material", "Revestimento", "n", "Faturamento (R$)",
                      "Margem (%)"], linhas,
               "Combinações observadas ordenadas pela margem bruta percentual; n = registros. "
               "Combinações com n pequeno têm média menos estável.",
               {5: DINHEIRO, 6: DECIMAL2})


def _t5(a: Analise) -> Aba:
    positiva, negativa = a.s0.positiva, a.s0.negativa
    total = a.total_pares
    grupos = len(a.grupos_identicos)
    familias = sum(len(g.familias) for g in a.grupos_identicos)
    linhas = [
        ["Pares avaliados", total, total],
        ["Pares com relação (n)", positiva.pares, negativa.pares],
        ["Pares com relação (%)", 100 * positiva.pares / total, 100 * negativa.pares / total],
        ["Famílias desconectadas", *(int((r.d.sum(axis=1) == 0).sum())
                                     for r in (positiva, negativa))],
        ["Grupos com vetor de atributos idêntico", grupos, grupos],
        ["Famílias nesses grupos", familias, familias],
    ]
    return Aba("T5", ["Indicador", "Rede positiva", "Rede negativa"], linhas,
               "R = soma da linha (influência exercida); C = soma da coluna (influência "
               "recebida). Desconectada = família sem relações na rede indicada; pares "
               "negativos contam quando a canibalização é positiva.",
               formatos_linha={2: {1: DECIMAL2, 2: DECIMAL2}})


def _t6_t7(a: Analise) -> list[Aba]:
    wsm = a.s0.wsm
    ordem = ordem_decrescente(wsm.final)

    def linha(i: int) -> list:
        familia = a.familias[i]
        return [a.abc_wsm.posicoes_wsm[familia], familia, wsm.final[i],
                a.abc_wsm.posicoes_abc[familia], *wsm.notas[i].tolist()]

    cabecalhos = ["Posição WSM", "Família", "Nota final F", "Posição ABC", *NOTAS_CRITERIOS]
    nota = ("Notas dos nove critérios na escala 1 a 9, com critérios de custo invertidos. F = "
            "nota final, soma de peso global × nota; WSM = soma ponderada; ABC = classificação "
            "por faturamento acumulado.")
    formatos = {2: DECIMAL3, **_colunas(4, 13, DECIMAL2)}
    return [Aba(nome, cabecalhos, [linha(i) for i in indices], nota, formatos)
            for nome, indices in (("T6", ordem[:10]), ("T7", ordem[-10:][::-1]))]


def _t8(a: Analise) -> Aba:
    c = a.abc_wsm
    return Aba("T8", ["Indicador", "Resultado S0"], [
        ["Spearman WSM × ABC", c.spearman],
        ["Famílias em comum no top 10", c.top10_common],
        ["Famílias em comum no top 20", c.top20_common],
        ["Famílias que subiram", c.subiram], ["Famílias que desceram", c.desceram],
        ["Famílias na mesma posição", c.mesma_posicao]],
        "As posições ABC e WSM são comparadas entre as 83 famílias da Classe A. WSM = soma "
        "ponderada; ABC = classificação por faturamento acumulado; Spearman = correlação entre "
        "postos, com postos médios para empates.",
        formatos_linha={0: {1: DECIMAL4}})


def _t9(a: Analise) -> Aba:
    s1 = a.resumo_s1
    linhas = [["S1", NOMES_CENARIOS["S1"],
               f"{br(s1.spearman_min, 4)} a {br(s1.spearman_max, 4)}",
               f"{br(s1.top10_min_pct, 0)} a {br(s1.top10_max_pct, 0)}",
               f"{br(s1.top20_min_pct, 0)} a {br(s1.top20_max_pct, 0)}",
               _nomes(s1.entram_top10), _nomes(s1.saem_top10)]]
    for nome in UNICOS:
        c = a.comparacoes[nome]
        linhas.append([nome, NOMES_CENARIOS[nome], c.spearman, c.top10_overlap_pct,
                       c.top20_overlap_pct, _nomes(c.entram_top10), _nomes(c.saem_top10)])
    return Aba("T9", ["Cenário", "O que muda", "Spearman contra S0", "Sobreposição top 10 (%)",
                      "Sobreposição top 20 (%)", "Famílias que entram no top 10",
                      "Famílias que saem do top 10"], linhas,
               "S0 = cenário principal; S1 = 18 alterações de peso; S2–S8 = cenários "
               "alternativos definidos no briefing. S1 resume os intervalos e a união das "
               "famílias que entram ou saem do top 10.",
               {2: DECIMAL4, 3: DECIMAL2, 4: DECIMAL2})


def _t10(a: Analise) -> Aba:
    pesos = a.s0.wsm.pesos
    contribuicoes = a.s0.wsm.notas * pesos
    linhas = [[rotulo, 100 * pesos[j], float(contribuicoes[:, j].mean()),
               float(contribuicoes[:, j].std(ddof=1))] for j, rotulo in enumerate(ROTULOS)]
    return Aba("T10", ["Critério", "Peso global (%)", "Contribuição média",
                       "Desvio-padrão da contribuição"], linhas,
               "Contribuição = peso global × nota (1 a 9), nas 83 famílias da Classe A; F = "
               "nota final; desvio-padrão amostral.",
               {1: DECIMAL2, 2: DECIMAL3, 3: DECIMAL3})


# ---------------------------------------------------------------- Apêndices E e F
def _fracao(valor: float) -> str:
    """Escreve julgamentos da escala de Saaty como inteiro ou fração exata."""
    x = float(valor)
    for d in (1, 3, 5, 7, 9):
        if abs(x - d) < 1e-8:
            return str(d)
        if abs(x - 1 / d) < 1e-8:
            return f"1/{d}"
    return br(x, 4)


def _linhas_matriz(m: Matriz, nomes: tuple[str, ...]) -> list[list]:
    return [[nome, *map(_fracao, m.valores[i]), 100 * m.pesos[i]] for i, nome in enumerate(nomes)]


def _aba_matriz(codigo: str, m: Matriz, nomes: tuple[str, ...], extra: str) -> Aba:
    n = len(nomes)
    linhas = _linhas_matriz(m, nomes)
    linhas += [["λmáx", m.lambda_max, *[None] * n], ["IC", m.ci, *[None] * n],
               ["RC", m.cr, *[None] * n]]
    return Aba(codigo, ["Critério", *nomes, "Vetor de prioridade (%)"], linhas,
               "λmáx = autovalor principal; IC = índice de consistência; RC = razão de "
               f"consistência. {extra}",
               {n + 1: DECIMAL2},
               {linha: {1: DECIMAL4} for linha in range(n, n + 3)})


def _e5(a: Analise) -> Aba:
    aderencia, resiliencia = a.ahp.matrizes["aderencia"], a.ahp.matrizes["resiliencia"]
    nomes_aderencia = ("Positivas", "Negativas")
    nomes_resiliencia = ("Fornecedor", "Personalização", "Exigência técnica")
    linhas = [
        ["Aderência estratégica (2×2)"],
        ["Critério", *nomes_aderencia, "Vetor de prioridade (%)"],
        *_linhas_matriz(aderencia, nomes_aderencia),
        ["RC", aderencia.cr], [], ["Resiliência (3×3)"],
        ["Critério", *nomes_resiliencia, "Vetor de prioridade (%)"],
        *_linhas_matriz(resiliencia, nomes_resiliencia),
        ["λmáx", resiliencia.lambda_max], ["IC", resiliencia.ci], ["RC", resiliencia.cr],
    ]
    return Aba("E5", ["Bloco", "Coluna 1", "Coluna 2", "Coluna 3", "Vetor de prioridade (%)"],
               linhas,
               "No bloco 2×2, RC = 0 por construção; não representa consistência perfeita do "
               "respondente. IC = índice de consistência.",
               formatos_linha={**{linha: {4: DECIMAL2} for linha in (2, 3, 8, 9, 10)},
                               **{linha: {1: DECIMAL4} for linha in (4, 11, 12, 13)}})


def _linhas_painel(a: Analise) -> list[tuple[str, str, str, float]]:
    """(critério, prefixo, categoria, nota agregada) de cada julgamento do painel."""
    return [(criterio, prefixo, categoria, media_geometrica(valor))
            for criterio, chave, prefixo in PAINEL
            for categoria, valor in a.notas[chave].items()]


def _apendice_e(a: Analise) -> list[Aba]:
    valor = ("Faturamento", "Margem", "Volume")
    rodadas = a.ahp.rodadas
    matrizes = [
        ("E1", a.ahp.matrizes["dimensoes"],
         ("Valor", "Balanceamento", "Aderência", "Resiliência"), "Matriz de dimensões."),
        ("E2", rodadas[0].matriz, valor, "Bloco de valor, 1ª rodada descartada."),
        ("E3", rodadas[1].matriz, valor, "Bloco de valor, 2ª rodada descartada."),
        ("E4", rodadas[2].matriz, valor, "Bloco de valor, 3ª rodada usada no cálculo."),
    ]
    notas = [[criterio, f"{prefixo} {categoria.capitalize()}", nota]
             for criterio, prefixo, categoria, nota in _linhas_painel(a)]
    e6 = Aba("E6", ["Critério", "Categoria", "Nota (1 a 9)"], notas,
             "17 julgamentos numéricos do respondente, organizados por categoria e critério; "
             "n = número de julgamentos.", {2: "0"})
    return [*(_aba_matriz(*m) for m in matrizes), _e5(a), e6]


def _linha_redes(a: Analise, i: int) -> list:
    redes = (a.s0.positiva, a.s0.negativa)
    return [a.familias[i], *(float(v[i]) for rede in redes for v in (rede.r, rede.c, rede.rc))]


CABECALHOS_REDES = ["Família", "R positivo", "C positivo", "R + C positivo",
                    "R negativo", "C negativo", "R + C negativo"]


def _apendice_f(a: Analise) -> list[Aba]:
    wsm = a.s0.wsm
    ordem = ordem_decrescente(wsm.final)
    f1 = []
    for i in ordem:
        familia, movimento = a.familias[i], a.movimento[i]
        f1.append([a.abc_wsm.posicoes_wsm[familia], familia, *wsm.notas[i].tolist(),
                   float(wsm.final[i]), a.abc_wsm.posicoes_abc[familia], int(movimento),
                   "subiu" if movimento > 0 else "desceu" if movimento < 0 else "manteve"])
    f3 = [[n, len(g.familias), "; ".join(map(_item_pt, g.atributos)), "; ".join(g.familias)]
          for n, g in enumerate(a.grupos_identicos, 1)]
    return [
        Aba("F1", ["Posição WSM", "Família", *NOTAS_CRITERIOS, "Nota final F", "Posição ABC",
                   "Variação de posições (ABC − WSM)", "Movimento"], f1,
            "R = soma da linha (influência exercida); C = soma da coluna (influência "
            "recebida). WSM = soma ponderada; ABC = curva ABC.",
            {11: DECIMAL3, **_colunas(2, 11, DECIMAL2)}),
        Aba("F2", CABECALHOS_REDES, [_linha_redes(a, i) for i in ordem],
            "R = soma da linha (influência exercida); C = soma da coluna (influência "
            "recebida); R + C = proeminência.", _colunas(1, 7, DECIMAL3)),
        Aba("F3", ["Grupo", "Nº de famílias", "Atributos em comum", "Famílias"], f3,
            "Grupos de famílias com o mesmo vetor de tipo, material, revestimento e índice."),
    ]


# ---------------------------------------------------------------- Planilha rastreável
def _aba_resumo(a: Analise) -> Aba:
    s0, c, total = a.s0, a.abc_wsm, a.total_pares
    primeira = a.familias[ordem_decrescente(s0.wsm.final)[0]]
    linhas = [
        ["Registros processados", len(a.registros)],
        ["Famílias analisadas (Classe A)", len(a.familias)],
        ["Regras de associação", len(a.regras)],
        ["Cobertura da rede positiva (%)", 100 * s0.positiva.pares / total],
        ["Cobertura da rede negativa (%)", 100 * s0.negativa.pares / total],
        ["Famílias desconectadas", a.desconectadas],
        ["Grupos com vetor de atributos idêntico", len(a.grupos_identicos)],
        ["CR dimensões", a.ahp.matrizes["dimensoes"].cr],
        ["CR valor (3ª rodada)", a.ahp.matrizes["valor"].cr],
        ["Spearman WSM × ABC", c.spearman],
        ["Famílias em comum no top 10 WSM e ABC", c.top10_common],
        ["Famílias que subiram / desceram / mantiveram",
         f"{c.subiram} / {c.desceram} / {c.mesma_posicao}"],
        ["1ª família do WSM", primeira],
        ["Spearman S0 × configuração de 07/10", a.comparacoes["S5"].spearman],
        ["Canibalização S0", "Jaccard × diferença relativa de preço; sem ponderação por volume"],
        ["Cortes fixos de lift S0",
         "0: <1,00; 1: [1,00;1,20); 2: [1,20;1,50); 3: [1,50;2,00); 4: ≥2,00"],
        ["Exigência técnica S0", "Benefício"],
        ["Famílias qualificadas (Classe A)", len(a.familias)],
        ["Fonte da coorte", "familias_qualificadas.json"],
        ["SHA-256 do resultado de qualificação", a.qualificacao["source_result_sha256"]],
    ]
    return Aba("Resumo", ["Indicador", "Valor S0"], linhas, "S0 é o cenário principal.",
               formatos_linha={**{linha: {1: DECIMAL2} for linha in (3, 4)},
                               **{linha: {1: DECIMAL4} for linha in (7, 8, 9, 13)}})


def _aba_ahp(a: Analise) -> Aba:
    linhas = [["Peso global", rotulo, 100 * float(peso), None]
              for rotulo, peso in zip(ROTULOS, a.s0.wsm.pesos, strict=True)]
    linhas += [["RC", nome, None, m.cr] for nome, m in a.ahp.matrizes.items()]
    linhas += [["CR rodada de valor", f"{n}ª rodada", None, r.matriz.cr]
               for n, r in enumerate(a.ahp.rodadas, 1)]
    return Aba("AHP", ["Tipo", "Critério/bloco", "Peso global (%)", "RC"], linhas,
               "Pesos derivados da matriz AHP da 3ª rodada válida; E1–E5 apresentam as "
               "matrizes completas.", {2: DECIMAL2, 3: DECIMAL4})


def _aba_wsm(a: Analise) -> Aba:
    wsm = a.s0.wsm
    linhas = []
    for i in ordem_decrescente(wsm.final):
        familia = a.familias[i]
        linhas.append([a.abc_wsm.posicoes_wsm[familia], familia,
                       *map(float, wsm.notas[i]), float(wsm.final[i]),
                       a.abc_wsm.posicoes_abc[familia]])
    return Aba("WSM", ["Posição WSM", "Família", *NOTAS_CRITERIOS, "Nota final F",
                       "Posição ABC"], linhas,
               "Soma estática de peso global × nota; esta planilha contém valores, sem fórmulas.",
               {11: DECIMAL3, **_colunas(2, 11, DECIMAL2)})


def _aba_sensibilidade(a: Analise) -> Aba:
    rodadas = [(f"S1 {r.criterio} {r.variacao:+.0%}", r.comparacao) for r in a.rodadas_s1]
    linhas = [[nome, c.spearman, c.top10_overlap_pct, c.top20_overlap_pct,
               "; ".join(c.entram_top10), "; ".join(c.saem_top10)]
              for nome, c in [*rodadas, *a.comparacoes.items()]]
    return Aba("Sensibilidade", ["Cenário", "Spearman contra S0", "Sobreposição top 10 (%)",
                                 "Sobreposição top 20 (%)", "Famílias que entram no top 10",
                                 "Famílias que saem do top 10"], linhas,
               "S1 apresenta as 18 rodadas; S2–S8 são cenários únicos.",
               {1: DECIMAL4, 2: DECIMAL2, 3: DECIMAL2})


def _aba_abc(a: Analise) -> Aba:
    p = a.portfolio
    linhas = []
    for posicao, (familia, faturamento) in enumerate(p.ranking_abc, 1):
        produto = p.produtos[familia]
        linhas.append([posicao, familia, faturamento, p.acumulado[familia], p.classes[familia],
                       produto.quantidade, produto.margem, produto.margem_pct])
    return Aba("ABC", ["Posição", "Família", "Faturamento (R$)", "Faturamento acumulado (%)",
                       "Classe", "Unidades", "Margem bruta (R$)", "Margem média (%)"], linhas,
               "193 famílias; margens agregadas divididas pelo faturamento.",
               {2: DINHEIRO, 3: DECIMAL2, 6: DINHEIRO, 7: DECIMAL2})


def _aba_dados(a: Analise) -> Aba:
    campos = ("Familia", "Tipo", "Indice", "Material", "Revestimento", "Quantidade",
              "Preco_Unitario", "Custo_Unitario", "Valor_Total", "Margem", "Margem_Pct",
              "Data_Venda")
    painel = [[criterio, categoria, nota] for criterio, _, categoria, nota in _linhas_painel(a)]
    return Aba(
        "Dados e notas",
        ["Família", "Tipo", "Índice", "Material", "Revestimento", "Quantidade",
         "Preço unitário (R$)", "Custo unitário (R$)", "Valor total (R$)", "Margem (R$)",
         "Margem (%)", "Data da venda"],
        [[registro[campo] for campo in campos] for registro in a.registros],
        "Registros originais. Os 17 julgamentos numéricos do respondente estão na seção "
        "adicional abaixo.",
        {**_colunas(6, 10, DINHEIRO), 10: DECIMAL2},
        secoes=[Secao("Notas do painel (17 julgamentos numéricos)",
                      ["Critério", "Categoria", "Nota (1 a 9)"], painel, {2: "0"})])


def montar_livros(a: Analise) -> list[Livro]:
    redes = Aba("DEMATEL", CABECALHOS_REDES,
                [_linha_redes(a, i) for i in ordem_decrescente(a.s0.wsm.final)],
                "R = soma da linha (exercida); C = soma da coluna (recebida); R + C = "
                "proeminência.", _colunas(1, 7, DECIMAL3))
    rastreavel = [_aba_resumo(a), _aba_ahp(a), redes, _aba_wsm(a), _aba_sensibilidade(a),
                  _aba_abc(a), _aba_dados(a)]
    capitulo4 = [_t1(a), _t2(a), _t3(a), _t4(a), _t5(a), *_t6_t7(a), _t8(a), _t9(a), _t10(a)]
    return [Livro("planilha_rastreavel_ahp_dematel_wsm.xlsx", rastreavel),
            Livro("tabelas_capitulo4.xlsx", capitulo4),
            Livro("tabelas_apendices_E_F.xlsx", [*_apendice_e(a), *_apendice_f(a)])]
