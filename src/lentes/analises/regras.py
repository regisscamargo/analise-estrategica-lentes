"""Regras de associação (Apriori) entre os atributos das lentes."""
from lentes.comum.console import secao, titulo
from lentes.comum.dados import carregar_registros
from lentes.comum.formatacao import br
from lentes.framework.apriori import converter_para_transacoes, encontrar_frequentes, gerar_regras

SUPORTE_MINIMO = 0.05
CONFIANCA_MINIMA = 0.3
TAMANHO_MAXIMO = 3


def _formatar_itens(itens) -> str:
    return " + ".join(sorted(itens))


def _pct(fracao: float) -> str:
    return f"{br(fracao * 100, 1)}%"


def _imprimir_frequentes(frequentes: dict, total: int) -> None:
    secao("Top 15 itemsets por suporte")
    top = sorted(frequentes.items(), key=lambda par: par[1], reverse=True)[:15]
    for i, (itens, suporte) in enumerate(top, 1):
        print(f"{i:2}. {_formatar_itens(itens):<45} | Suporte: {_pct(suporte)} "
              f"({round(suporte * total)} ocorrências)")


def _imprimir_regras(regras: list[dict]) -> None:
    secao("Top 20 regras por lift")
    print(f"{'#':<3} {'SE':<35} {'ENTÃO':<25} {'Suporte':<10} {'Confiança':<10} {'Lift':<8}")
    for i, regra in enumerate(regras[:20], 1):
        print(f"{i:<3} {_formatar_itens(regra['antecedente']):<35} "
              f"{_formatar_itens(regra['consequente']):<25} {_pct(regra['suporte']):<10} "
              f"{_pct(regra['confianca']):<10} {br(regra['lift']):<8}")

    for atributo in ("Tipo", "Material"):
        secao(f"Regras com {atributo.upper()} no antecedente")
        com_atributo = [r for r in regras
                        if any(item.startswith(f"{atributo}=") for item in r["antecedente"])]
        for r in com_atributo[:5]:
            print(f"  {_formatar_itens(r['antecedente'])} → "
                  f"{_formatar_itens(r['consequente'])} (lift {br(r['lift'])})")


def _imprimir_legenda() -> None:
    secao("Interpretação das métricas")
    print("• Suporte: frequência com que os itens aparecem juntos nas transações")
    print("• Confiança: probabilidade de o consequente ocorrer dado o antecedente")
    print("• Lift: quanto o antecedente aumenta a probabilidade do consequente")
    print("  - Lift = 1: independência")
    print("  - Lift > 1: correlação positiva")
    print("  - Lift < 1: correlação negativa")


def minerar(registros: list[dict]) -> None:
    """Minera e imprime os itemsets frequentes e as regras de associação."""
    transacoes = converter_para_transacoes(registros)
    datas = [r["Data_Venda"] for r in registros]

    titulo("MINERAÇÃO DE REGRAS DE ASSOCIAÇÃO — ATRIBUTOS DE LENTES")
    secao("Resumo da base")
    print(f"Total de transações: {br(len(transacoes), 0)}")
    print(f"Período: {min(datas)} a {max(datas)}")
    print(f"Parâmetros: suporte mínimo = {SUPORTE_MINIMO:.0%}, "
          f"confiança mínima = {CONFIANCA_MINIMA:.0%}")

    frequentes = encontrar_frequentes(transacoes, SUPORTE_MINIMO, tamanho_maximo=TAMANHO_MAXIMO)
    print(f"Itemsets frequentes encontrados: {len(frequentes)}")
    _imprimir_frequentes(frequentes, len(transacoes))

    regras = gerar_regras(transacoes, frequentes, CONFIANCA_MINIMA)
    print(f"\nRegras encontradas (confiança ≥ {CONFIANCA_MINIMA:.0%}): {len(regras)}")
    _imprimir_regras(regras)
    _imprimir_legenda()


def main() -> None:
    """Carrega a base e executa a mineração."""
    minerar(carregar_registros())


if __name__ == "__main__":
    main()
