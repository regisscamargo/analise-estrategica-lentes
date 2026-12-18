"""Inspeção da base tabular (CSV ou XLSX; caminho alternativo em ``DADOS_XLSX``)."""
import os
from pathlib import Path

import pandas as pd

from lentes.comum.caminhos import DADOS
from lentes.comum.console import secao, titulo
from lentes.comum.formatacao import br

COLUNAS_NUMERICAS = ["Quantidade", "Preco_Unitario", "Valor_Total"]
COLUNAS = ["Familia", *COLUNAS_NUMERICAS]


def carregar_tabela(caminho: Path) -> pd.DataFrame:
    """Lê a base e exige as colunas usadas no resumo."""
    if not caminho.exists():
        raise FileNotFoundError(f"Arquivo não encontrado: {caminho}")
    ler = pd.read_csv if caminho.suffix.lower() == ".csv" else pd.read_excel
    tabela = ler(caminho)

    if faltando := [c for c in COLUNAS if c not in tabela.columns]:
        raise ValueError(f"Colunas ausentes no arquivo: {faltando}")
    for coluna in COLUNAS_NUMERICAS:
        tabela[coluna] = pd.to_numeric(tabela[coluna], errors="coerce")
    return tabela


def _mostrar(tabela: pd.DataFrame | pd.Series) -> None:
    print(tabela.to_string(float_format=br))


def exibir_resumo(tabela: pd.DataFrame) -> None:
    """Imprime estrutura, estatísticas, dados por família e totais."""
    titulo("INSPEÇÃO DA BASE TABULAR")
    secao("Estrutura")
    print(f"{tabela.shape[0]} linhas x {tabela.shape[1]} colunas")
    _mostrar(pd.DataFrame({"Tipo": tabela.dtypes, "Ausentes": tabela.isnull().sum()}))
    secao("Primeiras 5 linhas")
    _mostrar(tabela.head())
    secao("Resumo estatístico")
    _mostrar(tabela.describe())
    secao("Dados por família")
    _mostrar(tabela[COLUNAS])
    secao("Resumo por família")
    _mostrar(tabela.groupby("Familia").agg(
        {"Quantidade": "sum", "Preco_Unitario": "mean", "Valor_Total": "sum"}))
    secao("Totais gerais")
    print(f"  Quantidade total     : {br(tabela['Quantidade'].sum(), 0)}")
    print(f"  Preço unitário médio : R$ {br(tabela['Preco_Unitario'].mean())}")
    print(f"  Valor total          : R$ {br(tabela['Valor_Total'].sum())}")


def main() -> None:
    """Carrega a base tabular e imprime o resumo."""
    exibir_resumo(carregar_tabela(
        Path(os.environ.get("DADOS_XLSX") or DADOS / "dados_vendas.csv")))


if __name__ == "__main__":
    main()
