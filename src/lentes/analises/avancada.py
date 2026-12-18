"""Relatório executivo: evolução mensal, sazonalidade, BCG e ranking estratégico.

Implementação: Regis Camargo (colaboração técnica).
"""
from datetime import date

from lentes.comum.agregacao import Grupos, agregar, ordenar, percentual, quadrante_bcg, totais
from lentes.comum.console import secao, titulo
from lentes.comum.dados import carregar_registros
from lentes.comum.formatacao import br

DIAS_SEMANA = ("Segunda", "Terça", "Quarta", "Quinta", "Sexta", "Sábado", "Domingo")
QUADRANTES = ("ESTRELA", "VACA_LEITEIRA", "OPORTUNIDADE", "ABACAXI")


def faturamento_mensal(registros: list[dict]) -> Grupos:
    """Totais por mês (AAAA-MM), em ordem cronológica."""
    meses = agregar(({**r, "Mes": r["Data_Venda"][:7]} for r in registros), "Mes")
    return dict(sorted(meses.items()))


def sazonalidade_semanal(registros: list[dict]) -> Grupos:
    """Totais por dia da semana, de segunda a domingo (só os dias com venda)."""
    dias = agregar(
        ({**r, "Dia": date.fromisoformat(r["Data_Venda"]).weekday()} for r in registros), "Dia")
    return {DIAS_SEMANA[numero]: dias[numero] for numero in sorted(dias)}


def matriz_bcg(registros: list[dict]) -> Grupos:
    """Famílias com participação no volume e quadrante (corte: margem % geral)."""
    familias = agregar(registros, "Familia")
    geral = totais(registros)
    media_qtd = geral["qtd"] / len(familias)
    for familia in familias.values():
        familia["participacao"] = percentual(familia["qtd"], geral["qtd"])
        familia["quadrante"] = quadrante_bcg(
            familia["qtd"], familia["margem_pct"], media_qtd, geral["margem_pct"])
    return familias


def ranking_estrategico(registros: list[dict]) -> list[tuple[str, dict]]:
    """Pontuação composta: 40% faturamento, 30% volume e 30% margem % positiva."""
    familias = agregar(registros, "Familia")
    geral = totais(registros)
    for familia in familias.values():
        vendas = (percentual(familia["valor"], geral["valor"]) * 0.4
                  + percentual(familia["qtd"], geral["qtd"]) * 0.3)
        familia["score"] = vendas + max(0, familia["margem_pct"]) * 0.3
    return ordenar(familias, "score")


def _imprimir_periodos(rotulo: str, periodos: Grupos) -> None:
    print(f"  {rotulo:<10}{'Unid.':>6}{'Faturamento':>18}{'Margem':>9}")
    for nome, g in periodos.items():
        print(f"  {nome:<10}{g['qtd']:>6}{'R$ ' + br(g['valor']):>18}"
              f"{br(g['margem_pct'], 1) + '%':>9}")


def _imprimir_grupos(grupos: Grupos) -> None:
    """Tabela por tipo ou material, do maior para o menor faturamento."""
    print(f"  {'Grupo':<14}{'Unid.':>6}{'Faturamento':>18}{'Margem':>9}{'Ticket médio':>18}")
    for nome, g in ordenar(grupos):
        print(f"  {nome:<14}{g['qtd']:>6}{'R$ ' + br(g['valor']):>18}"
              f"{br(g['margem_pct'], 1) + '%':>9}{'R$ ' + br(g['ticket_medio']):>18}")


def _imprimir_bcg(familias: Grupos) -> None:
    secao("Matriz BCG (3 primeiras famílias de cada quadrante)")
    for quadrante in QUADRANTES:
        itens = [(nome, g) for nome, g in familias.items() if g["quadrante"] == quadrante]
        print(f"\n  {quadrante.replace('_', ' ')} ({len(itens)} famílias)")
        for nome, g in itens[:3]:
            print(f"    • {nome[:48]:<48}{g['qtd']:>4} un{br(g['participacao'], 1) + '%':>8}"
                  f"{br(g['margem_pct'], 1) + '%':>9}")


def gerar_relatorio(registros: list[dict]) -> None:
    """Imprime o relatório executivo com todas as análises."""
    geral = totais(registros)
    titulo("RELATÓRIO EXECUTIVO — ANÁLISE DE VENDAS DE LENTES")
    secao("Resumo executivo")
    print(f"  Unidades vendidas : {br(geral['qtd'], 0)}")
    print(f"  Faturamento       : R$ {br(geral['valor'])}")
    print(f"  Margem            : R$ {br(geral['margem'])} ({br(geral['margem_pct'], 1)}%)")
    print(f"  Ticket médio      : R$ {br(geral['ticket_medio'])}")

    secao("Faturamento mensal")
    _imprimir_periodos("Mês", faturamento_mensal(registros))
    secao("Sazonalidade por dia da semana")
    _imprimir_periodos("Dia", sazonalidade_semanal(registros))
    secao("Por tipo de lente")
    _imprimir_grupos(agregar(registros, "Tipo"))
    secao("Por material")
    _imprimir_grupos(agregar(registros, "Material"))
    _imprimir_bcg(matriz_bcg(registros))

    secao("Top 10 — ranking estratégico")
    for i, (nome, g) in enumerate(ranking_estrategico(registros)[:10], 1):
        print(f"  {i:>2}. {nome[:48]:<48}score {br(g['score'], 1):>5}"
              f"{br(g['margem_pct'], 1) + '%':>9}")


def main() -> None:
    """Carrega a base e imprime o relatório executivo."""
    gerar_relatorio(carregar_registros())


if __name__ == "__main__":
    main()
