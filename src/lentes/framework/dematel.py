"""DEMATEL: matrizes de influência positiva (lift) e negativa (canibalização)."""
from collections.abc import Sequence
from dataclasses import dataclass
from itertools import combinations

import numpy as np

from lentes.framework.apriori import Regra
from lentes.framework.parametros import CORTES_LIFT, QUANTIS_NEGATIVA
from lentes.framework.produtos import Produto


@dataclass(frozen=True)
class Rede:
    """Matriz direta ``d``, matriz total ``t``, influência exercida ``r`` e recebida ``c``."""

    d: np.ndarray
    t: np.ndarray
    r: np.ndarray
    c: np.ndarray

    @property
    def rc(self) -> np.ndarray:
        """Proeminência R + C."""
        return self.r + self.c

    @property
    def pares(self) -> int:
        """Pares de famílias com alguma relação."""
        return int(np.triu(self.d > 0, 1).sum())


def mapear_lift(lift: float, cortes: Sequence[float] = CORTES_LIFT) -> int:
    """Discretiza o lift em 0..4; cada corte marca o início do nível seguinte."""
    return sum(float(lift) >= corte for corte in cortes)


def matriz_positiva(
    produtos: Sequence[Produto], regras: list[Regra], cortes: Sequence[float] = CORTES_LIFT
) -> np.ndarray:
    """Média do nível de lift, ponderada pela confiança, das regras que ligam i a j.

    A regra se aplica quando o antecedente está só em i e o consequente só em j.
    A matriz é espelhada (limitação declarada no relatório).
    """
    itens = [p.atributos for p in produtos]
    niveis = [(set(r["antecedente"]), set(r["consequente"]),
               mapear_lift(r["lift"], cortes), r["confianca"]) for r in regras]
    d = np.zeros((len(itens), len(itens)))
    for i, j in combinations(range(len(itens)), 2):
        so_i, so_j = itens[i] - itens[j], itens[j] - itens[i]
        soma, pesos = 0.0, 0.0
        for antecedente, consequente, nivel, confianca in niveis:
            if antecedente <= so_i and consequente <= so_j:
                soma += nivel * confianca
                pesos += confianca
        if pesos:
            d[i, j] = d[j, i] = soma / pesos
    return d


def _canibalizacao(produtos: Sequence[Produto], proximidade_preco: bool) -> np.ndarray:
    """Jaccard dos atributos vezes a diferença (ou proximidade) relativa de preço."""
    itens = [p.atributos for p in produtos]
    precos = [p.preco_medio for p in produtos]
    canib = np.zeros((len(itens), len(itens)))
    for i, j in combinations(range(len(itens)), 2):
        uniao = len(itens[i] | itens[j])
        similaridade = len(itens[i] & itens[j]) / uniao if uniao else 0.0
        maior = max(precos[i], precos[j])
        fator = 0.0
        if maior > 0:
            distancia = abs(precos[i] - precos[j]) / maior
            fator = 1.0 - distancia if proximidade_preco else distancia
        canib[i, j] = canib[j, i] = similaridade * fator
    return canib


def matriz_negativa(
    produtos: Sequence[Produto],
    quantis: Sequence[float] = QUANTIS_NEGATIVA,
    *,
    proximidade_preco: bool = False,
    ponderar_volume: bool = False,
) -> np.ndarray:
    """Canibalização discretizada em 0..4 pelos quantis dos valores positivos.

    ``ponderar_volume`` divide cada célula conforme o giro, pesando mais a direção
    do produto que vende mais.
    """
    canib = _canibalizacao(produtos, proximidade_preco)
    d = np.zeros_like(canib)
    positivos = canib > 0
    if positivos.any():
        cortes = np.quantile(canib[positivos], quantis)
        d[positivos] = 1 + np.searchsorted(cortes, canib[positivos], side="right")
    if ponderar_volume:
        for i, j in combinations(range(len(produtos)), 2):
            vi, vj = produtos[i].quantidade, produtos[j].quantidade
            base = d[i, j]
            if vi + vj > 0 and base > 0:
                d[i, j] = base * (vi / (vi + vj))
                d[j, i] = base * (vj / (vi + vj))
    return d


def dematel(d: np.ndarray) -> Rede:
    """T = X (I - X)^-1, com X = D normalizada pela maior soma de linha ou coluna."""
    n = d.shape[0]
    if d.sum() == 0:
        return Rede(d, np.zeros_like(d), np.zeros(n), np.zeros(n))
    x = d / max(d.sum(axis=1).max(), d.sum(axis=0).max())
    t = x @ np.linalg.inv(np.eye(n) - x)
    return Rede(d, t, t.sum(axis=1), t.sum(axis=0))
