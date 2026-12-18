"""Decisões metodológicas registradas na pesquisa (rodada principal S0)."""
from lentes.comum.caminhos import RESULTADOS

PASTA_SAIDA = RESULTADOS / "framework"

CRITERIOS = ("faturamento", "margem", "volume", "interdep_pos", "interdep_neg",
             "fornecedor", "personalizacao", "exigencia", "disponibilidade")
ROTULOS = ("Faturamento", "Margem", "Volume", "Interdependência positiva",
           "Interdependência negativa", "Fornecedor", "Personalização",
           "Exigência técnica", "Disponibilidade")

SUPORTE_MINIMO = 0.05
CONFIANCA_MINIMA = 0.30
CORTES_LIFT = (1.0, 1.2, 1.5, 2.0)
QUANTIS_NEGATIVA = (0.25, 0.50, 0.75)
LIMITE_CR = 0.10

TOTAL_REGISTROS = 200
TOTAL_CLASSE_A = 83
