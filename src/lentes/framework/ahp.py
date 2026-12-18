"""AHP (Saaty): matrizes de comparação par a par, consistência e pesos globais."""
from collections.abc import Sequence
from dataclasses import dataclass
from itertools import combinations

import numpy as np

from lentes.framework.parametros import CRITERIOS, LIMITE_CR

# Índices de consistência aleatória de Saaty por ordem da matriz.
RI_SAATY = {1: 0.0, 2: 0.0, 3: 0.58, 4: 0.90, 5: 1.12, 6: 1.24, 7: 1.32, 8: 1.41, 9: 1.45}


@dataclass(frozen=True)
class Matriz:
    """Matriz de comparação com seu vetor de prioridades e a consistência."""

    nomes: tuple[str, ...]
    valores: np.ndarray
    pesos: np.ndarray
    lambda_max: float
    ci: float
    cr: float


@dataclass(frozen=True)
class Rodada:
    """Rodada de julgamento do bloco de valor, como informada e como recalculada."""

    informado: dict
    matriz: Matriz


@dataclass(frozen=True)
class Hierarquia:
    matrizes: dict[str, Matriz]
    pesos_globais: dict[str, float]
    pesos_dimensoes: dict[str, float]
    rodadas: list[Rodada]


# Grupo da hierarquia -> (chave no arquivo de julgamentos, critérios comparados).
GRUPOS = {
    "dimensoes": ("dimensoes", ("valor", "balanceamento", "aderencia", "resiliencia")),
    "valor": ("maximizacao_valor", ("faturamento", "margem", "volume")),
    "aderencia": ("aderencia_estrategica", ("positivas", "negativas")),
    "resiliencia": ("resiliencia", ("fornecedor", "personalizacao", "exigencia")),
}


def media_geometrica(valores: float | Sequence[float]) -> float:
    """Agrega julgamentos (ou notas) do painel pela média geométrica."""
    x = np.asarray(valores, dtype=float).reshape(-1)
    if x.size == 0 or np.any(x <= 0):
        raise ValueError("A média geométrica exige ao menos um julgamento positivo.")
    return float(np.exp(np.mean(np.log(x))))


def montar_matriz(nomes: Sequence[str], julgamentos: dict) -> np.ndarray:
    """Matriz recíproca a partir de ``{"a_b": valor ou lista de valores}``."""
    matriz = np.ones((len(nomes), len(nomes)))
    for (i, a), (j, b) in combinations(enumerate(nomes), 2):
        valor = media_geometrica(julgamentos[f"{a}_{b}"])
        matriz[i, j] = valor
        matriz[j, i] = 1.0 / valor
    return matriz


def analisar(nomes: Sequence[str], valores: np.ndarray) -> Matriz:
    """Autovetor principal, lambda máximo, CI e CR de uma matriz de comparação."""
    autovalores, autovetores = np.linalg.eig(valores)
    principal = int(np.argmax(autovalores.real))
    lambda_max = autovalores.real[principal]
    pesos = np.abs(autovetores[:, principal].real)
    n = len(nomes)
    ci = max(0.0, (lambda_max - n) / (n - 1)) if n > 1 else 0.0
    ri = RI_SAATY[n]
    cr = ci / ri if ri > 0 else 0.0
    return Matriz(tuple(nomes), valores, pesos / pesos.sum(), float(lambda_max),
                  float(ci), float(cr))


def exigir_consistencia(matrizes: dict[str, Matriz]) -> None:
    """Interrompe se alguma matriz usada no cálculo tiver CR acima do limite."""
    violacoes = {nome: round(m.cr, 4) for nome, m in matrizes.items() if m.cr > LIMITE_CR}
    if violacoes:
        raise ValueError(f"Matrizes AHP acima do limite CR={LIMITE_CR}: {violacoes}")


def montar_hierarquia(julgamentos: dict) -> Hierarquia:
    """Monta as quatro matrizes usadas e os pesos globais dos nove critérios.

    Balanceamento tem critério único (disponibilidade), que herda o peso da dimensão.
    As rodadas anteriores do bloco de valor são só registradas, sem exigir consistência.
    """
    matrizes = {
        grupo: analisar(nomes, montar_matriz(nomes, julgamentos[chave]))
        for grupo, (chave, nomes) in GRUPOS.items()
    }
    exigir_consistencia(matrizes)
    d_valor, d_balanceamento, d_aderencia, d_resiliencia = matrizes["dimensoes"].pesos
    globais = [
        *(matrizes["valor"].pesos * d_valor),
        *(matrizes["aderencia"].pesos * d_aderencia),
        *(matrizes["resiliencia"].pesos * d_resiliencia),
        d_balanceamento,
    ]
    nomes_valor = GRUPOS["valor"][1]
    rodadas = [
        Rodada(rodada, analisar(nomes_valor, montar_matriz(nomes_valor, rodada)))
        for rodada in julgamentos.get("rodadas_maximizacao_valor", [])
    ]
    return Hierarquia(
        matrizes=matrizes,
        pesos_globais=dict(zip(CRITERIOS, globais, strict=True)),
        pesos_dimensoes=dict(zip(GRUPOS["dimensoes"][1], matrizes["dimensoes"].pesos,
                                 strict=True)),
        rodadas=rodadas,
    )
