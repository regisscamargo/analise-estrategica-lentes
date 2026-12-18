"""Paleta, elementos repetidos e salvamento das figuras (backend sem janela)."""
from collections.abc import Sequence
from pathlib import Path

import matplotlib

matplotlib.use("Agg")

import matplotlib.pyplot as plt  # noqa: E402
from matplotlib.axes import Axes  # noqa: E402
from matplotlib.figure import Figure  # noqa: E402

VERDE = "#28A745"
VERDE_CLARO = "#90EE90"
VERMELHO = "#DC3545"
VERMELHO_CLARO = "#FFB6C1"
AMARELO = "#FFC107"
AMARELO_CLARO = "#FFF3CD"
AZUL = "#2E86AB"
AZUL_CLARO = "#ADD8E6"
LARANJA = "#FD7E14"
ROXO = "#6F42C1"
CINZA = "#6C757D"
CINZA_CLARO = "#E9ECEF"
PRETO = "#212529"


def abreviar(nome: str, maximo: int) -> str:
    """Limita o nome a ``maximo`` caracteres, já contando as reticências."""
    return nome if len(nome) <= maximo else nome[:maximo - 3] + "..."


def cortar(nome: str, corte: int) -> str:
    """Mantém os ``corte`` primeiros caracteres e acrescenta reticências."""
    return nome if len(nome) <= corte else nome[:corte] + "..."


def cor_por_sinal(valores: Sequence[float]) -> list[str]:
    """Verde para valores não negativos, vermelho para negativos."""
    return [VERDE if v >= 0 else VERMELHO for v in valores]


def sem_moldura(*eixos: Axes) -> None:
    """Remove as bordas superior e direita."""
    for eixo in eixos:
        eixo.spines["top"].set_visible(False)
        eixo.spines["right"].set_visible(False)


def barras_horizontais(eixo: Axes, nomes: Sequence[str], valores: Sequence[float],
                       tamanho_fonte: float | None = None, **estilo):
    """Barras horizontais com o primeiro item no topo."""
    posicoes = range(len(nomes))
    barras = eixo.barh(posicoes, valores, **estilo)
    eixo.set_yticks(posicoes)
    eixo.set_yticklabels(nomes, **({"fontsize": tamanho_fonte} if tamanho_fonte else {}))
    eixo.invert_yaxis()
    return barras


def rotular_barras(eixo: Axes, barras, textos: Sequence[str], folgas: float | Sequence[float],
                   **estilo) -> None:
    """Escreve um texto centrado acima (ou abaixo) de cada barra vertical."""
    if isinstance(folgas, int | float):
        folgas = [folgas] * len(textos)
    for barra, texto, folga in zip(barras, textos, folgas, strict=True):
        eixo.text(barra.get_x() + barra.get_width() / 2., barra.get_height() + folga, texto,
                  ha="center", **estilo)


def cartao(eixo: Axes, xy: tuple[float, float], largura: float, altura: float, fundo: str,
           borda: str, espessura: float, alpha: float = 0.3) -> None:
    """Retângulo de fundo usado nos painéis de texto."""
    eixo.add_patch(plt.Rectangle(xy, largura, altura, facecolor=fundo, alpha=alpha,
                                 edgecolor=borda, linewidth=espessura))


def salvar(figura: Figure, pasta: Path, nome: str, ajustar: bool = True) -> None:
    """Grava a figura em PNG (150 dpi), fecha-a e informa o arquivo."""
    pasta.mkdir(parents=True, exist_ok=True)
    if ajustar:
        figura.tight_layout()
    figura.savefig(pasta / nome, dpi=150, bbox_inches="tight")
    plt.close(figura)
    print(f"  [OK] {nome}")
