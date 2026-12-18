"""Gráficos executivos para apresentação a gestores.

Implementação: Regis Camargo (colaboração técnica).
"""
from pathlib import Path

import matplotlib.patches as mpatches
import numpy as np

from lentes.comum.agregacao import Grupos, agregar, ordenar, percentual, quadrante_bcg, totais
from lentes.comum.caminhos import RESULTADOS
from lentes.comum.console import titulo
from lentes.comum.dados import carregar_registros
from lentes.comum.graficos import (
    AMARELO,
    AZUL,
    CINZA,
    LARANJA,
    ROXO,
    VERDE,
    VERMELHO,
    barras_horizontais,
    cartao,
    cor_por_sinal,
    cortar,
    plt,
    rotular_barras,
    salvar,
    sem_moldura,
)

PASTA_GRAFICOS = RESULTADOS / "graficos"
AZUL_ESCURO = "#1A5276"
VERDE_ESCURO = "#1E8449"
COR_TEXTO = "#2C3E50"
CORES_SERIES = [AZUL, VERDE, LARANJA, ROXO, AMARELO]
ESTILO = {"font.size": 10, "axes.titlesize": 14, "axes.labelsize": 11,
          "xtick.labelsize": 9, "ytick.labelsize": 9}
NEGRITO = {"fontweight": "bold"}
TRACEJADO = {"alpha": 0.3, "linestyle": "--"}


def _faturamento_mensal(registros: list[dict]) -> Grupos:
    meses = agregar(({**r, "Mes": r["Data_Venda"][:7]} for r in registros), "Mes")
    return dict(sorted(meses.items()))


def _dashboard(registros: list[dict], pasta: Path) -> None:
    figura = plt.figure(figsize=(20, 12))
    figura.suptitle("DASHBOARD EXECUTIVO - ANÁLISE DE VENDAS DE LENTES", fontsize=20, y=0.98,
                    **NEGRITO)
    grade = figura.add_gridspec(3, 4, hspace=0.35, wspace=0.3)
    indicadores = [figura.add_subplot(grade[0, coluna]) for coluna in range(4)]
    eixo_familias = figura.add_subplot(grade[1, :2])
    eixo_tipos = figura.add_subplot(grade[1, 2:])
    eixo_meses = figura.add_subplot(grade[2, :])

    _indicadores(indicadores, totais(registros))

    top = ordenar(agregar(registros, "Familia"), "qtd", 8)
    volumes = [g["qtd"] for _, g in top]
    barras_horizontais(eixo_familias, [cortar(nome, 20) for nome, _ in top], volumes,
                       color=[AZUL] * len(volumes), edgecolor="white", height=0.7)
    eixo_familias.set_xlabel("Quantidade Vendida")
    eixo_familias.set_title("TOP 8 FAMÍLIAS - QUANTIDADE", **NEGRITO)
    for i, v in enumerate(volumes):
        eixo_familias.text(v + 0.3, i, str(v), va="center", fontsize=9, **NEGRITO)

    tipos = ordenar(agregar(registros, "Tipo"))
    eixo_tipos.pie([g["valor"] for _, g in tipos], labels=[nome for nome, _ in tipos],
                   autopct="%1.1f%%", colors=CORES_SERIES[:4][:len(tipos)],
                   explode=[0.03] * len(tipos), textprops={"fontsize": 9})
    eixo_tipos.set_title("DISTRIBUIÇÃO POR TIPO DE LENTE", **NEGRITO)

    mensal = _faturamento_mensal(registros)
    meses = list(mensal)
    valores = [g["valor"] for g in mensal.values()]
    eixo_meses.plot(meses, valores, marker="o", linewidth=2.5, markersize=8, color=AZUL,
                    markerfacecolor="white", markeredgewidth=2)
    eixo_meses.fill_between(meses, valores, alpha=0.2, color=AZUL)
    eixo_meses.set_xlabel("Mês")
    eixo_meses.set_ylabel("Faturamento (R$)")
    eixo_meses.set_title("EVOLUÇÃO MENSAL DE FATURAMENTO", **NEGRITO)
    eixo_meses.tick_params(axis="x", rotation=45)
    for mes, v in zip(meses, valores, strict=True):
        eixo_meses.annotate(f"R$ {v / 1000:.0f}k", (mes, v), textcoords="offset points",
                            xytext=(0, 10), ha="center", fontsize=8)
    salvar(figura, pasta, "01_dashboard_executivo.png", ajustar=False)


def _indicadores(eixos: list, geral: dict) -> None:
    """Quatro cartões de indicadores no topo do dashboard."""
    indicadores = (
        ("TOTAL VENDAS", f"R$ {geral['valor']:,.0f}", AZUL),
        ("MARGEM TOTAL", f"R$ {geral['margem']:,.0f} ({geral['margem_pct']:.1f}%)", VERDE),
        ("UNIDADES", f"{geral['qtd']:,}", LARANJA),
        ("TICKET MÉDIO", f"R$ {geral['ticket_medio']:,.0f}", ROXO),
    )
    for eixo, (rotulo, valor, cor) in zip(eixos, indicadores, strict=True):
        eixo.set_xlim(0, 1)
        eixo.set_ylim(0, 1)
        eixo.axis("off")
        cartao(eixo, (0.05, 0.1), 0.9, 0.8, cor, cor, 3, alpha=0.15)
        eixo.text(0.5, 0.75, rotulo, ha="center", va="center", fontsize=10, color=cor, **NEGRITO)
        eixo.text(0.5, 0.4, valor, ha="center", va="center", fontsize=14, color=COR_TEXTO,
                  **NEGRITO)


def _figura_top(familias: Grupos, campo: str, rotulo_x: str, cabecalho: str):
    """Base dos rankings horizontais de 12 famílias."""
    top = ordenar(familias, campo, 12)
    figura, eixo = plt.subplots(figsize=(14, 8))
    nomes = [cortar(nome, 30) for nome, _ in top]
    valores = [g[campo] for _, g in top]
    cores = ([plt.cm.Blues(g) for g in np.linspace(0.3, 1, len(valores))] if campo == "qtd"
             else cor_por_sinal(valores))
    barras_horizontais(eixo, nomes, valores, 10, color=cores, edgecolor="white", height=0.75)
    eixo.set_xlabel(rotulo_x, fontsize=12, **NEGRITO)
    eixo.set_title(cabecalho, fontsize=16, pad=20, color=COR_TEXTO, **NEGRITO)
    sem_moldura(eixo)
    eixo.grid(axis="x", **TRACEJADO)
    return figura, eixo, valores


def _top_vendas(familias: Grupos, pasta: Path) -> None:
    figura, eixo, volumes = _figura_top(familias, "qtd", "Quantidade de Unidades Vendidas",
                                        "TOP 12 FAMÍLIAS MAIS VENDIDAS")
    eixo.set_xlim(0, max(volumes) * 1.15)
    for i, v in enumerate(volumes):
        eixo.text(v + 0.5, i, f"{v} un", va="center", fontsize=10, color=COR_TEXTO, **NEGRITO)
    salvar(figura, pasta, "02_top_familias_vendas.png")


def _top_margem(familias: Grupos, pasta: Path) -> None:
    figura, eixo, margens = _figura_top(familias, "margem", "Margem de Lucro (R$)",
                                        "TOP 12 FAMÍLIAS POR MARGEM DE LUCRO")
    eixo.axvline(x=0, color="black", linewidth=1.5)
    for i, v in enumerate(margens):
        eixo.text(v + (5 if v >= 0 else -5), i, f"R$ {v:,.0f}", va="center",
                  ha="left" if v >= 0 else "right", fontsize=9, **NEGRITO,
                  color="white" if abs(v) > 100 else COR_TEXTO)
    salvar(figura, pasta, "03_top_familias_margem.png")


def _tipos(tipos: Grupos, pasta: Path) -> None:
    ordenados = ordenar(tipos)
    nomes = [nome for nome, _ in ordenados]
    margens = [g["margem_pct"] for _, g in ordenados]
    cores = CORES_SERIES[:4][:len(nomes)]
    figura, (pizza, colunas) = plt.subplots(1, 2, figsize=(16, 7))

    pizza.pie([g["valor"] for _, g in ordenados], labels=nomes, autopct="%1.1f%%", colors=cores,
              explode=[0.03] * len(nomes), textprops={"fontsize": 11, **NEGRITO})
    pizza.set_title("PARTICIPAÇÃO NO FATURAMENTO", fontsize=14, pad=20, **NEGRITO)

    barras = colunas.bar(nomes, margens, color=cores, edgecolor="white", width=0.6)
    colunas.set_ylabel("Margem (%)", fontsize=12, **NEGRITO)
    colunas.set_title("MARGEM POR TIPO DE LENTE", fontsize=14, pad=20, **NEGRITO)
    colunas.axhline(y=0, color="black", linewidth=1)
    for barra, margem in zip(barras, margens, strict=True):
        rotular_barras(colunas, [barra], [f"{margem:.1f}%"], 1 if margem >= 0 else -3,
                       fontsize=11, color="green" if margem >= 0 else "red", **NEGRITO)
    sem_moldura(colunas)
    colunas.grid(axis="y", **TRACEJADO)
    salvar(figura, pasta, "04_analise_tipos.png")


def _materiais(materiais: Grupos, pasta: Path) -> None:
    ordenados = ordenar(materiais)
    nomes = [nome for nome, _ in ordenados]
    valores = [g["valor"] for _, g in ordenados]
    volumes = [g["qtd"] for _, g in ordenados]
    quadros = (
        ("FATURAMENTO POR MATERIAL", "Faturamento (R$)", valores, 200,
         [f"R$ {v:,.0f}" for v in valores]),
        ("VOLUME POR MATERIAL", "Quantidade Vendida", volumes, 1, [f"{v}" for v in volumes]),
    )
    figura, eixos = plt.subplots(1, 2, figsize=(16, 7))
    for eixo, (cabecalho, rotulo_x, dados, folga, textos) in zip(eixos, quadros, strict=True):
        barras_horizontais(eixo, nomes, dados, 11, color=CORES_SERIES[:len(nomes)],
                           edgecolor="white", height=0.6)
        eixo.set_xlabel(rotulo_x, fontsize=12, **NEGRITO)
        eixo.set_title(cabecalho, fontsize=14, pad=20, **NEGRITO)
        for i, (v, texto) in enumerate(zip(dados, textos, strict=True)):
            eixo.text(v + folga, i, texto, va="center", fontsize=9, **NEGRITO)
        eixo.grid(axis="x", **TRACEJADO)
    salvar(figura, pasta, "05_analise_materiais.png")


def _sombrear_quadrantes(eixo, media_qtd: float, media_margem: float) -> None:
    """Colore o fundo dos quatro quadrantes (os limites são relidos a cada preenchimento)."""
    for direita, acima, cor in ((True, True, VERDE), (False, True, AMARELO),
                                (True, False, AZUL), (False, False, VERMELHO)):
        x = [media_qtd, eixo.get_xlim()[1]] if direita else [eixo.get_xlim()[0], media_qtd]
        if acima:
            base, topo = media_margem, eixo.get_ylim()[1]
        else:
            base, topo = eixo.get_ylim()[0], media_margem
        eixo.fill_between(x, [base, base], [topo, topo], alpha=0.1, color=cor)


def _matriz_bcg(familias: Grupos, geral: dict, pasta: Path) -> None:
    media_qtd = geral["qtd"] / len(familias)
    media_margem = geral["margem_pct"]
    cores = {"ESTRELA": VERDE, "VACA": AZUL, "OPORTUNIDADE": AMARELO, "ABACAXI": VERMELHO}
    figura, eixo = plt.subplots(figsize=(14, 10))

    for nome, g in familias.items():
        quadrante = quadrante_bcg(g["qtd"], g["margem_pct"], media_qtd, media_margem)
        ponto = (g["qtd"], g["margem_pct"])
        eixo.scatter(*ponto, s=percentual(g["qtd"], geral["qtd"]) * 30 + 50,
                     c=cores[quadrante.removesuffix("_LEITEIRA")], alpha=0.7,
                     edgecolors="white", linewidths=1.5)
        eixo.annotate(nome[:25], ponto, xytext=(5, 5), textcoords="offset points", fontsize=7,
                      alpha=0.8)

    eixo.axhline(y=media_margem, color="gray", linestyle="--", linewidth=1.5, alpha=0.7)
    eixo.axvline(x=media_qtd, color="gray", linestyle="--", linewidth=1.5, alpha=0.7)
    _sombrear_quadrantes(eixo, media_qtd, media_margem)
    eixo.set_xlabel("QUANTIDADE VENDIDA (Volume)", fontsize=12, **NEGRITO)
    eixo.set_ylabel("MARGEM (%)", fontsize=12, **NEGRITO)
    eixo.set_title("MATRIZ BCG - ANÁLISE ESTRATÉGICA DE PORTFÓLIO", fontsize=16, pad=20,
                   **NEGRITO)
    eixo.legend(handles=[mpatches.Patch(color=cor, label=q, alpha=0.7)
                         for q, cor in cores.items()],
                loc="upper right", fontsize=10, framealpha=0.9)
    for fator_x, fator_y, rotulo, cor in (
            (1.5, 1.3, "ESTRELA\n(Investir)", VERDE_ESCURO),
            (0.3, 1.3, "OPORTUNIDADE\n(Marketing)", "#B7950B"),
            (1.5, 0.5, "VACA LEITEIRA\n(Otimizar)", AZUL_ESCURO),
            (0.3, 0.5, "ABACAXI\n(Descontinuar)", VERMELHO)):
        eixo.text(media_qtd * fator_x, media_margem * fator_y, rotulo, ha="center", fontsize=9,
                  color=cor, **NEGRITO)
    eixo.grid(True, **TRACEJADO)
    sem_moldura(eixo)
    salvar(figura, pasta, "06_matriz_bcg.png")


def _evolucao_mensal(mensal: Grupos, pasta: Path) -> None:
    meses = list(mensal)
    valores = [g["valor"] for g in mensal.values()]
    volumes = [g["qtd"] for g in mensal.values()]
    figura, (linha, colunas) = plt.subplots(2, 1, figsize=(14, 10))

    linha.plot(meses, valores, marker="o", linewidth=3, markersize=10, color=AZUL,
               markerfacecolor="white", markeredgewidth=2.5)
    linha.fill_between(meses, valores, alpha=0.2, color=AZUL)
    linha.set_ylabel("Faturamento (R$)", fontsize=12, **NEGRITO)
    linha.set_title("EVOLUÇÃO MENSAL DE FATURAMENTO", fontsize=14, pad=15, **NEGRITO)
    linha.grid(True, **TRACEJADO)
    for mes, v in zip(meses, valores, strict=True):
        linha.annotate(f"R$ {v / 1000:.0f}k", (mes, v), textcoords="offset points",
                       xytext=(0, 12), ha="center", fontsize=9, **NEGRITO)

    barras = colunas.bar(meses, volumes, color=LARANJA, edgecolor="white", width=0.6)
    colunas.set_ylabel("Unidades Vendidas", fontsize=12, **NEGRITO)
    colunas.set_title("VOLUME MENSAL DE VENDAS", fontsize=14, pad=15, **NEGRITO)
    colunas.grid(axis="y", **TRACEJADO)
    rotular_barras(colunas, barras, [f"{q}" for q in volumes], 1, fontsize=9, **NEGRITO)

    for eixo in (linha, colunas):
        eixo.tick_params(axis="x", rotation=45)
        sem_moldura(eixo)
    salvar(figura, pasta, "07_evolucao_mensal.png")


def _heatmap_tipo_material(registros: list[dict], pasta: Path) -> None:
    celulas = agregar(registros, "Tipo", "Material")
    tipos = list(dict.fromkeys(r["Tipo"] for r in registros))
    materiais = list(dict.fromkeys(r["Material"] for r in registros))
    valores = np.array([[celulas.get((t, m), {}).get("valor", 0) for m in materiais]
                        for t in tipos], dtype=float)
    relativos = valores / valores.max() * 100 if valores.max() > 0 else valores

    figura, eixo = plt.subplots(figsize=(12, 6))
    imagem = eixo.imshow(relativos, cmap="YlOrRd", aspect="auto")
    eixo.set_xticks(range(len(materiais)))
    eixo.set_yticks(range(len(tipos)))
    eixo.set_xticklabels(materiais, fontsize=11)
    eixo.set_yticklabels(tipos, fontsize=11)
    eixo.set_xlabel("MATERIAL", fontsize=12, **NEGRITO)
    eixo.set_ylabel("TIPO DE LENTE", fontsize=12, **NEGRITO)
    eixo.set_title("HEATMAP: VALOR VENDIDO POR TIPO × MATERIAL ( % )", fontsize=14, pad=20,
                   **NEGRITO)
    figura.colorbar(imagem, ax=eixo, label="% do Máximo")
    for (i, j), valor in np.ndenumerate(valores):
        eixo.text(j, i, f"{valor:,.0f}", ha="center", va="center", fontsize=9, **NEGRITO,
                  color="white" if relativos[i, j] > 50 else COR_TEXTO)
    salvar(figura, pasta, "08_heatmap_tipo_material.png")


def _pizza_familias(familias: Grupos, pasta: Path) -> None:
    top = ordenar(familias, limite=8)
    no_top = {nome for nome, _ in top}
    outros = sum(g["valor"] for nome, g in familias.items() if nome not in no_top)
    rotulos = [cortar(nome, 20) for nome, _ in top] + ["OUTROS"]
    valores = [g["valor"] for _, g in top] + [outros]
    cores = [*CORES_SERIES, "#17A2B8", CINZA, "#343A40", CINZA]

    figura, eixo = plt.subplots(figsize=(12, 10))
    *_, percentuais = eixo.pie(
        valores, labels=rotulos, autopct="%1.1f%%", colors=cores[:len(rotulos)],
        explode=[0.02] * len(rotulos), textprops={"fontsize": 10}, pctdistance=0.75)
    for texto in percentuais:
        texto.set_fontsize(9)
        texto.set_fontweight("bold")
        texto.set_color("white")
    eixo.set_title("PARTICIPAÇÃO NO FATURAMENTO - TOP 8 FAMÍLIAS + OUTROS", fontsize=14, pad=20,
                   **NEGRITO)
    eixo.text(0, -1.3, f"TOTAL: R$ {sum(valores):,.2f}", ha="center", fontsize=12,
              color=COR_TEXTO, **NEGRITO)
    salvar(figura, pasta, "09_pizza_familias.png")


def _comparativo_margem(familias: Grupos, tipos: Grupos, materiais: Grupos, pasta: Path) -> None:
    top = ordenar(familias, "margem_pct", 5)
    quadros = (
        ("TOP 5 MARGEM % - FAMÍLIAS", [(nome[:15], g) for nome, g in top], 0.5),
        ("MARGEM % - POR TIPO", list(tipos.items()), 0.3),
        ("MARGEM % - POR MATERIAL", list(materiais.items()), 0.3),
    )
    figura, eixos = plt.subplots(1, 3, figsize=(18, 6))
    for eixo, (cabecalho, itens, folga) in zip(eixos, quadros, strict=True):
        margens = [g["margem_pct"] for _, g in itens]
        barras = eixo.bar([nome for nome, _ in itens], margens, color=cor_por_sinal(margens),
                          edgecolor="white", width=0.6)
        eixo.set_title(cabecalho, fontsize=12, **NEGRITO)
        eixo.set_ylabel("Margem (%)", fontsize=10)
        eixo.tick_params(axis="x", rotation=30)
        rotular_barras(eixo, barras, [f"{m:.1f}%" for m in margens], folga, fontsize=9, **NEGRITO)
        eixo.axhline(y=0, color="black", linewidth=0.5)
        sem_moldura(eixo)
    salvar(figura, pasta, "10_comparativo_margem.png")


def gerar_graficos(registros: list[dict], pasta: Path = PASTA_GRAFICOS) -> None:
    """Exporta os dez gráficos executivos."""
    titulo("GRÁFICOS EXECUTIVOS")
    familias = agregar(registros, "Familia")
    tipos = agregar(registros, "Tipo")
    materiais = agregar(registros, "Material")
    with plt.rc_context(ESTILO):
        _dashboard(registros, pasta)
        _top_vendas(familias, pasta)
        _top_margem(familias, pasta)
        _tipos(tipos, pasta)
        _materiais(materiais, pasta)
        _matriz_bcg(familias, totais(registros), pasta)
        _evolucao_mensal(_faturamento_mensal(registros), pasta)
        _heatmap_tipo_material(registros, pasta)
        _pizza_familias(familias, pasta)
        _comparativo_margem(familias, tipos, materiais, pasta)
    print(f"\nFiguras em {pasta}")


def main() -> None:
    """Carrega a base e exporta os gráficos."""
    gerar_graficos(carregar_registros())


if __name__ == "__main__":
    main()
