"""Painel de decisão estratégica: o que investir, vender mais, melhorar ou descontinuar.

Implementação: Regis Camargo (colaboração técnica).
"""
from pathlib import Path

import matplotlib.patches as mpatches

from lentes.comum.agregacao import Grupos, agregar, ordenar, percentual, totais
from lentes.comum.caminhos import RESULTADOS
from lentes.comum.console import titulo
from lentes.comum.dados import carregar_registros
from lentes.comum.graficos import (
    AMARELO,
    AMARELO_CLARO,
    AZUL,
    AZUL_CLARO,
    CINZA,
    CINZA_CLARO,
    PRETO,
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

PASTA_GRAFICOS = RESULTADOS / "graficos_decisao"
ESTILO = {"font.size": 11, "axes.titlesize": 14, "axes.labelsize": 12,
          "xtick.labelsize": 10, "ytick.labelsize": 10}
OURO = "#B7950B"
NEGRITO = {"fontweight": "bold"}
PESO_VENDA, PESO_MARGEM, PESO_PARTICIPACAO = 0.35, 0.40, 0.25

Produtos = list[tuple[str, dict]]


def pontuar(familia: dict, media_margem: float, media_qtd: float) -> float:
    """Pontuação de 0 a 100 por margem, volume e participação nas unidades."""
    margem, qtd, participacao = familia["margem_pct"], familia["qtd"], familia["part_qtd"]
    if margem >= media_margem * 1.2:
        nota_margem = 100
    elif margem >= media_margem:
        nota_margem = 80
    elif margem >= 0:
        nota_margem = 50
    else:
        nota_margem = max(0, 30 + margem)

    if qtd >= media_qtd * 1.5:
        nota_venda = 100
    elif qtd >= media_qtd:
        nota_venda = 70
    else:
        nota_venda = 40 if qtd >= media_qtd * 0.5 else 20

    if participacao >= 2:
        nota_part = 100
    elif participacao >= 1:
        nota_part = 70
    else:
        nota_part = 40 if participacao >= 0.5 else 20

    # Combina margem (40%), volume (35%) e participação (25%) na ordem dos termos abaixo.
    return (PESO_MARGEM * nota_margem + PESO_VENDA * nota_venda
            + PESO_PARTICIPACAO * nota_part)


def _decisao(margem: float, qtd: float, media_margem: float, media_qtd: float) -> str:
    if margem < 0:
        return "descontinuar" if qtd < media_qtd * 0.3 else "melhorar"
    if margem >= media_margem and qtd >= media_qtd:
        return "investir"
    if margem >= media_margem * 0.8 and qtd >= media_qtd * 0.7:
        return "vender_mais"
    return "melhorar" if qtd >= media_qtd else "descontinuar"


def classificar_produtos(familias: Grupos, media_margem: float,
                         media_qtd: float) -> dict[str, Produtos]:
    """Separa as famílias nas quatro decisões, da maior para a menor pontuação.

    "descontinuar" é ordenado pela margem em reais, da pior para a melhor.
    """
    grupos: dict[str, Produtos] = {
        "investir": [], "vender_mais": [], "melhorar": [], "descontinuar": []}
    for nome, f in familias.items():
        grupos[_decisao(f["margem_pct"], f["qtd"], media_margem, media_qtd)].append((nome, f))
    for decisao, produtos in grupos.items():
        if decisao == "descontinuar":
            produtos.sort(key=lambda par: par[1]["margem"])
        else:
            produtos.sort(key=lambda par: pontuar(par[1], media_margem, media_qtd), reverse=True)
    return grupos


def _soma(produtos: Produtos, campo: str) -> float:
    return sum(f[campo] for _, f in produtos)


def _perda(produtos: Produtos) -> float:
    return abs(sum(f["margem"] for _, f in produtos if f["margem"] < 0))


def _exemplos(produtos: Produtos) -> str:
    """Até dois nomes; traço quando não há produto na categoria."""
    return ", ".join(abreviar(nome, 40) for nome, _ in produtos[:2]) or "—"


def _figura_de_texto(largura: float, altura: float, limite_y: float):
    figura, eixo = plt.subplots(figsize=(largura, altura))
    eixo.set_xlim(0, 10)
    eixo.set_ylim(0, limite_y)
    eixo.axis("off")
    return figura, eixo


def _listar(eixo, y_inicial: float, linhas: list[str], fonte: int, cor: str) -> None:
    for i, linha in enumerate(linhas):
        eixo.text(0.8, y_inicial - i * 0.35, f"{i + 1}. {linha}", fontsize=fonte, color=cor)


def _semaforo(grupos: dict[str, Produtos], geral: dict, pasta: Path) -> None:
    investir, melhorar = grupos["investir"], grupos["melhorar"]
    descontinuar = grupos["descontinuar"]
    figura, eixo = _figura_de_texto(18, 12, 12)
    centro = {"ha": "center", "va": "center"}
    eixo.text(5, 11.5, "PAINEL DE DECISAO ESTRATEGICA", fontsize=22, color=PRETO, **centro,
              **NEGRITO)
    eixo.text(5, 11.0, "Recomendacoes Baseadas em Dados - Portfolio de Lentes", fontsize=13,
              color=CINZA, **centro)

    cartao(eixo, (0.3, 8.0), 9.4, 2.7, VERDE_CLARO, VERDE, 4)
    media = _soma(investir, "margem_pct") / len(investir) if investir else 0
    eixo.text(0.6, 10.4, "VERDE - INVISTA", fontsize=16, color=VERDE, va="center", **NEGRITO)
    eixo.text(3.5, 10.4, f"{len(investir)} produtos", fontsize=12, color=CINZA, va="center")
    eixo.text(6.5, 10.4, f"Valor: R$ {_soma(investir, 'valor'):,.0f}", fontsize=12, va="center",
              **NEGRITO)
    eixo.text(8.7, 10.4, f"Margem: {media:.1f}%", fontsize=12, color=VERDE, va="center",
              **NEGRITO)
    eixo.text(0.6, 9.8, f"Faturamento: R$ {_soma(investir, 'valor'):,.0f} | "
                        f"Margem: R$ {_soma(investir, 'margem'):,.0f}", fontsize=10, color=VERDE)
    _listar(eixo, 9.2, [abreviar(nome, 60) for nome, _ in investir[:6]], 10, PRETO)

    cartao(eixo, (0.3, 4.5), 9.4, 3.3, AMARELO_CLARO, AMARELO, 4)
    eixo.text(0.6, 7.5, "AMARELO - PRECISA MELHORAR", fontsize=16, color=OURO, va="center",
              **NEGRITO)
    eixo.text(5.5, 7.5, f"{len(melhorar)} produtos", fontsize=12, color=CINZA, va="center")
    eixo.text(7.5, 7.5, f"Perda: R$ {_perda(melhorar):,.0f}", fontsize=12, color=OURO,
              va="center", **NEGRITO)
    eixo.text(0.6, 6.9, f"Perda total produtos negativos: R$ {_perda(melhorar):,.0f}",
              fontsize=10, color=OURO)
    negativos = [(nome, f) for nome, f in melhorar if f["margem"] < 0][:6]
    _listar(eixo, 6.4, [f"{abreviar(nome, 60)} | Margem: {f['margem_pct']:.1f}%"
                        for nome, f in negativos], 9, VERMELHO)

    cartao(eixo, (0.3, 0.3), 9.4, 4.0, VERMELHO_CLARO, VERMELHO, 4)
    eixo.text(0.6, 4.0, "VERMELHO - DESCONTINUE", fontsize=16, color=VERMELHO, va="center",
              **NEGRITO)
    eixo.text(5.0, 4.0, f"{len(descontinuar)} produtos", fontsize=12, color=CINZA, va="center")
    eixo.text(7.2, 4.0, f"Perda: R$ {abs(_soma(descontinuar, 'margem')):,.0f}", fontsize=12,
              color=VERMELHO, va="center", **NEGRITO)
    _listar(eixo, 3.5, [abreviar(nome, 55) for nome, _ in descontinuar[:8]], 9, PRETO)

    eixo.text(5, 0.1, f"Faturamento Total: R$ {geral['valor']:,.0f} | Margem Total: "
                      f"R$ {geral['margem']:,.0f} ({geral['margem_pct']:.1f}%)",
              fontsize=11, style="italic", color=CINZA, **centro)
    salvar(figura, pasta, "01_semaforo_decisao.png")


def _barras_de_familias(produtos: Produtos, campo: str, pasta: Path, arquivo: str, *,
                        estilo: dict, rotulo_x: str, cabecalho: str, cor: str,
                        rotulos: list[tuple[float, str]], rodape: str,
                        estilo_rodape: dict, caixa: tuple[str, str], linha_zero: float = 0,
                        alinhamento: str = "left") -> None:
    """Ranking horizontal com um rótulo por barra e uma caixa de resumo."""
    figura, eixo = plt.subplots(figsize=(18, 12))
    barras_horizontais(eixo, [abreviar(nome, 55) for nome, _ in produtos],
                       [f[campo] for _, f in produtos], 11, height=0.75, **estilo)
    eixo.set_xlabel(rotulo_x, fontsize=13, **NEGRITO)
    eixo.set_title(cabecalho, fontsize=18, pad=20, color=cor, **NEGRITO)
    if linha_zero:
        eixo.axvline(x=0, color="black", linewidth=linha_zero)
    for i, (x, texto) in enumerate(rotulos):
        eixo.text(x, i, texto, va="center", ha=alinhamento, fontsize=10, color=cor, **NEGRITO)
    if alinhamento == "right" and produtos:
        # Barras negativas: folga à esquerda para o rótulo não cobrir o nome da família.
        eixo.set_xlim(min(f[campo] for _, f in produtos) * 1.4, 0)
    elif campo == "qtd" and produtos:
        eixo.set_xlim(0, max(f[campo] for _, f in produtos) * 1.6)
    fundo, borda = caixa
    eixo.text(0, -1.2, rodape, ha=alinhamento, **estilo_rodape, **NEGRITO,
              bbox={"boxstyle": "round", "facecolor": fundo, "alpha": 0.5, "edgecolor": borda})
    sem_moldura(eixo)
    eixo.grid(axis="x", alpha=0.3, linestyle="--")
    salvar(figura, pasta, arquivo)


def _ranking_positivo(produtos: Produtos, pasta: Path, arquivo: str, cabecalho: str, cor: str,
                      cor_clara: str, rodape: str) -> None:
    top = produtos[:15]
    _barras_de_familias(
        top, "margem_pct", pasta, arquivo,
        estilo={"color": cor, "edgecolor": "white", "alpha": 0.85}, rotulo_x="Margem (%)",
        cabecalho=cabecalho, cor=cor, linha_zero=1,
        rotulos=[(f["margem_pct"] + 0.3,
                  f"{f['margem_pct']:.1f}% | R$ {f['valor']:,.0f} | {f['qtd']} un")
                 for _, f in top],
        rodape=rodape, estilo_rodape={"fontsize": 12, "color": cor}, caixa=(cor_clara, cor))


def _investir_e_vender(grupos: dict[str, Produtos], pasta: Path) -> None:
    investir = grupos["investir"][:15]
    _ranking_positivo(
        investir, pasta, "02_top_investir.png", "TOP 15 - PRODUTOS PARA INVESTIR", VERDE,
        VERDE_CLARO, f"Total: R$ {_soma(investir, 'valor'):,.0f} | "
                     f"Margem: R$ {_soma(investir, 'margem'):,.0f}")
    vender = grupos["vender_mais"][:15]
    media = _soma(vender, "margem_pct") / len(vender) if vender else 0
    _ranking_positivo(
        vender, pasta, "03_vender_mais.png", "TOP 15 - PRODUTOS PARA VENDER MAIS", AZUL,
        AZUL_CLARO, f"Potencial: R$ {_soma(vender, 'valor'):,.0f} | Margem média: {media:.1f}%")


def _cuidado_margem(melhorar: Produtos, pasta: Path) -> None:
    negativos = sorted((p for p in melhorar if p[1]["margem_pct"] < 0),
                       key=lambda par: par[1]["margem_pct"])
    top = negativos[:18]
    perda = sum(abs(f["margem"]) for _, f in negativos)
    _barras_de_familias(
        top, "margem_pct", pasta, "04_cuidado_margem.png",
        estilo={"color": VERMELHO, "edgecolor": "white", "alpha": 0.85}, rotulo_x="Margem (%)",
        cabecalho="CUIDADO! PRODUTOS COM MARGEM NEGATIVA", cor=VERMELHO, linha_zero=2,
        rotulos=[(f["margem_pct"] - 0.5,
                  f"{f['margem_pct']:.1f}% | Perda: R$ {abs(f['margem']):,.0f}") for _, f in top],
        alinhamento="right",
        rodape=f"PERDA TOTAL: R$ {perda:,.0f} em {len(negativos)} produtos",
        estilo_rodape={"fontsize": 13, "color": VERMELHO}, caixa=(VERMELHO_CLARO, VERMELHO))


def _descontinuar(descontinuar: Produtos, pasta: Path) -> None:
    top = descontinuar[:18]
    _barras_de_familias(
        top, "qtd", pasta, "05_descontinuar.png",
        estilo={"color": VERMELHO_CLARO, "edgecolor": VERMELHO},
        rotulo_x="Quantidade Vendida", cabecalho="TOP 18 - CANDIDATOS A DESCONTINUAÇÃO",
        cor=VERMELHO,
        rotulos=[(f["qtd"] + 0.2,
                  f"{f['qtd']} un | Margem: {f['margem_pct']:.1f}% | R$ {f['valor']:,.0f}")
                 for _, f in top],
        rodape=f"Descontinuar {len(descontinuar)} produtos | "
               f"Valor afetado: R$ {_soma(descontinuar, 'valor'):,.0f}",
        estilo_rodape={"fontsize": 12, "color": PRETO}, caixa=(VERMELHO_CLARO, VERMELHO))


def _zona(familia: dict, media_margem: float, media_qtd: float) -> str:
    """Zona visual da matriz de decisão (cortes próprios, mais largos que a classificação)."""
    margem, qtd = familia["margem_pct"], familia["qtd"]
    if margem >= media_margem and qtd >= media_qtd:
        return "investir"
    if margem >= 0 and qtd >= media_qtd:
        return "vender_mais"
    if margem >= media_margem * 0.5 and qtd >= media_qtd * 0.5:
        return "melhorar"
    return "descontinuar"


def _matriz_decisao(familias: Grupos, media_margem: float, media_qtd: float, pasta: Path) -> None:
    # zona: (cor, opacidade, legenda, rótulo, posição x e y em múltiplos da média)
    zonas = {
        "investir": (VERDE, 0.8, "INVESTIR (Alta Margem + Alto Volume)", "INVESTIR", 1.6, 1.3),
        "vender_mais": (AZUL, 0.7, "VENDER MAIS (Margem OK + Alto Volume)", "VENDER MAIS",
                        0.25, 1.3),
        "melhorar": (AMARELO, 0.7, "MELHORAR (Baixa Margem ou Volume)", "MELHORAR", 1.6, 0.3),
        "descontinuar": (VERMELHO, 0.6, "DESCONTINUAR (Baixa Margem + Baixo Volume)",
                         "DESCONTINUAR", 0.25, 0.3),
    }
    figura, eixo = plt.subplots(figsize=(16, 12))
    for nome, f in familias.items():
        ponto = (f["qtd"], f["margem_pct"])
        cor, opacidade, *_ = zonas[_zona(f, media_margem, media_qtd)]
        eixo.scatter(*ponto, s=f["part_valor"] * 10 + 50, c=cor, alpha=opacidade,
                     edgecolors="white", linewidths=2)
        eixo.annotate(abreviar(nome, 20), ponto, xytext=(5, 5), textcoords="offset points",
                      fontsize=7, alpha=0.9)

    eixo.axhline(y=media_margem, color=CINZA, linestyle="--", linewidth=2, alpha=0.7)
    eixo.axvline(x=media_qtd, color=CINZA, linestyle="--", linewidth=2, alpha=0.7)
    eixo.axhline(y=0, color="black", linewidth=1.5, alpha=0.5)
    eixo.set_xlabel("QUANTIDADE VENDIDA (Volume)", fontsize=14, **NEGRITO)
    eixo.set_ylabel("MARGEM (%)", fontsize=14, **NEGRITO)
    eixo.set_title("MATRIZ DE DECISAO - ONDE INVESTIR VS DESCONTINUAR", fontsize=16, pad=20,
                   **NEGRITO)
    eixo.legend(handles=[mpatches.Patch(color=cor, label=legenda, alpha=opacidade)
                         for cor, opacidade, legenda, *_ in zonas.values()],
                loc="upper right", fontsize=10, framealpha=0.95)
    for cor, _, _, rotulo, fator_x, fator_y in zonas.values():
        eixo.text(media_qtd * fator_x, media_margem * fator_y, rotulo, ha="center", fontsize=13,
                  color=cor, **NEGRITO)
    eixo.grid(True, alpha=0.3, linestyle="--")
    sem_moldura(eixo)
    salvar(figura, pasta, "06_matriz_decisao.png")


def _comparativo(tipos: Grupos, materiais: Grupos, pasta: Path) -> None:
    figura, eixos = plt.subplots(2, 2, figsize=(18, 14))
    figura.suptitle("ANALISE POR TIPO E MATERIAL", fontsize=18, y=1.02, **NEGRITO)
    colunas = (("TIPO DE LENTE", "TIPO", tipos), ("MATERIAL", "MATERIAL", materiais))
    for coluna, (rotulo_margem, rotulo_valor, grupos) in enumerate(colunas):
        ordenados = ordenar(grupos, "margem_pct")
        nomes = [nome for nome, _ in ordenados]
        margens = [g["margem_pct"] for _, g in ordenados]
        valores = [g["valor"] for _, g in ordenados]
        quadros = (
            (f"MARGEM POR {rotulo_margem}", "Margem (%)", margens, cor_por_sinal(margens),
             [f"{m:.1f}%\n(R$ {v / 1000:.0f}k)" for m, v in zip(margens, valores, strict=True)],
             [0.5 if m >= 0 else -2 for m in margens]),
            (f"FATURAMENTO POR {rotulo_valor} (R$)", "Faturamento (R$)", valores, AZUL,
             [f"R$ {v / 1000:.0f}k" for v in valores], 500),
        )
        for eixo, (cabecalho, eixo_y, alturas, cor, textos, folgas) in zip(
                eixos[:, coluna], quadros, strict=True):
            barras = eixo.bar(nomes, alturas, color=cor, edgecolor="white", width=0.6)
            eixo.set_title(cabecalho, fontsize=13, **NEGRITO)
            eixo.set_ylabel(eixo_y, fontsize=11)
            if eixo_y == "Margem (%)":
                eixo.axhline(y=0, color="black", linewidth=1)
            rotular_barras(eixo, barras, textos, folgas, fontsize=10, **NEGRITO)
            sem_moldura(eixo)
    salvar(figura, pasta, "07_comparativo_tipo_material.png")


def _acoes(eixo, grupos: dict[str, Produtos]) -> None:
    """Os quatro cartões de ação do plano."""
    investir, vender = grupos["investir"], grupos["vender_mais"]
    melhorar, descontinuar = grupos["melhorar"], grupos["descontinuar"]

    valor, margem = _soma(investir, "valor"), _soma(investir, "margem")
    cartao(eixo, (0.3, 11.2), 9.4, 1.6, VERDE_CLARO, VERDE, 3)
    eixo.text(0.5, 12.5, "ACAO 1: INVISTA NESSES PRODUTOS", fontsize=14, color=VERDE, **NEGRITO)
    eixo.text(0.5, 12.0, f"{len(investir)} produtos de ALTA MARGEM e ALTO VOLUME", fontsize=11,
              color=CINZA)
    eixo.text(0.5, 11.5, f"Faturamento: R$ {valor:,.0f} | Margem: R$ {margem:,.0f} "
                         f"({percentual(margem, valor):.1f}%)",
              fontsize=11, color=VERDE, **NEGRITO)
    eixo.text(0.5, 11.0, f"Exemplos: {_exemplos(investir)}", fontsize=10, color=PRETO)

    cartao(eixo, (0.3, 9.4), 9.4, 1.6, AZUL_CLARO, AZUL, 3)
    eixo.text(0.5, 10.7, "ACAO 2: VENDA MAIS DESTES", fontsize=14, color=AZUL, **NEGRITO)
    eixo.text(0.5, 10.2, f"{len(vender)} produtos com POTENCIAL DE CRESCIMENTO", fontsize=11,
              color=CINZA)
    eixo.text(0.5, 9.7, f"Faturamento: R$ {_soma(vender, 'valor'):,.0f}", fontsize=11,
              color=AZUL, **NEGRITO)
    eixo.text(0.5, 9.2, f"Exemplos: {_exemplos(vender)}", fontsize=10, color=PRETO)

    cartao(eixo, (0.3, 7.6), 9.4, 1.6, AMARELO_CLARO, AMARELO, 3)
    eixo.text(0.5, 8.9, "ACAO 3: PRECISA MELHORAR - REVISAR CUSTOS", fontsize=14, color=OURO,
              **NEGRITO)
    eixo.text(0.5, 8.4, f"{len(melhorar)} produtos com margem BAIXA ou ZERO", fontsize=11,
              color=CINZA)
    eixo.text(0.5, 7.9, f"Perda atual: R$ {_perda(melhorar):,.0f}", fontsize=11, color=OURO,
              **NEGRITO)
    if pior := next((nome for nome, f in melhorar if f["margem"] < 0), None):
        eixo.text(0.5, 7.4, f"Pior: {abreviar(pior, 50)}", fontsize=9, color=VERMELHO)

    cartao(eixo, (0.3, 5.8), 9.4, 1.6, VERMELHO_CLARO, VERMELHO, 3)
    eixo.text(0.5, 7.1, "ACAO 4: DESCONTINUE OU SUBSTITUA", fontsize=14, color=VERMELHO,
              **NEGRITO)
    eixo.text(0.5, 6.6, f"{len(descontinuar)} produtos com PESSIMA performance", fontsize=11,
              color=CINZA)
    eixo.text(0.5, 6.1, f"Faturamento: R$ {_soma(descontinuar, 'valor'):,.0f} | "
                        f"Perda: R$ {abs(_soma(descontinuar, 'margem')):,.0f}",
              fontsize=11, color=VERMELHO, **NEGRITO)
    eixo.text(0.5, 5.6, f"Exemplos: {_exemplos(descontinuar)}", fontsize=9, color=PRETO)


def _plano_acao(grupos: dict[str, Produtos], geral: dict, tipos: Grupos, materiais: Grupos,
                pasta: Path) -> None:
    figura, eixo = _figura_de_texto(18, 14, 14)
    eixo.text(5, 13.5, "PLANO DE ACAO - RESUMO EXECUTIVO", ha="center", fontsize=20,
              color=PRETO, **NEGRITO)
    eixo.text(5, 13.0, "Recomendacoes estrategicas para o portfolio de lentes", ha="center",
              fontsize=12, color=CINZA)
    _acoes(eixo, grupos)

    for xy in ((0.3, 4.0), (5.2, 4.0), (0.3, 2.2), (5.2, 2.2)):
        cartao(eixo, xy, 4.5, 1.5, CINZA_CLARO, CINZA, 2, alpha=0.5)
    subtitulo = {"fontsize": 12, **NEGRITO}
    destaque = {"fontsize": 11, **NEGRITO}

    eixo.text(0.5, 5.2, "RESUMO FINANCEIRO", color=PRETO, **subtitulo)
    eixo.text(0.5, 4.7, f"Faturamento Total: R$ {geral['valor']:,.0f}", fontsize=11, color=PRETO)
    eixo.text(0.5, 4.2, f"Margem Total: R$ {geral['margem']:,.0f} ({geral['margem_pct']:.1f}%)",
              color=VERDE if geral["margem"] > 0 else VERMELHO, **destaque)
    for x, y, cabecalho, grupos_top in ((5.4, 5.2, "TOP POR TIPO", tipos),
                                        (0.5, 3.4, "TOP POR MATERIAL", materiais)):
        eixo.text(x, y, cabecalho, color=PRETO, **subtitulo)
        for i, (nome, g) in enumerate(ordenar(grupos_top, "margem_pct", 2)):
            eixo.text(x, y - 0.5 - i * 0.4,
                      f"{nome}: {g['margem_pct']:.1f}% (R$ {g['valor'] / 1000:.0f}k)",
                      color=VERDE, **destaque)
    eixo.text(5.4, 3.4, "CUIDADO", color=VERMELHO, **subtitulo)
    for nome, g in ordenar(tipos, "margem_pct", 1, decrescente=False):
        eixo.text(5.4, 2.9, f"{nome}: {g['margem_pct']:.1f}%", color=VERMELHO, **destaque)

    eixo.text(5, 1.2, "PRIORIDADES IMEDIATAS:", ha="center", fontsize=13, color=PRETO, **NEGRITO)
    eixo.text(5, 0.8, f"1. Aumentar estoque dos {len(grupos['investir'])} melhores | "
                      f"2. Marketing para {len(grupos['vender_mais'])} produtos | "
                      f"3. Revisar custos dos {len(grupos['melhorar'])} | "
                      f"4. Descontinuar {len(grupos['descontinuar'])}",
              ha="center", fontsize=10, color=CINZA, style="italic")
    salvar(figura, pasta, "08_plano_acao.png")


def _ranking(familias: Grupos, pasta: Path) -> None:
    ranking = ordenar(familias, "margem")
    figura, eixos = plt.subplots(1, 2, figsize=(20, 12))
    figura.suptitle("RANKING COMPLETO: QUEM GANHA E QUEM PERDE", fontsize=18, y=1.02, **NEGRITO)
    quadros = (("TOP 12 - MAIORES MARGENS (GANHADORES)", ranking[:12], VERDE),
               ("TOP 12 - MENORES MARGENS (PERDA)", ranking[-12:], VERMELHO))
    for eixo, (cabecalho, itens, cor) in zip(eixos, quadros, strict=True):
        margens = [f["margem"] for _, f in itens]
        folga = (max(margens) * 0.01 if cor == VERDE
                 else -max(abs(m) for m in margens) * 0.15)
        barras_horizontais(eixo, [abreviar(nome, 50) for nome, _ in itens], margens, 11,
                           color=cor, edgecolor="white", height=0.75)
        eixo.set_xlabel("Margem (R$)", fontsize=12, **NEGRITO)
        eixo.set_title(cabecalho, fontsize=13, color=cor, **NEGRITO)
        for i, (_, f) in enumerate(itens):
            eixo.text(f["margem"] + folga, i,
                      f"R$ {f['margem']:,.0f} (R$ {f['valor'] / 1000:.0f}k)", va="center",
                      fontsize=10, color=cor, **NEGRITO)
        eixo.axvline(x=0, color="black", linewidth=1)
        sem_moldura(eixo)
    salvar(figura, pasta, "09_ranking_ganhadores_perdedores.png")


def gerar_painel(registros: list[dict], pasta: Path = PASTA_GRAFICOS) -> None:
    """Classifica as famílias e exporta as nove figuras do painel."""
    titulo("PAINEL DE DECISÃO ESTRATÉGICA")
    geral = totais(registros)
    familias = agregar(registros, "Familia")
    for familia in familias.values():
        familia["part_qtd"] = percentual(familia["qtd"], geral["qtd"])
        familia["part_valor"] = percentual(familia["valor"], geral["valor"])
    tipos = agregar(registros, "Tipo")
    materiais = agregar(registros, "Material")
    media_margem = geral["margem_pct"]
    media_qtd = geral["qtd"] / len(familias)
    grupos = classificar_produtos(familias, media_margem, media_qtd)

    print(f"  Verde    (investir)     : {len(grupos['investir'])}")
    print(f"  Azul     (vender mais)  : {len(grupos['vender_mais'])}")
    print(f"  Amarelo  (melhorar)     : {len(grupos['melhorar'])}")
    print(f"  Vermelho (descontinuar) : {len(grupos['descontinuar'])}\n")

    with plt.rc_context(ESTILO):
        _semaforo(grupos, geral, pasta)
        _investir_e_vender(grupos, pasta)
        _cuidado_margem(grupos["melhorar"], pasta)
        _descontinuar(grupos["descontinuar"], pasta)
        _matriz_decisao(familias, media_margem, media_qtd, pasta)
        _comparativo(tipos, materiais, pasta)
        _plano_acao(grupos, geral, tipos, materiais, pasta)
        _ranking(familias, pasta)
    print(f"\nFiguras em {pasta}")


def main() -> None:
    """Carrega a base e exporta o painel."""
    gerar_painel(carregar_registros())


if __name__ == "__main__":
    main()
