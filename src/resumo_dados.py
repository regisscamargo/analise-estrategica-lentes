import pandas as pd
import os

CAMINHO_ARQUIVO = os.environ.get("DADOS_XLSX", os.path.join(os.path.dirname(__file__), "..", "data", "dados_vendas.csv"))
COLUNAS_NUMERICAS = ["Quantidade", "Preco_Unitario", "Valor_Total"]
COLUNAS = ["Familia"] + COLUNAS_NUMERICAS


def carregar_dados(caminho: str) -> pd.DataFrame:
    if not os.path.exists(caminho):
        raise FileNotFoundError(f"Arquivo não encontrado: {caminho}")

    if caminho.lower().endswith(".csv"):
        df = pd.read_csv(caminho)
    else:
        df = pd.read_excel(caminho)

    colunas_faltando = [c for c in COLUNAS if c not in df.columns]
    if colunas_faltando:
        raise ValueError(f"Colunas ausentes no arquivo: {colunas_faltando}")

    for col in COLUNAS_NUMERICAS:
        df[col] = pd.to_numeric(df[col], errors="coerce")

    return df


def exibir_info(df: pd.DataFrame) -> None:
    print("=== INFORMAÇÕES DOS DADOS ===")
    print(f"\nForma do dataframe: {df.shape[0]} linhas x {df.shape[1]} colunas")
    print(f"\nColunas: {list(df.columns)}")
    print(f"\nTipos de dados:\n{df.dtypes}")
    print(f"\nPrimeiras 5 linhas:\n{df.head()}")
    print(f"\nResumo estatístico:\n{df.describe()}")
    print(f"\nValores ausentes:\n{df.isnull().sum()}")


def exibir_dados_estruturados(df: pd.DataFrame) -> None:
    print("\n=== DADOS ESTRUTURADOS ===")
    print(f"\nDados por Família:")
    print(df[COLUNAS].to_string())


def exibir_resumo_por_familia(df: pd.DataFrame) -> None:
    print("\n=== RESUMO POR FAMÍLIA ===")
    resumo = (
        df.groupby("Familia")
        .agg({"Quantidade": "sum", "Preco_Unitario": "mean", "Valor_Total": "sum"})
        .round(2)
    )
    print(resumo)


def exibir_totais(df: pd.DataFrame) -> None:
    print("\n=== TOTAIS GERAIS ===")
    print(f"Quantidade Total: {int(df['Quantidade'].sum())}")
    print(f"Preco unitario medio: {df['Preco_Unitario'].mean():.2f}")
    print(f"Valor total: {df['Valor_Total'].sum():.2f}")


def main() -> None:
    df = carregar_dados(CAMINHO_ARQUIVO)
    exibir_info(df)
    exibir_dados_estruturados(df)
    exibir_resumo_por_familia(df)
    exibir_totais(df)


if __name__ == "__main__":
    main()
