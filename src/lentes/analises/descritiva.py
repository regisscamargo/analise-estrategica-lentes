"""Análise descritiva de vendas: relatório textual e gráficos básicos.

Implementação: Regis Camargo (colaboração técnica).
"""
import io
from collections import Counter
from contextlib import redirect_stdout
from pathlib import Path

from lentes.comum.agregacao import Grupos, agregar, ordenar, percentual, quadrante_bcg, totais
from lentes.comum.caminhos import RESULTADOS
from lentes.comum.console import secao, titulo
from lentes.comum.dados import carregar_registros
from lentes.comum.formatacao import br
from lentes.comum.graficos import barras_horizontais, cortar, plt, salvar

PASTA_GRAFICOS = RESULTADOS / "graficos" / "analise_vendas"
RELATORIO = RESULTADOS / "relatorio_vendas.md"

CORES_BCG = {"ESTRELA": "#2ecc71", "VACA_LEITEIRA": "#3498db",
             "OPORTUNIDADE": "#f39c12", "ABACAXI": "#e74c3c"}
NEGRITO = {"fontsize": 12, "fontweight": "bold"}
TITULO = {"fontsize": 14, "fontweight": "bold"}


def classificar_bcg(registros: list[dict]) -> Grupos:
    """Famílias com participação no volume e quadrante BCG (corte: margem não negativa)."""
    familias = agregar(registros, "Familia")
    total_qtd = sum(f["qtd"] for f in familias.values())
    media_qtd = total_qtd / len(familias)
    for familia in familias.values():
        familia["participacao"] = percentual(familia["qtd"], total_qtd)
        familia["quadrante"] = quadrante_bcg(familia["qtd"], familia["margem"], media_qtd, 0)
    return familias


def _imprimir_grupos(grupos: Grupos) -> None:
    """Tabela por tipo ou material, do maior para o menor faturamento."""
    print(f"  {'Grupo':<16}{'Unid.':>7}{'Faturamento':>18}{'Margem':>10}")
    for nome, g in ordenar(grupos):
        print(f"  {nome:<16}{g['qtd']:>7}{'R$ ' + br(g['valor']):>18}"
              f"{br(g['margem_pct'], 1) + '%':>10}")


def _imprimir_tops(familias: Grupos) -> None:
    """Os três rankings de famílias (quantidade, margem e faturamento)."""
    secao("Top 10 famílias por quantidade vendida")
    for i, (nome, g) in enumerate(ordenar(familias, "qtd", 10), 1):
        print(f"  {i:>2}. {nome[:50]:<50}{g['qtd']:>5} un")

    secao("Top 10 famílias por margem total (margem % sobre o faturamento)")
    for i, (nome, g) in enumerate(ordenar(familias, "margem", 10), 1):
        print(f"  {i:>2}. {nome[:48]:<48}{'R$ ' + br(g['margem']):>14}"
              f"{br(g['margem_pct'], 1) + '%':>9}")

    secao("Top 10 famílias por faturamento")
    for i, (nome, g) in enumerate(ordenar(familias, "valor", 10), 1):
        print(f"  {i:>2}. {nome[:50]:<50}{'R$ ' + br(g['valor']):>16}")


def _imprimir_bcg(bcg: Grupos) -> None:
    secao("Matriz BCG (5 primeiras famílias de cada quadrante)")
    for quadrante in CORES_BCG:
        itens = [(nome, g) for nome, g in bcg.items() if g["quadrante"] == quadrante]
        print(f"\n  {quadrante.replace('_', ' ')} ({len(itens)} famílias)")
        for nome, g in itens[:5]:
            print(f"    • {nome[:50]:<50}{g['qtd']:>4} un{br(g['participacao'], 1) + '%':>8}")


def imprimir_relatorio(registros: list[dict]) -> None:
    """Imprime o relatório descritivo completo."""
    geral = totais(registros)
    titulo("RELATÓRIO DE ANÁLISE DE VENDAS — LENTES OFTÁLMICAS")
    secao("Resumo geral")
    print(f"  Unidades vendidas : {br(geral['qtd'], 0)}")
    print(f"  Faturamento       : R$ {br(geral['valor'])}")
    print(f"  Margem            : R$ {br(geral['margem'])} ({br(geral['margem_pct'], 1)}%)")

    _imprimir_tops(agregar(registros, "Familia"))
    secao("Por tipo de lente")
    _imprimir_grupos(agregar(registros, "Tipo"))
    secao("Por material")
    _imprimir_grupos(agregar(registros, "Material"))
    _imprimir_bcg(classificar_bcg(registros))


def _top_vendas(familias: Grupos, pasta: Path) -> None:
    top = ordenar(familias, "qtd", 8)
    valores = [g["qtd"] for _, g in top]
    figura, eixo = plt.subplots(figsize=(12, 6))
    barras_horizontais(eixo, [cortar(nome, 25) for nome, _ in top], valores,
                       color="#3498db", edgecolor="#2c3e50")
    eixo.set_xlabel("Quantidade Vendida", **NEGRITO)
    eixo.set_title("Top 8 Famílias por Quantidade Vendida", **TITULO)
    for i, v in enumerate(valores):
        eixo.text(v + 0.5, i, str(v), va="center", fontweight="bold")
    salvar(figura, pasta, "grafico_top_vendas.png")


def _top_margem(familias: Grupos, pasta: Path) -> None:
    top = ordenar(familias, "margem", 8)
    margens = [g["margem"] for _, g in top]
    figura, eixo = plt.subplots(figsize=(12, 6))
    barras_horizontais(eixo, [cortar(nome, 25) for nome, _ in top], margens,
                       color=["#27ae60" if m >= 0 else "#e74c3c" for m in margens],
                       edgecolor="#2c3e50")
    eixo.set_xlabel("Margem Total (R$)", **NEGRITO)
    eixo.set_title("Top 8 Famílias por Margem Total", **TITULO)
    eixo.axvline(x=0, color="black", linewidth=1)
    for i, v in enumerate(margens):
        eixo.text(v + (5 if v >= 0 else -5), i, f"R$ {v:.0f}", va="center",
                  ha="left" if v >= 0 else "right", fontweight="bold",
                  color="white" if v < 0 else "black")
    salvar(figura, pasta, "grafico_top_margem.png")


def _por_tipo(tipos: Grupos, pasta: Path) -> None:
    nomes = list(tipos)
    posicoes = range(len(nomes))
    largura = 0.35
    figura, eixo = plt.subplots(figsize=(10, 6))
    eixo.bar([x - largura / 2 for x in posicoes], [tipos[t]["valor"] for t in nomes], largura,
             label="Valor Total", color="#3498db", edgecolor="#2c3e50")
    eixo_margem = eixo.twinx()
    eixo_margem.bar([x + largura / 2 for x in posicoes], [tipos[t]["margem"] for t in nomes],
                    largura, label="Margem", color="#27ae60", edgecolor="#2c3e50")
    eixo.set_xlabel("Tipo de Lente", **NEGRITO)
    eixo.set_ylabel("Valor Total (R$)", color="#3498db", **NEGRITO)
    eixo_margem.set_ylabel("Margem (R$)", color="#27ae60", **NEGRITO)
    eixo.set_xticks(posicoes)
    eixo.set_xticklabels(nomes, rotation=15, ha="right")
    eixo.set_title("Análise por Tipo de Lente", **TITULO)
    eixo.legend(loc="upper left")
    eixo_margem.legend(loc="upper right")
    salvar(figura, pasta, "grafico_por_tipo.png")


def _por_material(materiais: Grupos, pasta: Path) -> None:
    cores = ["#e74c3c", "#3498db", "#2ecc71", "#f39c12", "#9b59b6"]
    figura, eixo = plt.subplots(figsize=(10, 6))
    eixo.pie([g["qtd"] for g in materiais.values()], labels=list(materiais), autopct="%1.1f%%",
             colors=cores[:len(materiais)], explode=[0.02] * len(materiais))
    eixo.set_title("Distribuição por Material", **TITULO)
    salvar(figura, pasta, "grafico_por_material.png")


def _bcg_quadrantes(bcg: Grupos, pasta: Path) -> None:
    contagem = Counter(g["quadrante"] for g in bcg.values())
    figura, eixo = plt.subplots(figsize=(8, 8))
    eixo.pie(list(contagem.values()), labels=list(contagem), autopct="%1.1f%%",
             colors=[CORES_BCG[q] for q in contagem], explode=[0.05] * len(contagem),
             textprops={"fontsize": 11})
    eixo.set_title("Distribuição BCG - Quadrantes", **TITULO)
    salvar(figura, pasta, "grafico_bcg.png")


def _bcg_dispersao(bcg: Grupos, pasta: Path) -> None:
    figura, eixo = plt.subplots(figsize=(10, 6))
    for quadrante, cor in CORES_BCG.items():
        itens = [g for g in bcg.values() if g["quadrante"] == quadrante]
        if itens:
            eixo.scatter([g["qtd"] for g in itens], [g["margem"] for g in itens], s=200, c=cor,
                         label=quadrante, alpha=0.7, edgecolors="black")
    eixo.set_xlabel("Quantidade Vendida", **NEGRITO)
    eixo.set_ylabel("Margem Total (R$)", **NEGRITO)
    eixo.set_title("Matriz BCG - Visão Geral", **TITULO)
    eixo.legend()
    eixo.grid(True, alpha=0.3)
    salvar(figura, pasta, "grafico_bcg_dispersao.png")


def gerar_graficos(registros: list[dict], pasta: Path = PASTA_GRAFICOS) -> None:
    """Exporta os seis gráficos descritivos."""
    print("\n[INFO] Gerando gráficos...")
    familias = agregar(registros, "Familia")
    bcg = classificar_bcg(registros)
    with plt.style.context("seaborn-v0_8-whitegrid"):
        _top_vendas(familias, pasta)
        _top_margem(familias, pasta)
        _por_tipo(agregar(registros, "Tipo"), pasta)
        _por_material(agregar(registros, "Material"), pasta)
        _bcg_quadrantes(bcg, pasta)
        _bcg_dispersao(bcg, pasta)


def main() -> None:
    """Imprime o relatório, grava a versão Markdown e exporta os gráficos."""
    registros = carregar_registros()
    buffer = io.StringIO()
    with redirect_stdout(buffer):
        imprimir_relatorio(registros)
    relatorio = buffer.getvalue()
    print(relatorio)

    RELATORIO.parent.mkdir(parents=True, exist_ok=True)
    RELATORIO.write_text(f"# Relatório descritivo de vendas\n\n```text\n{relatorio}```\n",
                         encoding="utf-8")
    gerar_graficos(registros)


if __name__ == "__main__":
    main()
