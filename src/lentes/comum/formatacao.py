"""Formatação numérica no padrão brasileiro."""


def br(valor: float, casas: int = 2) -> str:
    """Formata com "." de milhar e "," decimal: 270088.32 -> '270.088,32'."""
    return f"{float(valor):,.{casas}f}".translate(str.maketrans(",.", ".,"))
