"""Gera G1-G9 em PNG a 300 dpi e 16 cm de largura, sem títulos internos."""

import textwrap

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from matplotlib.patches import Rectangle
from matplotlib.ticker import FuncFormatter

from lentes.comum.formatacao import br
from lentes.framework.cenarios import UNICOS, ordem_decrescente
from lentes.framework.parametros import PASTA_SAIDA, ROTULOS
from lentes.framework.resultado import QUADRANTES, Analise, maiores_deslocamentos

OUT = PASTA_SAIDA / "figuras"
WIDTH = 16 / 2.54
COLORS = [
    "#17365D",
    "#4472C4",
    "#9DC3E6",
    "#806000",
    "#BF9000",
    "#548235",
    "#A9D18E",
    "#7030A0",
    "#7F7F7F",
]
HATCHES = ["", "//", "\\\\", "..", "xx", "++", "oo", "--", "**"]
CLASSES = {"A": "#1f4e79", "B": "#8faadc", "C": "#e2e2e2"}
plt.rcParams.update(
    {
        "font.family": ["Arial", "Helvetica", "DejaVu Sans"],
        "font.size": 10,
        "axes.spines.top": False,
        "axes.spines.right": False,
        "axes.linewidth": 0.65,
        "figure.facecolor": "white",
        "axes.facecolor": "white",
        "savefig.facecolor": "white",
        "hatch.linewidth": 0.55,
    }
)


def formatter(digits: int = 1) -> FuncFormatter:
    return FuncFormatter(lambda x, _: br(x, digits))


def wrap(s: str, width: int = 28) -> str:
    return "\n".join(textwrap.wrap(s, width=width, break_long_words=False, break_on_hyphens=False))


def save(fig: plt.Figure, name: str) -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    fig.savefig(OUT / f"{name}.png", dpi=300)
    fig.savefig(OUT / f"{name}.pdf")
    plt.close(fig)


def g1(a: Analise) -> None:
    fig, ax = plt.subplots(figsize=(WIDTH, 3.5), layout="constrained")
    p = a.portfolio
    ranking = p.ranking_abc
    xs = np.arange(1, len(ranking) + 1)
    vals = [v for _, v in ranking]
    cls = [p.classes[f] for f, _ in ranking]
    ax.bar(xs, vals, width=0.86, color=[CLASSES[c] for c in cls], edgecolor="#555", linewidth=0.2)
    ax.set_xlabel("Famílias em ordem decrescente de faturamento (posição)")
    ax.set_ylabel("Faturamento (R$)")
    ax.yaxis.set_major_formatter(formatter(0))
    ax.set_xlim(0.3, len(ranking) + 0.7)
    ax2 = ax.twinx()
    ax2.spines["right"].set_visible(True)
    cum = [p.acumulado[f] for f, _ in ranking]
    ax2.plot(xs, cum, color="black", linewidth=1.15)
    ax2.set_ylim(0, 100)
    ax2.set_ylabel("Faturamento acumulado (%)")
    ax2.yaxis.set_major_formatter(formatter(0))
    nA, nB = p.totais_classes["A"].families, p.totais_classes["B"].families
    for x in (nA + 0.5, nA + nB + 0.5):
        ax.axvline(x, color="#333", linestyle="--", linewidth=0.8)
    for label, x in (
        ("Classe A", nA / 2),
        ("Classe B", nA + nB / 2),
        ("Classe C", nA + nB + (len(ranking) - nA - nB) / 2),
    ):
        ax.text(x, ax.get_ylim()[1] * 0.91, label, ha="center", fontsize=10, fontweight="bold")
    save(fig, "G1_curva_abc")


# (itens da regra, rótulo, deslocamento do texto em pontos) destacados no G2.
REGRAS_ROTULADAS = (
    ({"Material=CR-39", "Indice=1.59"}, "CR-39 e índice 1,59", (-8, 23)),
    ({"Revestimento=Incolor", "Indice=1.59"}, "Incolor e índice 1,59", (24, -23)),
    ({"Indice=1.60", "Material=ULTRAVEX"}, "Índice 1,60 e ULTRAVEX", (-118, 24)),
    ({"Indice=1.74", "Tipo=BIFOCAL"}, "Índice 1,74 e bifocal", (38, -34)),
)


def g2(a: Analise) -> None:
    rules = a.regras
    fig, ax = plt.subplots(figsize=(WIDTH, 3.7), layout="constrained")
    sc = ax.scatter(
        [100 * r["suporte"] for r in rules],
        [100 * r["confianca"] for r in rules],
        c=[r["lift"] for r in rules],
        s=[28 + 28 * (r["lift"] - 1) for r in rules],
        cmap="cividis",
        edgecolor="black",
        linewidth=0.45,
    )
    cb = fig.colorbar(sc, ax=ax, pad=0.015)
    cb.set_label("Lift")
    cb.ax.yaxis.set_major_formatter(formatter(2))
    for target_items, label, offset in REGRAS_ROTULADAS:
        matched = [r for r in rules if set(r["antecedente"] + r["consequente"]) == target_items]
        if matched:
            r = max(matched, key=lambda x: x["confianca"])
            ax.annotate(
                label,
                (100 * r["suporte"], 100 * r["confianca"]),
                xytext=offset,
                textcoords="offset points",
                fontsize=10,
                arrowprops={"arrowstyle": "-", "linewidth": 0.5},
            )
    ax.set_xlabel("Suporte (%)")
    ax.set_ylabel("Confiança (%)")
    ax.xaxis.set_major_formatter(formatter(1))
    ax.yaxis.set_major_formatter(formatter(1))
    save(fig, "G2_dispersao_regras")


# Um (marcador, cor) por quadrante, na ordem de QUADRANTES.
MARCADORES = (("o", "#17365D"), ("s", "#8FAADC"), ("^", "#806000"), ("D", "#7F7F7F"))


def g3(a: Analise) -> None:
    fig, ax = plt.subplots(figsize=(WIDTH, 5.2), layout="constrained")
    p = a.portfolio
    for quad, (marker, color) in zip(QUADRANTES, MARCADORES, strict=True):
        names = [f for f, q in p.quadrantes.items() if q == quad]
        ax.scatter(
            [p.produtos[f].quantidade for f in names],
            [p.produtos[f].margem_pct for f in names],
            marker=marker,
            s=22,
            color=color,
            edgecolor="black",
            linewidth=0.35,
            alpha=0.9,
            label=f"{quad} ({len(names)})",
        )
    ax.axvline(p.mediana_volume, color="#333", linestyle="--", linewidth=0.8)
    ax.axhline(p.mediana_margem_pct, color="#333", linestyle="--", linewidth=0.8)
    ax.axhline(0, color="black", linewidth=1)
    ax.set_xlabel("Volume vendido (unidades)")
    ax.set_ylabel("Margem bruta (%)")
    ax.xaxis.set_major_formatter(formatter(0))
    ax.yaxis.set_major_formatter(formatter(0))
    ax.legend(loc="upper center", bbox_to_anchor=(0.5, -0.19), ncol=2, frameon=False, fontsize=10)
    save(fig, "G3_matriz_bcg_adaptada")


def g4(a: Analise) -> None:
    types = ["MONOFOCAL", "BIFOCAL", "PROGRESSIVA", "OCUPACIONAL"]
    mats = ["CR-39", "POLI", "ULTRAVEX", "Trivex", "High-Index"]
    values = np.full((4, 5), np.nan)
    ns = np.zeros((4, 5), dtype=int)
    for i, t in enumerate(types):
        for j, m in enumerate(mats):
            grupo = a.portfolio.tipo_material.get((t, m))
            if grupo:
                values[i, j] = grupo.margin_pct
                ns[i, j] = grupo.n
    masked = np.ma.masked_invalid(values)
    fig, ax = plt.subplots(figsize=(WIDTH, 3.9), layout="constrained")
    cm = plt.get_cmap("cividis").copy()
    cm.set_bad("#eeeeee")
    im = ax.imshow(masked, cmap=cm, aspect="auto")
    for i in range(4):
        for j in range(5):
            if np.isfinite(values[i, j]):
                text_color = (
                    "white"
                    if values[i, j] < (np.nanmin(values) + np.nanmax(values)) / 2
                    else "black"
                )
                ax.text(
                    j,
                    i,
                    f"{br(values[i, j], 1)}%\nn = {ns[i, j]}",
                    ha="center",
                    va="center",
                    fontsize=10,
                    color=text_color,
                )
            else:
                ax.text(j, i, "sem\nregistro", ha="center", va="center", fontsize=10, color="#444")
            if ns[i, j] < 3:
                ax.add_patch(
                    Rectangle(
                        (j - 0.5, i - 0.5),
                        1,
                        1,
                        fill=False,
                        hatch="///",
                        edgecolor="#777",
                        linewidth=0.2,
                    )
                )
    ax.set_xticks(range(5), mats)
    ax.set_yticks(range(4), [x.capitalize() for x in types])
    ax.set_xlabel("Material")
    ax.set_ylabel("Tipo de lente")
    for spine in ax.spines.values():
        spine.set_visible(False)
    cb = fig.colorbar(im, ax=ax, pad=0.02)
    cb.set_label("Margem média (%)")
    cb.ax.yaxis.set_major_formatter(formatter(0))
    save(fig, "G4_mapa_calor_margem_tipo_material")


def g5(a: Analise) -> None:
    s = a.s0
    fam = a.familias
    fig, axes = plt.subplots(1, 2, figsize=(WIDTH, 15.0), layout="constrained")
    for ax, label, rede, color in [
        (axes[0], "Rede positiva", s.positiva, "#17365D"),
        (axes[1], "Rede negativa", s.negativa, "#806000"),
    ]:
        rc = rede.rc
        idx = np.argsort(rc)[-15:]
        ax.barh(range(15), rc[idx], color=color, edgecolor="black", linewidth=0.35, height=0.74)
        ax.set_yticks(range(15), [wrap(fam[i], 18) for i in idx], fontsize=10)
        ax.set_xlabel(f"Proeminência (R + C) — {label}")
        ax.xaxis.set_major_formatter(formatter(1))
    save(fig, "G5_proeminencia_redes")


def g6(a: Analise) -> None:
    wsm = a.s0.wsm
    fam = a.familias
    idx = ordem_decrescente(wsm.final)[:20][::-1]
    contrib = wsm.notas * wsm.pesos
    fig, ax = plt.subplots(figsize=(WIDTH, 16.0))
    left = np.zeros(20)
    for j, label in enumerate(ROTULOS):
        vals = contrib[idx, j]
        ax.barh(
            range(20),
            vals,
            left=left,
            color=COLORS[j],
            hatch=HATCHES[j],
            edgecolor="#333",
            linewidth=0.25,
            height=0.74,
            label=label,
        )
        left += vals
    ax.set_yticks(
        range(20), [f"{20 - k}. {wrap(fam[i], 25)}" for k, i in enumerate(idx)], fontsize=10
    )
    for k, i in enumerate(idx):
        ax.text(left[k] + 0.035, k, br(wsm.final[i], 3), va="center", fontsize=10)
    ax.set_xlabel("Contribuição para a nota final F (peso global × nota)")
    ax.xaxis.set_major_formatter(formatter(1))
    ax.set_xlim(0, float(left.max()) * 1.12)
    ax.legend(loc="upper center", bbox_to_anchor=(0.5, -0.095), ncol=3, frameon=False, fontsize=9.5)
    fig.subplots_adjust(bottom=0.14)
    save(fig, "G6_ranking_wsm_contribuicoes")


def g7(a: Analise) -> None:
    fam = a.familias
    n = len(fam)
    x = np.array([a.abc_wsm.posicoes_abc[f] for f in fam])
    y = np.array([a.abc_wsm.posicoes_wsm[f] for f in fam])
    rises, falls = maiores_deslocamentos(a.movimento, 5)
    fig, ax = plt.subplots(figsize=(WIDTH, 5.8), layout="constrained")
    ax.scatter(x, y, s=18, color="#B7B7B7", edgecolor="#333", linewidth=0.35)
    ax.plot([1, n], [1, n], linestyle="--", color="black", linewidth=0.85)
    labels = {i: f"↑{k + 1}" for k, i in enumerate(rises)}
    labels.update({i: f"↓{k + 1}" for k, i in enumerate(falls)})
    for k, i in enumerate(rises + falls):
        ax.scatter(
            x[i],
            y[i],
            s=31,
            marker="o" if i in rises else "s",
            color="#17365D" if i in rises else "#806000",
            edgecolor="black",
            linewidth=0.45,
            zorder=3,
        )
        dx = 5 if k % 2 == 0 else -5
        dy = 8 if (k // 2) % 2 == 0 else -9
        ax.annotate(
            labels[i],
            (x[i], y[i]),
            xytext=(dx, dy),
            textcoords="offset points",
            fontsize=10,
            fontweight="bold",
            ha="left" if dx > 0 else "right",
            arrowprops={"arrowstyle": "-", "linewidth": 0.35, "color": "#555"},
        )
    ax.set_xlabel("Posição no ranking ABC (1 a 83)")
    ax.set_ylabel("Posição no ranking WSM (1 a 83)")
    ax.set_xlim(0, n + 2)
    ax.set_ylim(n + 2, 0)
    ax.xaxis.set_major_formatter(formatter(0))
    ax.yaxis.set_major_formatter(formatter(0))
    save(fig, "G7_posicao_abc_wsm")


def g8(a: Analise) -> None:
    fam = a.familias
    m = a.movimento
    rises, falls = maiores_deslocamentos(m, 10)
    order = sorted(rises + falls, key=lambda i: m[i])
    fig, ax = plt.subplots(figsize=(WIDTH, 14.0), layout="constrained")
    bars = ax.barh(
        range(20),
        [m[i] for i in order],
        height=0.74,
        color=["#17365D" if m[i] > 0 else "#806000" if m[i] < 0 else "#7F7F7F" for i in order],
        edgecolor="black",
        linewidth=0.35,
    )
    for bar, i in zip(bars, order, strict=True):
        bar.set_hatch("//" if m[i] < 0 else "")
    ax.axvline(0, color="black", linewidth=0.8)
    ax.set_yticks(range(20), [wrap(fam[i], 27) for i in order], fontsize=10)
    for row, i in enumerate(order):
        ax.text(
            m[i] + (1 if m[i] >= 0 else -1),
            row,
            br(abs(m[i]), 0),
            ha="left" if m[i] >= 0 else "right",
            va="center",
            fontsize=10,
        )
    ax.set_xlabel("Posições ganhas (+) ou perdidas (−) do ABC para o WSM")
    ax.xaxis.set_major_formatter(FuncFormatter(lambda x, _: br(x, 0).replace("-", "−")))
    ax.set_xlim(min(m[order]) - 8, max(m[order]) + 8)
    save(fig, "G8_maiores_deslocamentos")


def g9(a: Analise) -> None:
    names = ["S1 mín.", "S1 máx.", *UNICOS]
    vals = [
        a.resumo_s1.spearman_min,
        a.resumo_s1.spearman_max,
        *(a.comparacoes[k].spearman for k in UNICOS),
    ]
    fig, ax = plt.subplots(figsize=(WIDTH, 4.1), layout="constrained")
    ax.bar(
        range(9),
        vals,
        color=["#9DC3E6"] * 2 + ["#17365D"] * 7,
        edgecolor="black",
        linewidth=0.4,
        width=0.68,
    )
    ax.axhline(0.90, color="black", linestyle="--", linewidth=0.9, label="Referência (0,90)")
    for i, v in enumerate(vals):
        ax.text(
            i, min(v + 0.012, 1.08), br(v, 4), ha="center", va="bottom", fontsize=10, rotation=90
        )
    ax.set_xticks(range(9), names)
    ax.set_ylim(0, 1.15)
    ax.set_ylabel("Correlação de Spearman contra S0")
    ax.set_xlabel("Cenário")
    ax.yaxis.set_major_formatter(formatter(1))
    ax.legend(loc="upper center", bbox_to_anchor=(0.5, -0.18), frameon=False)
    save(fig, "G9_sensibilidade_spearman")


def gerar(a: Analise) -> None:
    """Grava G1-G9 em PNG e PDF."""
    for figura in (g1, g2, g3, g4, g5, g6, g7, g8, g9):
        figura(a)
