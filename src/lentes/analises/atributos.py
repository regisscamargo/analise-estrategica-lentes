"""Análise de atributos: cruzamentos, curva ABC, matriz BCG e resumo executivo.

Implementação: Regis Camargo (colaboração técnica).
"""
from pathlib import Path

import matplotlib.patches as mpatches
import numpy as np

from lentes.comum.agregacao import Grupos, agregar, ordenar, percentual, quadrante_bcg, totais
from lentes.comum.caminhos import RESULTADOS
from lentes.comum.console import secao, titulo
from lentes.comum.dados import carregar_registros
from lentes.comum.formatacao import br
from lentes.comum.graficos import (
    AMARELO,
    AMARELO_CLARO,
    AZUL,
    AZUL_CLARO,
    CINZA,
    LARANJA,
    PRETO,
    ROXO,
    VERDE,
    VERDE_CLARO,
    VERMELHO,
    VERMELHO_CLARO,
    abreviar,
    barras_horizontais,
    cartao,
    cor_por_sinal,
    plt,
    rotular_barras,
    salvar,
    sem_moldura,
)

PASTA_SAIDA = RESULTADOS / "analise_atributos"
NEGRITO = {"fontweight": "bold"}
CRUZAMENTOS = {
    "por_tipo": ("Tipo",),
    "por_material": ("Material",),
    "por_revestimento": ("Revestimento",),
    "por_tipo_material": ("Tipo", "Material"),
    "por_tipo_revest": ("Tipo", "Revestimento"),
    "por_mat_rev": ("Material", "Revestimento"),
    "por_tipo_material_revest": ("Tipo", "Material", "Revestimento"),
    "por_familia": ("Familia",),
}
# (arquivo, cruzamento, atributo no título, título do volume, rotação dos rótulos)
PAINEIS = (
    ("01_analise_tipo.png", "por_tipo", "TIPO", "QUANTIDADE VENDIDA POR TIPO", None),
    ("02_analise_material.png", "por_material", "MATERIAL",
     "QUANTIDADE VENDIDA POR MATERIAL", None),
    ("03_analise_revestimento.png", "por_revestimento", "REVESTIMENTO",
     "QUANTIDADE POR REVESTIMENTO", 20),
)
# (arquivo, cruzamento, atributo das linhas, atributo das colunas, fonte)
HEATMAPS = (
    ("04_heatmap_tipo_material.png", "por_tipo_material", "TIPO", "MATERIAL", 10, 8),
    ("05_heatmap_tipo_revestimento.png", "por_tipo_revest", "TIPO", "REVESTIMENTO", 9, 7),
    ("06_heatmap_material_revestimento.png", "por_mat_rev", "MATERIAL", "REVESTIMENTO", 9, 7),
)
CORES_CLASSE = {"A": VERDE, "B": AMARELO, "C": VERMELHO}
# quadrante -> (cor, opacidade, legenda, rótulo no gráfico, posição x e y em múltiplos da média)
QUADRANTES = {
    "ESTRELA": (VERDE, 0.8, "ESTRELA (Alta Margem + Alto Volume)", "ESTRELA", 1.5, 1.3),
    "VACA_LEITEIRA": (AZUL, 0.7, "VACA LEITEIRA (Baixa Margem + Alto Volume)", "VACA", 1.5, 0.3),
    "OPORTUNIDADE": (AMARELO, 0.7, "OPORTUNIDADE (Alta Margem + Baixo Volume)",
                     "OPORTUNIDADE", 0.2, 1.3),
    "ABACAXI": (VERMELHO, 0.6, "ABACAXI (Baixa Margem + Baixo Volume)", "ABACAXI", 0.2, 0.3),
}


def cruzar_atributos(registros: list[dict]) -> dict[str, Grupos]:
    """Agregações por atributo, por combinação de atributos e por família."""
    return {nome: agregar(registros, *campos) for nome, campos in CRUZAMENTOS.items()}


def classificar_abc(familias: Grupos) -> list[dict]:
    """Curva ABC por faturamento; as três maiores famílias são sempre classe A."""
    total = sum(g["valor"] for g in familias.values())
    acumulado = 0
    curva = []
    for posicao, (nome, grupo) in enumerate(ordenar(familias)):
        acumulado += grupo["valor"]
        acumulado_pct = percentual(acumulado, total)
        classe = ("A" if posicao < 3 or acumulado_pct <= 80
                  else "B" if acumulado_pct <= 95 else "C")
        curva.append({"familia": nome, "valor": grupo["valor"],
                      "acumulado_pct": acumulado_pct, "classe": classe})
    return curva


def _imprimir_ranking(grupos: Grupos, limite: int | None) -> None:
    """Tabela de atributos ou combinações, do maior para o menor faturamento."""
    print(f"  {'Atributo':<44}{'Unid.':>6}{'Faturamento':>18}{'Margem':>9}")
    for chave, g in ordenar(grupos, limite=limite):
        nome = " + ".join(chave) if isinstance(chave, tuple) else chave
        print(f"  {nome:<44}{g['qtd']:>6}{'R$ ' + br(g['valor']):>18}"
              f"{br(g['margem_pct'], 1) + '%':>9}")


def imprimir_relatorio(geral: dict, analise: dict[str, Grupos]) -> None:
    """Imprime o resumo geral e os rankings por atributo e combinação."""
    titulo("RELATÓRIO COMPLETO — ANÁLISE DE ATRIBUTOS")
    secao("Resumo geral")
    print(f"  Unidades vendidas : {br(geral['qtd'], 0)}")
    print(f"  Faturamento       : R$ {br(geral['valor'])}")
    print(f"  Margem            : R$ {br(geral['margem'])} ({br(geral['margem_pct'], 1)}%)")

    for nome, chave, limite in (
        ("Ranking por tipo", "por_tipo", None),
        ("Ranking por material", "por_material", None),
        ("Ranking por revestimento", "por_revestimento", None),
        ("Top 10: tipo + material", "por_tipo_material", 10),
        ("Top 10: tipo + material + revestimento", "por_tipo_material_revest", 10),
    ):
        secao(nome)
        _imprimir_ranking(analise[chave], limite)


def _painel_atributo(grupos: Grupos, pasta: Path, arquivo: str, atributo: str,
                     titulo_volume: str, rotacao: int | None) -> None:
    """Painel 2x2: faturamento, margem, volume e ticket por unidade."""
    ordenados = ordenar(grupos)
    nomes = [nome for nome, _ in ordenados]
    valores = [g["valor"] for _, g in ordenados]
    margens = [g["margem_pct"] for _, g in ordenados]
    volumes = [g["qtd"] for _, g in ordenados]
    tickets = [g["valor"] / g["qtd"] if g["qtd"] > 0 else 0 for _, g in ordenados]
    quadros = (
        (f"FATURAMENTO POR {atributo} (R$)", "Faturamento (R$)", valores, AZUL,
         [f"R$ {v / 1000:.0f}k" for v in valores], 500),
        (f"MARGEM POR {atributo} (%)", "Margem (%)", margens, cor_por_sinal(margens),
         [f"{m:.1f}%" for m in margens], [0.5 if m >= 0 else -1.5 for m in margens]),
        (titulo_volume, "Quantidade", volumes, LARANJA, [f"{q}" for q in volumes], 2),
        (f"TICKET MEDIO POR {atributo} (R$)", "Ticket Medio (R$)", tickets, ROXO,
         [f"R$ {t:.0f}" for t in tickets], 10),
    )

    figura, eixos = plt.subplots(2, 2, figsize=(18, 14))
    figura.suptitle(f"ANALISE POR {'TIPO DE LENTE' if atributo == 'TIPO' else atributo}",
                    fontsize=18, y=1.02, **NEGRITO)
    for eixo, (cabecalho, eixo_y, alturas, cor, textos, folgas) in zip(
            eixos.flat, quadros, strict=True):
        barras = eixo.bar(nomes, alturas, color=cor, edgecolor="white", width=0.6)
        eixo.set_title(cabecalho, fontsize=13, **NEGRITO)
        eixo.set_ylabel(eixo_y, fontsize=11)
        if eixo_y == "Margem (%)":
            eixo.axhline(y=0, color="black", linewidth=1)
        rotular_barras(eixo, barras, textos, folgas, fontsize=10, **NEGRITO)
        sem_moldura(eixo)
        if rotacao:
            eixo.tick_params(axis="x", rotation=rotacao)
    salvar(figura, pasta, arquivo)


def _heatmap(grupos: Grupos, pasta: Path, arquivo: str, linha: str, coluna: str,
             fonte_colunas: int, fonte_celulas: int) -> None:
    """Par de mapas de calor (faturamento e margem %) para dois atributos."""
    linhas = sorted({chave[0] for chave in grupos})
    colunas = sorted({chave[1] for chave in grupos})

    def matriz(campo: str) -> np.ndarray:
        return np.array([[grupos.get((i, j), {}).get(campo, 0) for j in colunas]
                         for i in linhas], dtype=float)

    faturamento, margem = matriz("valor"), matriz("margem_pct")
    mapas = (
        ("FATURAMENTO (R$)", "Valor (R$)", faturamento, {"cmap": "YlOrRd"},
         lambda v: f"R$ {v / 1000:.0f}k", lambda v: v > faturamento.max() * 0.6),
        ("MARGEM (%)", "Margem (%)", margem, {"cmap": "RdYlGn", "vmin": -30, "vmax": 50},
         lambda v: f"{v:.1f}%", lambda v: abs(v) > 25),
    )

    figura, eixos = plt.subplots(1, 2, figsize=(20, 8))
    figura.suptitle(f"HEATMAP: {linha} x {coluna}", fontsize=16, y=1.02, **NEGRITO)
    for eixo, (cabecalho, legenda, dados, estilo, texto, claro) in zip(eixos, mapas, strict=True):
        imagem = eixo.imshow(dados, aspect="auto", **estilo)
        eixo.set_xticks(range(len(colunas)))
        eixo.set_yticks(range(len(linhas)))
        eixo.set_xticklabels(colunas, fontsize=fonte_colunas, rotation=30, ha="right")
        eixo.set_yticklabels(linhas, fontsize=10)
        eixo.set_xlabel(coluna, fontsize=12, **NEGRITO)
        eixo.set_ylabel(linha, fontsize=12, **NEGRITO)
        eixo.set_title(cabecalho, fontsize=13, **NEGRITO)
        figura.colorbar(imagem, ax=eixo, label=legenda)
        for (i, j), valor in np.ndenumerate(dados):
            eixo.text(j, i, texto(valor), ha="center", va="center", fontsize=fonte_celulas,
                      color="white" if claro(valor) else PRETO, **NEGRITO)
    salvar(figura, pasta, arquivo)


def _pareto(curva: list[dict], pasta: Path) -> None:
    figura, (barras_abc, linha_abc) = plt.subplots(1, 2, figsize=(18, 8))
    figura.suptitle("ANALISE PARETO (CURVA ABC)", fontsize=16, y=1.02, **NEGRITO)

    top = curva[:15]
    nomes = [f"{i}. {abreviar(d['familia'], 30)}" for i, d in enumerate(top, 1)]
    valores = [d["valor"] for d in top]
    barras = barras_abc.bar(range(len(nomes)), valores, edgecolor="white", width=0.7,
                            color=[CORES_CLASSE[d["classe"]] for d in top])
    barras_abc.set_xticks(range(len(nomes)))
    barras_abc.set_xticklabels(nomes, rotation=45, ha="right", fontsize=8)
    barras_abc.set_ylabel("Faturamento (R$)", fontsize=11, **NEGRITO)
    barras_abc.set_title("TOP 15 PRODUTOS - CLASSE A/B/C", fontsize=13, **NEGRITO)
    rotular_barras(barras_abc, barras, [f"R$ {v / 1000:.0f}k" for v in valores], 200,
                   fontsize=7, **NEGRITO)
    barras_abc.legend(handles=[
        mpatches.Patch(color=CORES_CLASSE[classe], label=f"Classe {classe} ({faixa}% receita)")
        for classe, faixa in (("A", 80), ("B", 15), ("C", 5))
    ], loc="upper right", fontsize=9)

    posicoes = range(len(curva))
    acumulado = [d["acumulado_pct"] for d in curva]
    linha_abc.plot(posicoes, acumulado, "b-o", linewidth=2, markersize=5)
    for limite, classe in ((80, "A"), (95, "B")):
        linha_abc.axhline(y=limite, color=CORES_CLASSE[classe], linestyle="--", linewidth=2,
                          label=f"Limite Classe {classe} ({limite}%)")
    linha_abc.fill_between(posicoes, acumulado, alpha=0.2, color=AZUL)
    linha_abc.set_xlabel("Produto (ordenado por valor)", fontsize=11, **NEGRITO)
    linha_abc.set_ylabel("Faturamento Acumulado (%)", fontsize=11, **NEGRITO)
    linha_abc.set_title("CURVA ABC - FATURAMENTO ACUMULADO", fontsize=13, **NEGRITO)
    linha_abc.set_ylim(0, 105)
    linha_abc.legend(loc="lower right", fontsize=9)
    linha_abc.grid(True, alpha=0.3)
    sem_moldura(barras_abc, linha_abc)
    salvar(figura, pasta, "07_pareto_abc.png")


def _top_combinacoes(analise: dict[str, Grupos], pasta: Path) -> None:
    figura, eixos = plt.subplots(2, 1, figsize=(18, 14))
    figura.suptitle("TOP COMBINACOES DE ATRIBUTOS", fontsize=16, y=1.02, **NEGRITO)
    quadros = (("por_tipo_material", "TIPO + MATERIAL", 10),
               ("por_tipo_material_revest", "TIPO + MATERIAL + REVESTIMENTO", 9))
    for eixo, (chave, rotulo, fonte) in zip(eixos, quadros, strict=True):
        top = ordenar(analise[chave], limite=12)
        valores = [g["valor"] for _, g in top]
        margens = [g["margem_pct"] for _, g in top]
        barras_horizontais(eixo, [" + ".join(combo) for combo, _ in top], valores, fonte,
                           color=cor_por_sinal(margens), edgecolor="white", height=0.7)
        eixo.set_xlabel("Faturamento (R$)", fontsize=11, **NEGRITO)
        eixo.set_title(f"TOP 12: {rotulo}", fontsize=13, **NEGRITO)
        for i, (v, m) in enumerate(zip(valores, margens, strict=True)):
            eixo.text(v + 100, i, f"R$ {v / 1000:.0f}k | {m:.1f}%", va="center", fontsize=9,
                      **NEGRITO)
        sem_moldura(eixo)
    salvar(figura, pasta, "08_top_combinacoes.png")


def _matriz_bcg(familias: Grupos, geral: dict, pasta: Path) -> None:
    media_qtd = geral["qtd"] / len(familias)
    media_margem = geral["margem_pct"]
    figura, eixo = plt.subplots(figsize=(16, 12))

    for nome, g in familias.items():
        x, y = g["qtd"], g["margem_pct"]
        tamanho = (g["valor"] / geral["valor"]) * 2000 + 30
        cor, opacidade, *_ = QUADRANTES[quadrante_bcg(x, y, media_qtd, media_margem)]
        eixo.scatter(x, y, s=tamanho, c=cor, alpha=opacidade, edgecolors="white",
                     linewidths=1.5)
        if tamanho > 100:
            eixo.annotate(abreviar(nome, 25), (x, y), xytext=(5, 5), textcoords="offset points",
                          fontsize=6, alpha=0.8)

    eixo.axhline(y=media_margem, color=CINZA, linestyle="--", linewidth=2, alpha=0.7)
    eixo.axvline(x=media_qtd, color=CINZA, linestyle="--", linewidth=2, alpha=0.7)
    eixo.axhline(y=0, color="black", linewidth=1, alpha=0.5)
    eixo.set_xlabel("QUANTIDADE VENDIDA", fontsize=14, **NEGRITO)
    eixo.set_ylabel("MARGEM (%)", fontsize=14, **NEGRITO)
    eixo.set_title("MATRIZ BCG - ANALISE DE PORTFOLIO", fontsize=16, pad=20, **NEGRITO)
    eixo.legend(handles=[mpatches.Patch(color=cor, label=legenda)
                         for cor, _, legenda, *_ in QUADRANTES.values()],
                loc="upper right", fontsize=10, framealpha=0.95)
    for cor, _, _, rotulo, fator_x, fator_y in QUADRANTES.values():
        eixo.text(media_qtd * fator_x, media_margem * fator_y, rotulo, ha="center", fontsize=12,
                  color=cor, **NEGRITO)
    eixo.grid(True, alpha=0.3, linestyle="--")
    sem_moldura(eixo)
    salvar(figura, pasta, "09_matriz_bcg.png")


def _resumo_abc(eixo, curva: list[dict], total_valor: float) -> None:
    """Cartão da curva ABC no resumo executivo."""
    cartao(eixo, (0.3, 12.0), 9.4, 1.3, VERDE_CLARO, VERDE, 3)
    eixo.text(5, 12.9, "CURVA ABC - FATURAMENTO", ha="center", fontsize=14, color=VERDE,
              **NEGRITO)
    for classe, x, y in (("A", 0.5, 12.4), ("B", 0.5, 12.1), ("C", 5.5, 12.4)):
        valores = [d["valor"] for d in curva if d["classe"] == classe]
        soma = sum(valores)
        eixo.text(x, y, f"Classe {classe}: {len(valores)} produtos = R$ {soma:,.0f} "
                        f"({soma / total_valor * 100:.1f}%)",
                  fontsize=11, color=CORES_CLASSE[classe])


def _cartao_destaque(eixo, xy: tuple[float, float], largura: float, fundo: str, cor: str,
                     x_titulo: float, cabecalho: str, tamanho: int) -> None:
    cartao(eixo, xy, largura, 1.3, fundo, cor, 2)
    eixo.text(x_titulo, xy[1] + 0.9, cabecalho, ha="center", fontsize=tamanho, color=cor,
              **NEGRITO)


def _resumo_destaques(eixo, analise: dict[str, Grupos]) -> None:
    """Cartões de tipo, material, revestimento e combinações do resumo executivo."""
    tipos, materiais = analise["por_tipo"], analise["por_material"]

    _cartao_destaque(eixo, (0.3, 10.5), 4.5, VERDE_CLARO, VERDE, 2.5, "TOP TIPO (Faturamento)", 12)
    for i, (nome, g) in enumerate(ordenar(tipos, limite=2)):
        eixo.text(0.5, 10.9 - i * 0.35,
                  f"{nome}: R$ {g['valor'] / 1000:.0f}k ({g['margem_pct']:.1f}%)",
                  fontsize=10, color=PRETO)
    _cartao_destaque(eixo, (5.2, 10.5), 4.5, VERMELHO_CLARO, VERMELHO, 7.5,
                     "CUIDADO - Menor Margem", 12)
    for nome, g in ordenar(tipos, "margem_pct", 1, decrescente=False):
        eixo.text(5.4, 10.9, f"{nome}: {g['margem_pct']:.1f}%", fontsize=10, color=VERMELHO,
                  **NEGRITO)

    _cartao_destaque(eixo, (0.3, 9.0), 4.5, AZUL_CLARO, AZUL, 2.5, "TOP MATERIAL (Faturamento)", 12)
    for i, (nome, g) in enumerate(ordenar(materiais, limite=2)):
        eixo.text(0.5, 9.4 - i * 0.35, f"{nome}: R$ {g['valor'] / 1000:.0f}k", fontsize=10,
                  color=PRETO)
    _cartao_destaque(eixo, (5.2, 9.0), 4.5, VERDE_CLARO, VERDE, 7.5,
                     "Melhor Margem - Material", 12)
    for nome, g in ordenar(materiais, "margem_pct", 1):
        eixo.text(5.4, 9.4, f"{nome}: {g['margem_pct']:.1f}%", fontsize=10, color=VERDE, **NEGRITO)

    cartao(eixo, (0.3, 7.5), 9.4, 1.3, ROXO, ROXO, 2, alpha=0.2)
    eixo.text(5, 8.4, "TOP REVESTIMENTOS (Faturamento)", ha="center", fontsize=12, color=ROXO,
              **NEGRITO)
    eixo.text(0.5, 7.9, " | ".join(f"{nome}: R$ {g['valor'] / 1000:.0f}k" for nome, g in
                                   ordenar(analise["por_revestimento"], limite=3)),
              fontsize=9, color=PRETO)

    for x, x_titulo, fundo, cor, rotulo, decrescente in (
            (0.3, 2.5, VERDE_CLARO, VERDE, "Melhor", True),
            (5.2, 7.5, VERMELHO_CLARO, VERMELHO, "Pior", False)):
        _cartao_destaque(eixo, (x, 6.0), 4.5, fundo, cor, x_titulo,
                         f"{rotulo} Combo (Tipo+Material)", 11)
        combos = ordenar(analise["por_tipo_material"], "margem_pct", 2, decrescente)
        for i, ((tipo, material), g) in enumerate(combos):
            eixo.text(x + 0.2, 6.4 - i * 0.35, f"{tipo}+{material}: {g['margem_pct']:.1f}%",
                      fontsize=9, color=PRETO)


def _resumo_executivo(geral: dict, analise: dict[str, Grupos], curva: list[dict],
                      pasta: Path) -> None:
    figura, eixo = plt.subplots(figsize=(18, 16))
    eixo.set_xlim(0, 10)
    eixo.set_ylim(0, 16)
    eixo.axis("off")
    eixo.text(5, 15.5, "RESUMO EXECUTIVO - ANALISE DE ATRIBUTOS", ha="center", fontsize=20,
              color=PRETO, **NEGRITO)
    eixo.text(5, 15.0, "Portfolio de Lentes - Relatorio de Entrega Final", ha="center",
              fontsize=12, color=CINZA)

    cartao(eixo, (0.3, 13.5), 9.4, 1.3, AZUL_CLARO, AZUL, 3)
    eixo.text(5, 14.4, "NUMEROS GERAIS", ha="center", fontsize=14, color=AZUL, **NEGRITO)
    eixo.text(0.5, 13.9, f"Faturamento Total: R$ {geral['valor']:,.0f}", fontsize=11, color=PRETO)
    eixo.text(0.5, 13.6, f"Quantidade Vendida: {geral['qtd']:,} unidades | "
                         f"Margem Geral: {geral['margem_pct']:.1f}%", fontsize=11, color=PRETO)
    _resumo_abc(eixo, curva, geral["valor"])
    _resumo_destaques(eixo, analise)

    classe_a = [d for d in curva if d["classe"] == "A"]
    parte_a = sum(d["valor"] for d in classe_a) / geral["valor"] * 100
    cartao(eixo, (0.3, 4.5), 9.4, 1.3, AMARELO_CLARO, AMARELO, 2)
    eixo.text(5, 5.4, "RECOMENDACOES DE ACOES", ha="center", fontsize=13, color=AMARELO,
              **NEGRITO)
    eixo.text(0.5, 4.9, f"1. Focar nos {len(classe_a)} produtos Classe A = "
                        f"{parte_a:.0f}% do faturamento", fontsize=10, color=PRETO)
    eixo.text(0.5, 4.5, "2. Analisar composicao dos produtos Classe C para possivel "
                        "descontinuacao", fontsize=10, color=PRETO)
    eixo.text(5, 4.0, "TOP 3 CLASSE A:", fontsize=11, color=VERDE, **NEGRITO)
    for i, d in enumerate(classe_a[:3]):
        eixo.text(5, 3.6 - i * 0.3, f"- {abreviar(d['familia'], 50)}", fontsize=9, color=PRETO)
    eixo.text(5, 2.0, "Resumo de atributos - Analise de Atributos", ha="center", fontsize=9,
              color=CINZA, style="italic")
    salvar(figura, pasta, "10_resumo_executivo.png")


def gerar_graficos(registros: list[dict], pasta: Path = PASTA_SAIDA) -> None:
    """Exporta as dez figuras da análise de atributos."""
    geral = totais(registros)
    analise = cruzar_atributos(registros)
    curva = classificar_abc(analise["por_familia"])
    for arquivo, chave, *opcoes in PAINEIS:
        _painel_atributo(analise[chave], pasta, arquivo, *opcoes)
    for arquivo, chave, *opcoes in HEATMAPS:
        _heatmap(analise[chave], pasta, arquivo, *opcoes)
    _pareto(curva, pasta)
    _top_combinacoes(analise, pasta)
    _matriz_bcg(analise["por_familia"], geral, pasta)
    _resumo_executivo(geral, analise, curva, pasta)


def main() -> None:
    """Imprime os rankings e exporta as figuras."""
    registros = carregar_registros()
    imprimir_relatorio(totais(registros), cruzar_atributos(registros))
    print()
    gerar_graficos(registros)
    print(f"\nFiguras em {PASTA_SAIDA}")


if __name__ == "__main__":
    main()
