"""Cabeçalhos dos relatórios no terminal."""

LARGURA = 80


def titulo(texto: str) -> None:
    print(f"\n{'═' * LARGURA}\n  {texto}\n{'═' * LARGURA}")


def secao(texto: str) -> None:
    print(f"\n▸ {texto}\n{'─' * LARGURA}")
