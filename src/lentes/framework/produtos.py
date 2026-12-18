"""Agregação dos registros de venda por família (a unidade "produto" do estudo)."""
from collections import defaultdict
from dataclasses import dataclass, field

import numpy as np


@dataclass
class Produto:
    familia: str
    registros: int = 0
    quantidade: int = 0
    faturamento: float = 0.0
    margem: float = 0.0
    precos: list[float] = field(default_factory=list)
    tipos: set[str] = field(default_factory=set)
    materiais: set[str] = field(default_factory=set)
    revestimentos: set[str] = field(default_factory=set)
    indices: set[str] = field(default_factory=set)

    @property
    def preco_medio(self) -> float:
        return float(np.mean(self.precos)) if self.precos else 0.0

    @property
    def margem_pct(self) -> float | None:
        return 100 * self.margem / self.faturamento if self.faturamento else None

    @property
    def atributos(self) -> set[str]:
        """Itens no mesmo formato das transações do Apriori."""
        grupos = (("Tipo", self.tipos), ("Material", self.materiais),
                  ("Revestimento", self.revestimentos), ("Indice", self.indices))
        return {f"{nome}={valor}" for nome, valores in grupos for valor in valores}


@dataclass
class Agregado:
    """Totais de um recorte (tipo × material, por exemplo)."""

    n: int = 0
    revenue: float = 0.0
    margin: float = 0.0

    @property
    def margin_pct(self) -> float | None:
        return 100 * self.margin / self.revenue if self.revenue else None


def agregar_produtos(registros: list[dict]) -> dict[str, Produto]:
    """Um ``Produto`` por família, na ordem da primeira aparição na base."""
    produtos: dict[str, Produto] = {}
    for r in registros:
        p = produtos.setdefault(r["Familia"], Produto(r["Familia"]))
        p.registros += 1
        p.quantidade += r["Quantidade"]
        p.faturamento += r["Valor_Total"]
        p.margem += r["Margem"]
        p.precos.append(r["Preco_Unitario"])
        p.tipos.add(r["Tipo"])
        p.materiais.add(r["Material"])
        p.revestimentos.add(r["Revestimento"])
        p.indices.add(r["Indice"])
    return produtos


def agregar_por(registros: list[dict], campos: tuple[str, ...]) -> dict[tuple, Agregado]:
    grupos: defaultdict[tuple, Agregado] = defaultdict(Agregado)
    for r in registros:
        grupo = grupos[tuple(r[c] for c in campos)]
        grupo.n += 1
        grupo.revenue += r["Valor_Total"]
        grupo.margin += r["Margem"]
    return dict(grupos)


def ordenar_por_faturamento(produtos: dict[str, Produto]) -> list[tuple[str, float]]:
    """Pares (família, faturamento) em ordem decrescente."""
    pares = [(p.familia, p.faturamento) for p in produtos.values()]
    return sorted(pares, key=lambda par: par[1], reverse=True)


def classificar_abc(
    ranking: list[tuple[str, float]], total: float
) -> tuple[dict[str, str], dict[str, float]]:
    """Classe (A até 80%, B até 95%, C) e percentual acumulado de cada família."""
    classes, acumulados = {}, {}
    soma = 0.0
    for familia, faturamento in ranking:
        soma += faturamento
        parcela = soma / total
        classes[familia] = ("A" if parcela <= .80 + 1e-12
                            else "B" if parcela <= .95 + 1e-12 else "C")
        acumulados[familia] = 100 * parcela
    return classes, acumulados
