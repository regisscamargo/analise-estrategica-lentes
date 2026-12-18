"""Agregações de vendas compartilhadas pelas análises."""
from collections.abc import Hashable, Iterable

Grupo = dict[str, float]
Grupos = dict[Hashable, Grupo]


def percentual(parte: float, todo: float) -> float:
    """Participação percentual; zero quando o todo não é positivo."""
    return parte / todo * 100 if todo > 0 else 0


def totais(registros: Iterable[dict]) -> Grupo:
    """Soma unidades, faturamento e margem; deriva margem % e ticket médio por venda."""
    grupo = {"qtd": 0, "valor": 0, "margem": 0, "vendas": 0}
    for registro in registros:
        grupo["qtd"] += registro["Quantidade"]
        grupo["valor"] += registro["Valor_Total"]
        grupo["margem"] += registro["Margem"]
        grupo["vendas"] += 1
    grupo["margem_pct"] = percentual(grupo["margem"], grupo["valor"])
    grupo["ticket_medio"] = grupo["valor"] / grupo["vendas"] if grupo["vendas"] else 0
    return grupo


def agregar(registros: Iterable[dict], *campos: str) -> Grupos:
    """Totais por valor de um campo (chave simples) ou de vários (chave em tupla).

    A ordem das chaves é a da primeira ocorrência na base.
    """
    separados: dict[Hashable, list[dict]] = {}
    for registro in registros:
        chave = tuple(registro[c] for c in campos) if len(campos) > 1 else registro[campos[0]]
        separados.setdefault(chave, []).append(registro)
    return {chave: totais(itens) for chave, itens in separados.items()}


def ordenar(grupos: Grupos, campo: str = "valor", limite: int | None = None,
            decrescente: bool = True) -> list[tuple[Hashable, Grupo]]:
    """Pares (chave, grupo) ordenados por um indicador."""
    return sorted(grupos.items(), key=lambda par: par[1][campo], reverse=decrescente)[:limite]


def quadrante_bcg(qtd: float, margem: float, media_qtd: float, corte_margem: float) -> str:
    """Quadrante BCG por volume (eixo x) e margem (eixo y, em R$ ou %)."""
    if qtd >= media_qtd:
        return "ESTRELA" if margem >= corte_margem else "VACA_LEITEIRA"
    return "OPORTUNIDADE" if margem >= corte_margem else "ABACAXI"
