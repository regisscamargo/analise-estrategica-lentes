"""WSM adaptado: notas 1..9 por critério e nota final F = soma de peso × nota."""
from collections.abc import Sequence
from dataclasses import dataclass

import numpy as np

from lentes.framework.ahp import media_geometrica
from lentes.framework.parametros import CRITERIOS
from lentes.framework.produtos import Produto

# Critério avaliado pelo painel -> (seção das notas, atributo do produto que o carrega).
NOTAS_PAINEL = {
    "fornecedor": ("fornecedor_material", "materiais"),
    "personalizacao": ("personalizacao_tipo", "tipos"),
    "exigencia": ("exigencia_tipo", "tipos"),
    "disponibilidade": ("disponibilidade_tipo", "tipos"),
}
CUSTOS = ("interdep_neg", "fornecedor")


@dataclass(frozen=True)
class Avaliacao:
    """Matriz de notas E (produtos × critérios), pesos normalizados e nota final F."""

    notas: np.ndarray
    pesos: np.ndarray
    final: np.ndarray


def escala_1_9(valores: np.ndarray) -> np.ndarray:
    """Normalização min-max para 1..9; vetor constante vira 1."""
    minimo, maximo = valores.min(), valores.max()
    if maximo == minimo:
        return np.ones_like(valores)
    return 1 + 8 * (valores - minimo) / (maximo - minimo)


def notas_do_painel(produtos: Sequence[Produto], notas: dict) -> dict[str, np.ndarray]:
    """Propaga a nota da categoria ao produto; com várias categorias, usa a média."""
    faltantes = {}
    for secao, campo in NOTAS_PAINEL.values():
        usadas = set().union(*(getattr(p, campo) for p in produtos))
        if ausentes := sorted(usadas - set(notas[secao].keys())):
            faltantes[secao] = ausentes
    if faltantes:
        raise ValueError(
            f"Notas de painel ausentes; produtos não serão descartados: {faltantes}. "
            "Preencha data/entradas/entradas_notas_painel.json antes de executar."
        )
    return {
        criterio: np.array([
            np.mean([media_geometrica(notas[secao][c]) for c in sorted(getattr(p, campo))])
            for p in produtos
        ])
        for criterio, (secao, campo) in NOTAS_PAINEL.items()
    }


def nota_final(notas: np.ndarray, pesos: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
    """Renormaliza os pesos e devolve (pesos, F)."""
    normalizados = pesos / pesos.sum()
    return normalizados, notas @ normalizados


def avaliar(
    produtos: Sequence[Produto],
    pesos_globais: dict[str, float],
    rc_positivo: np.ndarray,
    rc_negativo: np.ndarray,
    notas: dict,
    *,
    exigencia_como_custo: bool = False,
) -> Avaliacao:
    """Monta a matriz de notas, inverte os critérios de custo e soma ponderadamente."""
    colunas = {
        "faturamento": escala_1_9(np.array([p.faturamento for p in produtos])),
        "margem": escala_1_9(np.array([p.margem for p in produtos])),
        "volume": escala_1_9(np.array([p.quantidade for p in produtos])),
        "interdep_pos": escala_1_9(rc_positivo),
        "interdep_neg": escala_1_9(rc_negativo),
        **notas_do_painel(produtos, notas),
    }
    custos = (*CUSTOS, "exigencia") if exigencia_como_custo else CUSTOS
    for criterio in custos:
        colunas[criterio] = 10 - colunas[criterio]
    e = np.column_stack([colunas[c] for c in CRITERIOS])
    pesos, final = nota_final(e, np.array([pesos_globais[c] for c in CRITERIOS]))
    return Avaliacao(e, pesos, final)
