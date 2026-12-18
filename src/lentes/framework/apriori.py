"""Regras de associação (Apriori) sobre os atributos das lentes."""
from itertools import combinations
from typing import TypedDict

ATRIBUTOS = ("Tipo", "Material", "Revestimento", "Indice")

Transacao = set[str]
Frequentes = dict[frozenset[str], float]


class Regra(TypedDict):
    """Regra ``antecedente -> consequente`` e suas métricas (frações, não percentuais)."""

    antecedente: list[str]
    consequente: list[str]
    suporte: float
    confianca: float
    lift: float


def converter_para_transacoes(registros: list[dict]) -> list[Transacao]:
    """Cada registro vira o conjunto de itens ``Atributo=valor``."""
    return [{f"{atributo}={r[atributo]}" for atributo in ATRIBUTOS} for r in registros]


def _suporte(transacoes: list[Transacao], itens: frozenset[str]) -> float:
    return sum(itens <= t for t in transacoes) / len(transacoes)


def encontrar_frequentes(
    transacoes: list[Transacao], suporte_minimo: float, tamanho_maximo: int = 2
) -> Frequentes:
    """Itemsets frequentes até ``tamanho_maximo``, por tamanho e depois em ordem alfabética."""
    itens = sorted(set().union(*transacoes))
    frequentes: Frequentes = {}
    for tamanho in range(1, tamanho_maximo + 1):
        for combinacao in combinations(itens, tamanho):
            conjunto = frozenset(combinacao)
            suporte = _suporte(transacoes, conjunto)
            if suporte >= suporte_minimo:
                frequentes[conjunto] = suporte
    return frequentes


def gerar_regras(
    transacoes: list[Transacao], frequentes: Frequentes, confianca_minima: float
) -> list[Regra]:
    """Regras com confiança mínima, ordenadas por lift decrescente (empates na ordem de entrada)."""
    regras: list[Regra] = []
    for conjunto, suporte in frequentes.items():
        for tamanho in range(1, len(conjunto)):
            for combinacao in combinations(sorted(conjunto), tamanho):
                antecedente = frozenset(combinacao)
                consequente = conjunto - antecedente
                confianca = suporte / _suporte(transacoes, antecedente)
                if confianca >= confianca_minima:
                    regras.append({
                        "antecedente": sorted(antecedente),
                        "consequente": sorted(consequente),
                        "suporte": suporte,
                        "confianca": confianca,
                        "lift": confianca / _suporte(transacoes, consequente),
                    })
    return sorted(regras, key=lambda r: r["lift"], reverse=True)
