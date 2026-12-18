"""Localização das entradas e saídas do projeto.

Variáveis de ambiente:
    DADOS_VENDAS  base de vendas alternativa (JSON).
    LENTES_SAIDA  pasta que recebe ``resultados/`` e ``docs/`` (padrão: o repositório).
"""
import os
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[3]
DADOS = RAIZ / "data"
ENTRADAS = DADOS / "entradas"
CAMINHO_VENDAS = Path(os.environ.get("DADOS_VENDAS") or DADOS / "dados_vendas.json")

SAIDA = Path(os.environ.get("LENTES_SAIDA") or RAIZ)
RESULTADOS = SAIDA / "resultados"
DOCS = SAIDA / "docs"
