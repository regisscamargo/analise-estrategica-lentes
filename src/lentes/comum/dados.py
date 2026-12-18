"""Leitura e validação das entradas."""
import json
from pathlib import Path

from lentes.comum.caminhos import CAMINHO_VENDAS

CAMPOS = ("Familia", "Tipo", "Indice", "Material", "Revestimento", "Quantidade",
          "Preco_Unitario", "Custo_Unitario", "Valor_Total", "Margem", "Margem_Pct", "Data_Venda")


def ler_json(caminho: Path):
    return json.loads(Path(caminho).read_text(encoding="utf-8"))


def carregar_registros(caminho: Path = CAMINHO_VENDAS) -> list[dict]:
    """Registros de venda; falha cedo se a base estiver vazia ou sem algum campo."""
    registros = ler_json(caminho)
    if not registros:
        raise ValueError(f"Base de vendas vazia: {caminho}")
    for numero, registro in enumerate(registros, 1):
        if ausentes := [campo for campo in CAMPOS if campo not in registro]:
            raise ValueError(f"Registro {numero} de {caminho} sem os campos: {ausentes}")
    return registros
