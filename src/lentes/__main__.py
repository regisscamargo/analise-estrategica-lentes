"""Linha de comando única: ``python -m lentes <comando>`` (ou ``lentes <comando>``)."""
import argparse
from importlib import import_module

# A ordem é a de execução de ``tudo``.
COMANDOS = {
    "descritiva": ("lentes.analises.descritiva", "resumo descritivo, relatório e gráficos"),
    "avancada": ("lentes.analises.avancada", "relatório executivo, sazonalidade e BCG"),
    "atributos": ("lentes.analises.atributos", "cruzamentos de atributos e curva ABC"),
    "regras": ("lentes.analises.regras", "regras de associação (Apriori)"),
    "graficos": ("lentes.analises.graficos", "gráficos executivos"),
    "painel": ("lentes.analises.painel", "painel de decisão por família"),
    "resumo": ("lentes.analises.resumo", "inspeção da base tabular"),
    "framework": ("lentes.framework.entrega", "AHP + DEMATEL + WSM: cenários e figuras"),
    "planilhas": ("lentes.framework.planilhas", "planilhas XLSX (após framework)"),
    "relatorios": ("lentes.framework.relatorios", "relatórios Markdown (após framework)"),
}


def main(argumentos: list[str] | None = None) -> None:
    ajuda = "\n".join(f"  {nome:<12}{descricao}" for nome, (_, descricao) in COMANDOS.items())
    parser = argparse.ArgumentParser(
        prog="lentes", description="Análise estratégica de portfólio de lentes oftálmicas.",
        epilog=f"comandos:\n{ajuda}\n  {'tudo':<12}executa todos, nesta ordem",
        formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("comando", choices=[*COMANDOS, "tudo"], metavar="comando")
    comando = parser.parse_args(argumentos).comando
    for nome in (COMANDOS if comando == "tudo" else [comando]):
        import_module(COMANDOS[nome][0]).main()


if __name__ == "__main__":
    main()
