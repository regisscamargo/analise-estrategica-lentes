"""
===============================================================================
PAINEL DE DECISÃO ESTRATÉGICA - GRÁFICOS PARA GESTÃO
===============================================================================

Implementação: Regis Camargo (colaboração técnica)
Propósito: Painel de decisão estratégica para donos de negócio
Público-alvo: Donos, gestores e analistas de negócio (não técnicos)

GRÁFICOS DE DECISÃO:
1. SEMÁFORO - Visão geral de recommendations
2. TOP INVESTIR - Prioridade máxima
3. TOP VENDER MAIS - Potencial de crescimento
4. CUIDADO! - Produtos com margem negativa
5. DESCONTINUAR - Candidatos a corte
6. MATRIZ DE DECISÃO - 4 zonas de ação
7. COMPARATIVO - Tipo e material
8. PLANO DE AÇÃO - Resumo executivo
9. RANKING COMPLETO - Ganhadores e perdedores
"""

import json
import os
from collections import defaultdict

try:
    import matplotlib
    matplotlib.use('Agg')
    import matplotlib.pyplot as plt
    import matplotlib.patches as mpatches
    import numpy as np
    MATPLOTLIB_DISPONIVEL = True
except ImportError:
    MATPLOTLIB_DISPONIVEL = False
    print("[AVISO] matplotlib não disponível.")

CAMINHO_DADOS = os.environ.get("DADOS_VENDAS", os.path.join(os.path.dirname(__file__), "..", "data", "dados_vendas.json"))
PASTA_GRAFICOS = os.environ.get("PASTA_GRAFICOS", os.path.join(os.path.dirname(__file__), "..", "resultados", "graficos_decisao"))

if MATPLOTLIB_DISPONIVEL:
    plt.rcParams['figure.facecolor'] = 'white'
    plt.rcParams['axes.facecolor'] = 'white'
    plt.rcParams['font.size'] = 11
    plt.rcParams['axes.titlesize'] = 14
    plt.rcParams['axes.labelsize'] = 12
    plt.rcParams['xtick.labelsize'] = 10
    plt.rcParams['ytick.labelsize'] = 10

VERDE = '#28A745'
VERDE_CLARO = '#90EE90'
VERMELHO = '#DC3545'
VERMELHO_CLARO = '#FFB6C1'
AMARELO = '#FFC107'
AMARELO_CLARO = '#FFF3CD'
AZUL = '#2E86AB'
AZUL_CLARO = '#ADD8E6'
LARANJA = '#FD7E14'
ROXO = '#6F42C1'
CINZA = '#6C757D'
CINZA_CLARO = '#E9ECEF'
PRETO = '#212529'

def carregar_dados():
    with open(CAMINHO_DADOS, "r", encoding="utf-8") as f:
        return json.load(f)

def formatar_nome(nome, max_len=55):
    if len(nome) <= max_len:
        return nome
    return nome[:max_len-3] + "..."

def formatar_valor(valor):
    if valor >= 1000000:
        return f"R$ {valor/1000000:.1f}M"
    elif valor >= 1000:
        return f"R$ {valor/1000:.0f}k"
    return f"R$ {valor:.0f}"

def processar_analise(dados):
    familias = defaultdict(lambda: {"valor": 0, "qtd": 0, "margem": 0, "vendas": 0})
    tipos = defaultdict(lambda: {"valor": 0, "qtd": 0, "margem": 0, "vendas": 0})
    materiais = defaultdict(lambda: {"valor": 0, "qtd": 0, "margem": 0, "vendas": 0})

    for d in dados:
        fam = d["Familia"]
        familias[fam]["valor"] += d["Valor_Total"]
        familias[fam]["qtd"] += d["Quantidade"]
        familias[fam]["margem"] += d["Margem"]
        familias[fam]["vendas"] += 1
        familias[fam]["nome_completo"] = d["Familia"]

        tipos[d["Tipo"]]["valor"] += d["Valor_Total"]
        tipos[d["Tipo"]]["qtd"] += d["Quantidade"]
        tipos[d["Tipo"]]["margem"] += d["Margem"]
        tipos[d["Tipo"]]["vendas"] += 1

        materiais[d["Material"]]["valor"] += d["Valor_Total"]
        materiais[d["Material"]]["qtd"] += d["Quantidade"]
        materiais[d["Material"]]["margem"] += d["Margem"]
        materiais[d["Material"]]["vendas"] += 1

    total_valor = sum(f["valor"] for f in familias.values())
    total_qtd = sum(f["qtd"] for f in familias.values())
    total_margem = sum(f["margem"] for f in familias.values())

    for f in familias.values():
        f["margem_pct"] = (f["margem"] / f["valor"] * 100) if f["valor"] > 0 else 0
        f["part_qtd"] = (f["qtd"] / total_qtd * 100) if total_qtd > 0 else 0
        f["part_valor"] = (f["valor"] / total_valor * 100) if total_valor > 0 else 0
        f["ticket"] = (f["valor"] / f["vendas"]) if f["vendas"] > 0 else 0

    for t in tipos.values():
        t["margem_pct"] = (t["margem"] / t["valor"] * 100) if t["valor"] > 0 else 0
        t["ticket"] = (t["valor"] / t["vendas"]) if t["vendas"] > 0 else 0

    for m in materiais.items():
        m[1]["margem_pct"] = (m[1]["margem"] / m[1]["valor"] * 100) if m[1]["valor"] > 0 else 0
        m[1]["ticket"] = (m[1]["valor"] / m[1]["vendas"]) if m[1]["vendas"] > 0 else 0

    media_margem = (total_margem / total_valor * 100) if total_valor > 0 else 0
    media_qtd = total_qtd / len(familias) if familias else 1

    return familias, tipos, materiais, total_valor, total_qtd, total_margem, media_margem, media_qtd

def calcular_score_decisao(f, media_margem, media_qtd):
    score = 0
    peso_venda = 0.35
    peso_margem = 0.40
    peso_part = 0.25

    if f["margem_pct"] >= media_margem * 1.2:
        score += peso_margem * 100
    elif f["margem_pct"] >= media_margem:
        score += peso_margem * 80
    elif f["margem_pct"] >= 0:
        score += peso_margem * 50
    else:
        score += peso_margem * max(0, 30 + f["margem_pct"])

    if f["qtd"] >= media_qtd * 1.5:
        score += peso_venda * 100
    elif f["qtd"] >= media_qtd:
        score += peso_venda * 70
    elif f["qtd"] >= media_qtd * 0.5:
        score += peso_venda * 40
    else:
        score += peso_venda * 20

    if f["part_qtd"] >= 2:
        score += peso_part * 100
    elif f["part_qtd"] >= 1:
        score += peso_part * 70
    elif f["part_qtd"] >= 0.5:
        score += peso_part * 40
    else:
        score += peso_part * 20

    return score

def classificar_produtos(familias, media_margem, media_qtd):
    investir = []
    vender_mais = []
    melhorar = []
    descontinuar = []

    for fam, f in familias.items():
        score = calcular_score_decisao(f, media_margem, media_qtd)
        margem = f["margem_pct"]
        qtd = f["qtd"]

        if margem < 0 and qtd < media_qtd * 0.3:
            descontinuar.append((fam, f, score))
        elif margem < 0 and qtd >= media_qtd * 0.3:
            melhorar.append((fam, f, score))
        elif margem >= media_margem and qtd >= media_qtd:
            investir.append((fam, f, score))
        elif margem >= media_margem * 0.8 and qtd >= media_qtd * 0.7:
            vender_mais.append((fam, f, score))
        elif margem >= 0 and qtd >= media_qtd:
            melhorar.append((fam, f, score))
        else:
            descontinuar.append((fam, f, score))

    investir.sort(key=lambda x: x[2], reverse=True)
    vender_mais.sort(key=lambda x: x[2], reverse=True)
    melhorar.sort(key=lambda x: x[2], reverse=True)
    descontinuar.sort(key=lambda x: x[1]["margem"])

    return investir, vender_mais, melhorar, descontinuar

def criar_semaforo(investir, vender_mais, melhorar, descontinuar, total_valor, total_margem):
    fig, ax = plt.subplots(figsize=(18, 12))
    fig.patch.set_facecolor('white')

    ax.set_xlim(0, 10)
    ax.set_ylim(0, 12)
    ax.axis('off')

    ax.text(5, 11.5, 'PAINEL DE DECISAO ESTRATEGICA', ha='center', va='center',
            fontsize=22, fontweight='bold', color=PRETO)
    ax.text(5, 11.0, 'Recomendacoes Baseadas em Dados - Portfolio de Lentes', ha='center', va='center',
            fontsize=13, color=CINZA)

    ax.add_patch(plt.Rectangle((0.3, 8.0), 9.4, 2.7, facecolor=VERDE_CLARO, alpha=0.3, edgecolor=VERDE, linewidth=4))
    ax.text(0.6, 10.4, 'VERDE - INVISTA', fontsize=16, fontweight='bold', color=VERDE, va='center')
    ax.text(3.5, 10.4, f'{len(investir)} produtos', fontsize=12, color=CINZA, va='center')
    ax.text(6.5, 10.4, f'Valor: R$ {sum(f[1]["valor"] for f in investir):,.0f}', fontsize=12, fontweight='bold', va='center')
    ax.text(8.7, 10.4, f'Margem: {sum(f[1]["margem_pct"] for f in investir)/len(investir):.1f}%', fontsize=12, fontweight='bold', color=VERDE, va='center')

    invest_valor_total = sum(f[1]["valor"] for f in investir)
    invest_margem_total = sum(f[1]["margem"] for f in investir)
    ax.text(0.6, 9.8, f'Faturamento: R$ {invest_valor_total:,.0f} | Margem: R$ {invest_margem_total:,.0f}', fontsize=10, color=VERDE)

    y_pos = 9.2
    for i, (fam, f, score) in enumerate(investir[:6]):
        nome = formatar_nome(fam, 60)
        ax.text(0.8, y_pos - i*0.35, f"{i+1}. {nome}", fontsize=10, color=PRETO)

    ax.add_patch(plt.Rectangle((0.3, 4.5), 9.4, 3.3, facecolor=AMARELO_CLARO, alpha=0.3, edgecolor=AMARELO, linewidth=4))
    ax.text(0.6, 7.5, 'AMARELO - PRECISA MELHORAR', fontsize=16, fontweight='bold', color='#B7950B', va='center')
    ax.text(5.5, 7.5, f'{len(melhorar)} produtos', fontsize=12, color=CINZA, va='center')
    ax.text(7.5, 7.5, f'Perda: R$ {abs(sum(f[1]["margem"] for f in melhorar if f[1]["margem"] < 0)):,.0f}', fontsize=12, fontweight='bold', color='#B7950B', va='center')

    melhorar_perda = abs(sum(f[1]["margem"] for f in melhorar if f[1]["margem"] < 0))
    ax.text(0.6, 6.9, f'Perda total produtos negativos: R$ {melhorar_perda:,.0f}', fontsize=10, color='#B7950B')

    y_pos = 6.4
    negativos = [(f, d, s) for f, d, s in melhorar if d["margem"] < 0][:6]
    for i, (fam, f, score) in enumerate(negativos):
        nome = formatar_nome(fam, 60)
        ax.text(0.8, y_pos - i*0.35, f"{i+1}. {nome} | Margem: {f['margem_pct']:.1f}%", fontsize=9, color=VERMELHO)

    ax.add_patch(plt.Rectangle((0.3, 0.3), 9.4, 4.0, facecolor=VERMELHO_CLARO, alpha=0.3, edgecolor=VERMELHO, linewidth=4))
    ax.text(0.6, 4.0, 'VERMELHO - DESCONTINUE', fontsize=16, fontweight='bold', color=VERMELHO, va='center')
    ax.text(5.0, 4.0, f'{len(descontinuar)} produtos', fontsize=12, color=CINZA, va='center')
    ax.text(7.2, 4.0, f'Perda: R$ {abs(sum(f[1]["margem"] for f in descontinuar)):,.0f}', fontsize=12, fontweight='bold', color=VERMELHO, va='center')

    y_pos = 3.5
    for i, (fam, f, score) in enumerate(descontinuar[:8]):
        nome = formatar_nome(fam, 55)
        ax.text(0.8, y_pos - i*0.35, f"{i+1}. {nome}", fontsize=9, color=PRETO)

    ax.text(5, 0.1, f'Faturamento Total: R$ {total_valor:,.0f} | Margem Total: R$ {total_margem:,.0f} ({total_margem/total_valor*100:.1f}%)',
            ha='center', va='center', fontsize=11, style='italic', color=CINZA)

    plt.tight_layout()
    plt.savefig(f"{PASTA_GRAFICOS}/01_semaforo_decisao.png", dpi=150, bbox_inches='tight', facecolor='white')
    plt.close()
    print("[OK] 01_semaforo_decisao.png")

def criar_top_investir(investir):
    fig, ax = plt.subplots(figsize=(18, 12))
    fig.patch.set_facecolor('white')

    top = investir[:15]

    nomes = [formatar_nome(f[0], 55) for f in top]
    margens = [f[1]["margem_pct"] for f in top]
    valores = [f[1]["valor"] for f in top]
    quantidades = [f[1]["qtd"] for f in top]

    y_pos = np.arange(len(nomes))

    bars = ax.barh(y_pos, margens, color=VERDE, edgecolor='white', height=0.75, alpha=0.85)
    ax.set_yticks(y_pos)
    ax.set_yticklabels(nomes, fontsize=11)
    ax.invert_yaxis()

    ax.set_xlabel('Margem (%)', fontsize=13, fontweight='bold')
    ax.set_title('TOP 15 - PRODUTOS PARA INVESTIR', fontsize=18, fontweight='bold', pad=20, color=VERDE)
    ax.axvline(x=0, color='black', linewidth=1)

    for i, (m, v, q) in enumerate(zip(margens, valores, quantidades)):
        ax.text(m + 0.3, i, f'{m:.1f}% | R$ {v:,.0f} | {q} un', va='center', fontsize=10, fontweight='bold', color=VERDE)

    total_valor = sum(f[1]["valor"] for f in top)
    total_margem = sum(f[1]["margem"] for f in top)
    ax.text(0, -1.2, f'Total: R$ {total_valor:,.0f} | Margem: R$ {total_margem:,.0f}', fontsize=12, fontweight='bold', ha='left', color=VERDE,
            bbox=dict(boxstyle='round', facecolor=VERDE_CLARO, alpha=0.5, edgecolor=VERDE))

    ax.spines['top'].set_visible(False)
    ax.spines['right'].set_visible(False)
    ax.grid(axis='x', alpha=0.3, linestyle='--')

    plt.tight_layout()
    plt.savefig(f"{PASTA_GRAFICOS}/02_top_investir.png", dpi=150, bbox_inches='tight', facecolor='white')
    plt.close()
    print("[OK] 02_top_investir.png")

def criar_vender_mais(vender_mais):
    fig, ax = plt.subplots(figsize=(18, 12))
    fig.patch.set_facecolor('white')

    top = vender_mais[:15]

    nomes = [formatar_nome(f[0], 55) for f in top]
    margens = [f[1]["margem_pct"] for f in top]
    valores = [f[1]["valor"] for f in top]
    quantidades = [f[1]["qtd"] for f in top]

    y_pos = np.arange(len(nomes))

    bars = ax.barh(y_pos, margens, color=AZUL, edgecolor='white', height=0.75, alpha=0.85)
    ax.set_yticks(y_pos)
    ax.set_yticklabels(nomes, fontsize=11)
    ax.invert_yaxis()

    ax.set_xlabel('Margem (%)', fontsize=13, fontweight='bold')
    ax.set_title('TOP 15 - PRODUTOS PARA VENDER MAIS', fontsize=18, fontweight='bold', pad=20, color=AZUL)
    ax.axvline(x=0, color='black', linewidth=1)

    for i, (m, v, q) in enumerate(zip(margens, valores, quantidades)):
        ax.text(m + 0.3, i, f'{m:.1f}% | R$ {v:,.0f} | {q} un', va='center', fontsize=10, fontweight='bold', color=AZUL)

    total_valor = sum(f[1]["valor"] for f in top)
    media_margem = sum(f[1]["margem_pct"] for f in top) / len(top)
    ax.text(0, -1.2, f'Potencial: R$ {total_valor:,.0f} | Margem media: {media_margem:.1f}%', fontsize=12, fontweight='bold', ha='left', color=AZUL,
            bbox=dict(boxstyle='round', facecolor=AZUL_CLARO, alpha=0.5, edgecolor=AZUL))

    ax.spines['top'].set_visible(False)
    ax.spines['right'].set_visible(False)
    ax.grid(axis='x', alpha=0.3, linestyle='--')

    plt.tight_layout()
    plt.savefig(f"{PASTA_GRAFICOS}/03_vender_mais.png", dpi=150, bbox_inches='tight', facecolor='white')
    plt.close()
    print("[OK] 03_vender_mais.png")

def criar_cuidado_margem(melhorar):
    fig, ax = plt.subplots(figsize=(18, 12))
    fig.patch.set_facecolor('white')

    negativos = [(f, d, s) for f, d, s in melhorar if d["margem_pct"] < 0]
    negativos.sort(key=lambda x: x[1]["margem_pct"])

    top = negativos[:18] if len(negativos) >= 18 else negativos

    nomes = [formatar_nome(f[0], 55) for f, d, s in top]
    margens = [d["margem_pct"] for f, d, s in top]
    valores = [d["valor"] for f, d, s in top]
    perdas = [abs(d["margem"]) for f, d, s in top]

    y_pos = np.arange(len(nomes))

    bars = ax.barh(y_pos, margens, color=VERMELHO, edgecolor='white', height=0.75, alpha=0.85)
    ax.set_yticks(y_pos)
    ax.set_yticklabels(nomes, fontsize=11)
    ax.invert_yaxis()

    ax.set_xlabel('Margem (%)', fontsize=13, fontweight='bold')
    ax.set_title('CUIDADO! PRODUTOS COM MARGEM NEGATIVA', fontsize=18, fontweight='bold', pad=20, color=VERMELHO)
    ax.axvline(x=0, color='black', linewidth=2)

    for i, (m, v, p) in enumerate(zip(margens, valores, perdas)):
        ax.text(m - 0.5, i, f'{m:.1f}% | Perda: R$ {p:,.0f}', va='center', ha='right', fontsize=10, fontweight='bold', color=VERMELHO)

    total_perda = sum(p for p in perdas)
    ax.text(0, -1.2, f'PERDA TOTAL: R$ {total_perda:,.0f} em {len(negativos)} produtos', fontsize=13, fontweight='bold', ha='left', color=VERMELHO,
            bbox=dict(boxstyle='round', facecolor=VERMELHO_CLARO, alpha=0.5, edgecolor=VERMELHO))

    ax.spines['top'].set_visible(False)
    ax.spines['right'].set_visible(False)
    ax.grid(axis='x', alpha=0.3, linestyle='--')

    plt.tight_layout()
    plt.savefig(f"{PASTA_GRAFICOS}/04_cuidado_margem.png", dpi=150, bbox_inches='tight', facecolor='white')
    plt.close()
    print("[OK] 04_cuidado_margem.png")

def criar_descontinuar(descontinuar):
    fig, ax = plt.subplots(figsize=(18, 12))
    fig.patch.set_facecolor('white')

    top = descontinuar[:18]

    nomes = [formatar_nome(f[0], 55) for f, d, s in top]
    margens = [d["margem_pct"] for f, d, s in top]
    quantidades = [d["qtd"] for f, d, s in top]
    valores = [d["valor"] for f, d, s in top]

    y_pos = np.arange(len(nomes))

    bars = ax.barh(y_pos, quantidades, color=VERMELHO_CLARO, edgecolor=VERMELHO, height=0.75)
    ax.set_yticks(y_pos)
    ax.set_yticklabels(nomes, fontsize=11)
    ax.invert_yaxis()

    ax.set_xlabel('Quantidade Vendida', fontsize=13, fontweight='bold')
    ax.set_title('TOP 18 - CANDIDATOS A DESCONTINUACAO', fontsize=18, fontweight='bold', pad=20, color=VERMELHO)

    for i, (q, m, v) in enumerate(zip(quantidades, margens, valores)):
        ax.text(q + 0.2, i, f'{q} un | Margem: {m:.1f}% | R$ {v:,.0f}', va='center', fontsize=10, fontweight='bold', color=VERMELHO)

    total_valor = sum(v for v in valores)
    ax.text(0, -1.2, f'Descontinuar {len(descontinuar)} produtos | Valor afetado: R$ {total_valor:,.0f}', fontsize=12, fontweight='bold', ha='left', color=PRETO,
            bbox=dict(boxstyle='round', facecolor=VERMELHO_CLARO, alpha=0.5, edgecolor=VERMELHO))

    ax.spines['top'].set_visible(False)
    ax.spines['right'].set_visible(False)
    ax.grid(axis='x', alpha=0.3, linestyle='--')

    plt.tight_layout()
    plt.savefig(f"{PASTA_GRAFICOS}/05_descontinuar.png", dpi=150, bbox_inches='tight', facecolor='white')
    plt.close()
    print("[OK] 05_descontinuar.png")

def criar_matriz_decisao(familias, media_margem, media_qtd):
    fig, ax = plt.subplots(figsize=(16, 12))
    fig.patch.set_facecolor('white')

    for fam, f in familias.items():
        x = f["qtd"]
        y = f["margem_pct"]
        tamanho = f["part_valor"] * 10 + 50

        if f["margem_pct"] >= media_margem and f["qtd"] >= media_qtd:
            cor = VERDE
            alpha = 0.8
        elif f["margem_pct"] >= 0 and f["qtd"] >= media_qtd:
            cor = AZUL
            alpha = 0.7
        elif f["margem_pct"] >= media_margem * 0.5 and f["qtd"] >= media_qtd * 0.5:
            cor = AMARELO
            alpha = 0.7
        else:
            cor = VERMELHO
            alpha = 0.6

        ax.scatter(x, y, s=tamanho, c=cor, alpha=alpha, edgecolors='white', linewidths=2)
        ax.annotate(formatar_nome(fam, 20), (x, y), xytext=(5, 5), textcoords='offset points', fontsize=7, alpha=0.9)

    ax.axhline(y=media_margem, color=CINZA, linestyle='--', linewidth=2, alpha=0.7)
    ax.axvline(x=media_qtd, color=CINZA, linestyle='--', linewidth=2, alpha=0.7)
    ax.axhline(y=0, color='black', linewidth=1.5, alpha=0.5)

    ax.set_xlabel('QUANTIDADE VENDIDA (Volume)', fontsize=14, fontweight='bold')
    ax.set_ylabel('MARGEM (%)', fontsize=14, fontweight='bold')
    ax.set_title('MATRIZ DE DECISAO - ONDE INVESTIR VS DESCONTINUAR', fontsize=16, fontweight='bold', pad=20)

    legend_elements = [
        mpatches.Patch(color=VERDE, label='INVESTIR (Alta Margem + Alto Volume)', alpha=0.8),
        mpatches.Patch(color=AZUL, label='VENDER MAIS (Margem OK + Alto Volume)', alpha=0.7),
        mpatches.Patch(color=AMARELO, label='MELHORAR (Baixa Margem ou Volume)', alpha=0.7),
        mpatches.Patch(color=VERMELHO, label='DESCONTINUAR (Baixa Margem + Baixo Volume)', alpha=0.6)
    ]
    ax.legend(handles=legend_elements, loc='upper right', fontsize=10, framealpha=0.95)

    ax.text(media_qtd * 1.6, media_margem * 1.3, 'INVESTIR', ha='center', fontsize=13, fontweight='bold', color=VERDE)
    ax.text(media_qtd * 0.25, media_margem * 1.3, 'VENDER MAIS', ha='center', fontsize=13, fontweight='bold', color=AZUL)
    ax.text(media_qtd * 1.6, media_margem * 0.3, 'MELHORAR', ha='center', fontsize=13, fontweight='bold', color=AMARELO)
    ax.text(media_qtd * 0.25, media_margem * 0.3, 'DESCONTINUAR', ha='center', fontsize=13, fontweight='bold', color=VERMELHO)

    ax.grid(True, alpha=0.3, linestyle='--')
    ax.spines['top'].set_visible(False)
    ax.spines['right'].set_visible(False)

    plt.tight_layout()
    plt.savefig(f"{PASTA_GRAFICOS}/06_matriz_decisao.png", dpi=150, bbox_inches='tight', facecolor='white')
    plt.close()
    print("[OK] 06_matriz_decisao.png")

def criar_comparativo(tipos, materiais):
    fig, axes = plt.subplots(2, 2, figsize=(18, 14))
    fig.patch.set_facecolor('white')
    fig.suptitle('ANALISE POR TIPO E MATERIAL', fontsize=18, fontweight='bold', y=1.02)

    tipos_list = sorted(tipos.items(), key=lambda x: x[1]["margem_pct"], reverse=True)
    nomes_tipo = [t[0] for t in tipos_list]
    margens_tipo = [t[1]["margem_pct"] for t in tipos_list]
    valores_tipo = [t[1]["valor"] for t in tipos_list]
    cores_tipo = [VERDE if m >= 0 else VERMELHO for m in margens_tipo]

    bars1 = axes[0, 0].bar(nomes_tipo, margens_tipo, color=cores_tipo, edgecolor='white', width=0.6)
    axes[0, 0].set_title('MARGEM POR TIPO DE LENTE', fontsize=13, fontweight='bold')
    axes[0, 0].set_ylabel('Margem (%)', fontsize=11)
    axes[0, 0].axhline(y=0, color='black', linewidth=1)
    for bar, m, v in zip(bars1, margens_tipo, valores_tipo):
        y_pos = bar.get_height() + (0.5 if m >= 0 else -2)
        axes[0, 0].text(bar.get_x() + bar.get_width()/2., y_pos, f'{m:.1f}%\n(R$ {v/1000:.0f}k)', ha='center', fontsize=10, fontweight='bold')
    axes[0, 0].spines['top'].set_visible(False)
    axes[0, 0].spines['right'].set_visible(False)

    mats_list = sorted(materiais.items(), key=lambda x: x[1]["margem_pct"], reverse=True)
    nomes_mat = [m[0] for m in mats_list]
    margens_mat = [m[1]["margem_pct"] for m in mats_list]
    valores_mat = [m[1]["valor"] for m in mats_list]
    cores_mat = [VERDE if m >= 0 else VERMELHO for m in margens_mat]

    bars2 = axes[0, 1].bar(nomes_mat, margens_mat, color=cores_mat, edgecolor='white', width=0.6)
    axes[0, 1].set_title('MARGEM POR MATERIAL', fontsize=13, fontweight='bold')
    axes[0, 1].set_ylabel('Margem (%)', fontsize=11)
    axes[0, 1].axhline(y=0, color='black', linewidth=1)
    for bar, m, v in zip(bars2, margens_mat, valores_mat):
        y_pos = bar.get_height() + (0.5 if m >= 0 else -2)
        axes[0, 1].text(bar.get_x() + bar.get_width()/2., y_pos, f'{m:.1f}%\n(R$ {v/1000:.0f}k)', ha='center', fontsize=10, fontweight='bold')
    axes[0, 1].spines['top'].set_visible(False)
    axes[0, 1].spines['right'].set_visible(False)

    bars3 = axes[1, 0].bar(nomes_tipo, valores_tipo, color=AZUL, edgecolor='white', width=0.6)
    axes[1, 0].set_title('FATURAMENTO POR TIPO (R$)', fontsize=13, fontweight='bold')
    axes[1, 0].set_ylabel('Faturamento (R$)', fontsize=11)
    for bar, v in zip(bars3, valores_tipo):
        axes[1, 0].text(bar.get_x() + bar.get_width()/2., bar.get_height() + 500, f'R$ {v/1000:.0f}k', ha='center', fontsize=10, fontweight='bold')
    axes[1, 0].spines['top'].set_visible(False)
    axes[1, 0].spines['right'].set_visible(False)

    bars4 = axes[1, 1].bar(nomes_mat, valores_mat, color=AZUL, edgecolor='white', width=0.6)
    axes[1, 1].set_title('FATURAMENTO POR MATERIAL (R$)', fontsize=13, fontweight='bold')
    axes[1, 1].set_ylabel('Faturamento (R$)', fontsize=11)
    for bar, v in zip(bars4, valores_mat):
        axes[1, 1].text(bar.get_x() + bar.get_width()/2., bar.get_height() + 500, f'R$ {v/1000:.0f}k', ha='center', fontsize=10, fontweight='bold')
    axes[1, 1].spines['top'].set_visible(False)
    axes[1, 1].spines['right'].set_visible(False)

    plt.tight_layout()
    plt.savefig(f"{PASTA_GRAFICOS}/07_comparativo_tipo_material.png", dpi=150, bbox_inches='tight', facecolor='white')
    plt.close()
    print("[OK] 07_comparativo_tipo_material.png")

def criar_plano_acao(investir, vender_mais, melhorar, descontinuar, total_valor, total_margem, tipos, materiais):
    fig, ax = plt.subplots(figsize=(18, 14))
    fig.patch.set_facecolor('white')

    ax.set_xlim(0, 10)
    ax.set_ylim(0, 14)
    ax.axis('off')

    ax.text(5, 13.5, 'PLANO DE ACAO - RESUMO EXECUTIVO', ha='center', fontsize=20, fontweight='bold', color=PRETO)
    ax.text(5, 13.0, 'Recomendacoes estrategicas para o portfolio de lentes', ha='center', fontsize=12, color=CINZA)

    invest_valor = sum(f[1]["valor"] for f in investir)
    invest_margem = sum(f[1]["margem"] for f in investir)
    ax.add_patch(plt.Rectangle((0.3, 11.2), 9.4, 1.6, facecolor=VERDE_CLARO, alpha=0.3, edgecolor=VERDE, linewidth=3))
    ax.text(0.5, 12.5, 'ACAO 1: INVISTA NESSE PRODUTOS', fontsize=14, fontweight='bold', color=VERDE)
    ax.text(0.5, 12.0, f'{len(investir)} produtos de ALTA MARGEM e ALTO VOLUME', fontsize=11, color=CINZA)
    ax.text(0.5, 11.5, f'Faturamento: R$ {invest_valor:,.0f} | Margem: R$ {invest_margem:,.0f} ({invest_margem/invest_valor*100:.1f}%)', fontsize=11, fontweight='bold', color=VERDE)
    ax.text(0.5, 11.0, f'Exemplos: {formatar_nome(investir[0][0], 40)}, {formatar_nome(investir[1][0], 40)}', fontsize=10, color=PRETO)

    vender_valor = sum(f[1]["valor"] for f in vender_mais)
    ax.add_patch(plt.Rectangle((0.3, 9.4), 9.4, 1.6, facecolor=AZUL_CLARO, alpha=0.3, edgecolor=AZUL, linewidth=3))
    ax.text(0.5, 10.7, 'ACAO 2: VENDA MAIS DESTES', fontsize=14, fontweight='bold', color=AZUL)
    ax.text(0.5, 10.2, f'{len(vender_mais)} produtos com POTENCIAL DE CRESCIMENTO', fontsize=11, color=CINZA)
    ax.text(0.5, 9.7, f'Faturamento: R$ {vender_valor:,.0f}', fontsize=11, fontweight='bold', color=AZUL)
    ax.text(0.5, 9.2, f'Exemplos: {formatar_nome(vender_mais[0][0], 40)}, {formatar_nome(vender_mais[1][0], 40)}', fontsize=10, color=PRETO)

    melhor_perda = abs(sum(f[1]["margem"] for f in melhorar if f[1]["margem"] < 0))
    ax.add_patch(plt.Rectangle((0.3, 7.6), 9.4, 1.6, facecolor=AMARELO_CLARO, alpha=0.3, edgecolor=AMARELO, linewidth=3))
    ax.text(0.5, 8.9, 'ACAO 3: PRECISA MELHORAR - REVISAR CUSTOS', fontsize=14, fontweight='bold', color='#B7950B')
    ax.text(0.5, 8.4, f'{len(melhorar)} produtos com margem BAIXA ou ZERO', fontsize=11, color=CINZA)
    ax.text(0.5, 7.9, f'Perda atual: R$ {melhor_perda:,.0f}', fontsize=11, fontweight='bold', color='#B7950B')
    negs = [(f, d, s) for f, d, s in melhorar if d["margem"] < 0][:2]
    if negs:
        ax.text(0.5, 7.4, f'Pior: {formatar_nome(negs[0][0], 50)}', fontsize=9, color=VERMELHO)

    desc_valor = sum(f[1]["valor"] for f in descontinuar)
    desc_perda = abs(sum(f[1]["margem"] for f in descontinuar))
    ax.add_patch(plt.Rectangle((0.3, 5.8), 9.4, 1.6, facecolor=VERMELHO_CLARO, alpha=0.3, edgecolor=VERMELHO, linewidth=3))
    ax.text(0.5, 7.1, 'ACAO 4: DESCONTINUE OU SUBSTITUA', fontsize=14, fontweight='bold', color=VERMELHO)
    ax.text(0.5, 6.6, f'{len(descontinuar)} produtos com PESSIMA performance', fontsize=11, color=CINZA)
    ax.text(0.5, 6.1, f'Faturamento: R$ {desc_valor:,.0f} | Perda: R$ {desc_perda:,.0f}', fontsize=11, fontweight='bold', color=VERMELHO)
    ax.text(0.5, 5.6, f'Exemplos: {formatar_nome(descontinuar[0][0], 40)}, {formatar_nome(descontinuar[1][0], 40)}', fontsize=9, color=PRETO)

    ax.add_patch(plt.Rectangle((0.3, 4.0), 4.5, 1.5, facecolor=CINZA_CLARO, alpha=0.5, edgecolor=CINZA, linewidth=2))
    ax.text(0.5, 5.2, 'RESUMO FINANCEIRO', fontsize=12, fontweight='bold', color=PRETO)
    ax.text(0.5, 4.7, f'Faturamento Total: R$ {total_valor:,.0f}', fontsize=11, color=PRETO)
    ax.text(0.5, 4.2, f'Margem Total: R$ {total_margem:,.0f} ({total_margem/total_valor*100:.1f}%)', fontsize=11, fontweight='bold', color=VERDE if total_margem > 0 else VERMELHO)

    top_tipo = sorted(tipos.items(), key=lambda x: x[1]["margem_pct"], reverse=True)[:2]
    ax.add_patch(plt.Rectangle((5.2, 4.0), 4.5, 1.5, facecolor=CINZA_CLARO, alpha=0.5, edgecolor=CINZA, linewidth=2))
    ax.text(5.4, 5.2, 'TOP POR TIPO', fontsize=12, fontweight='bold', color=PRETO)
    for i, (t, d) in enumerate(top_tipo):
        ax.text(5.4, 4.7 - i*0.4, f'{t}: {d["margem_pct"]:.1f}% (R$ {d["valor"]/1000:.0f}k)', fontsize=11, fontweight='bold', color=VERDE)

    top_mat = sorted(materiais.items(), key=lambda x: x[1]["margem_pct"], reverse=True)[:2]
    ax.add_patch(plt.Rectangle((0.3, 2.2), 4.5, 1.5, facecolor=CINZA_CLARO, alpha=0.5, edgecolor=CINZA, linewidth=2))
    ax.text(0.5, 3.4, 'TOP POR MATERIAL', fontsize=12, fontweight='bold', color=PRETO)
    for i, (m, d) in enumerate(top_mat):
        ax.text(0.5, 2.9 - i*0.4, f'{m}: {d["margem_pct"]:.1f}% (R$ {d["valor"]/1000:.0f}k)', fontsize=11, fontweight='bold', color=VERDE)

    pior_tipo = sorted(tipos.items(), key=lambda x: x[1]["margem_pct"])[:1]
    ax.add_patch(plt.Rectangle((5.2, 2.2), 4.5, 1.5, facecolor=CINZA_CLARO, alpha=0.5, edgecolor=CINZA, linewidth=2))
    ax.text(5.4, 3.4, 'CUIDADO', fontsize=12, fontweight='bold', color=VERMELHO)
    for i, (t, d) in enumerate(pior_tipo):
        ax.text(5.4, 2.9, f'{t}: {d["margem_pct"]:.1f}%', fontsize=11, fontweight='bold', color=VERMELHO)

    ax.text(5, 1.2, 'PRIORIDADES IMEDIATAS:', ha='center', fontsize=13, fontweight='bold', color=PRETO)
    ax.text(5, 0.8, f'1. Aumentar estoque dos {len(investir)} melhores | 2. Marketing para {len(vender_mais)} produtos | 3. Revisar custos dos {len(melhorar)} | 4. Descontinuar {len(descontinuar)}',
            ha='center', fontsize=10, color=CINZA, style='italic')

    plt.tight_layout()
    plt.savefig(f"{PASTA_GRAFICOS}/08_plano_acao.png", dpi=150, bbox_inches='tight', facecolor='white')
    plt.close()
    print("[OK] 08_plano_acao.png")

def criar_ranking(familias):
    ranking = sorted(familias.items(), key=lambda x: x[1]["margem"], reverse=True)

    fig, axes = plt.subplots(1, 2, figsize=(20, 12))
    fig.patch.set_facecolor('white')
    fig.suptitle('RANKING COMPLETO: QUEM GANHA E QUEM PERDE', fontsize=18, fontweight='bold', y=1.02)

    top_10 = ranking[:12]
    bottom_10 = ranking[-12:]

    nomes_top = [formatar_nome(f[0], 50) for f in top_10]
    margens_top = [f[1]["margem"] for f in top_10]
    valores_top = [f[1]["valor"] for f in top_10]

    y_pos = np.arange(len(nomes_top))
    axes[0].barh(y_pos, margens_top, color=VERDE, edgecolor='white', height=0.75)
    axes[0].set_yticks(y_pos)
    axes[0].set_yticklabels(nomes_top, fontsize=11)
    axes[0].invert_yaxis()
    axes[0].set_xlabel('Margem (R$)', fontsize=12, fontweight='bold')
    axes[0].set_title('TOP 12 - MAIORES MARGENS (GANHADORES)', fontsize=13, fontweight='bold', color=VERDE)
    for i, (m, v) in enumerate(zip(margens_top, valores_top)):
        axes[0].text(m + max(margens_top)*0.01, i, f'R$ {m:,.0f} (R$ {v/1000:.0f}k)', va='center', fontsize=10, fontweight='bold', color=VERDE)
    axes[0].axvline(x=0, color='black', linewidth=1)
    axes[0].spines['top'].set_visible(False)
    axes[0].spines['right'].set_visible(False)

    nomes_bottom = [formatar_nome(f[0], 50) for f in bottom_10]
    margens_bottom = [f[1]["margem"] for f in bottom_10]
    valores_bottom = [f[1]["valor"] for f in bottom_10]

    y_pos = np.arange(len(nomes_bottom))
    axes[1].barh(y_pos, margens_bottom, color=VERMELHO, edgecolor='white', height=0.75)
    axes[1].set_yticks(y_pos)
    axes[1].set_yticklabels(nomes_bottom, fontsize=11)
    axes[1].invert_yaxis()
    axes[1].set_xlabel('Margem (R$)', fontsize=12, fontweight='bold')
    axes[1].set_title('TOP 12 - MENORES MARGENS (PERDA)', fontsize=13, fontweight='bold', color=VERMELHO)
    max_abs_margem = max(abs(m) for m in margens_bottom)
    for i, (m, v) in enumerate(zip(margens_bottom, valores_bottom)):
        axes[1].text(m - max_abs_margem * 0.15, i, f'R$ {m:,.0f} (R$ {v/1000:.0f}k)', va='center', fontsize=10, fontweight='bold', color=VERMELHO)
    axes[1].axvline(x=0, color='black', linewidth=1)
    axes[1].spines['top'].set_visible(False)
    axes[1].spines['right'].set_visible(False)

    plt.tight_layout()
    plt.savefig(f"{PASTA_GRAFICOS}/09_ranking_ganhores_perdedores.png", dpi=150, bbox_inches='tight', facecolor='white')
    plt.close()
    print("[OK] 09_ranking_ganhores_perdedores.png")

def gerar_painel_decisao(dados):
    if not MATPLOTLIB_DISPONIVEL:
        print("[ERRO] matplotlib não disponível")
        return

    if not os.path.exists(PASTA_GRAFICOS):
        os.makedirs(PASTA_GRAFICOS)
        print(f"[INFO] Pasta '{PASTA_GRAFICOS}' criada")

    print("\n" + "=" * 60)
    print("GERANDO PAINEL DE DECISAO ESTRATEGICA")
    print("=" * 60)

    familias, tipos, materiais, total_valor, total_qtd, total_margem, media_margem, media_qtd = processar_analise(dados)

    investir, vender_mais, melhorar, descontinuar = classificar_produtos(familias, media_margem, media_qtd)

    print(f"\nCLASSIFICACAO:")
    print(f"   VERDE (Investir): {len(investir)}")
    print(f"   AZUL (Vender mais): {len(vender_mais)}")
    print(f"   AMARELO (Melhorar): {len(melhorar)}")
    print(f"   VERMELHO (Descontinuar): {len(descontinuar)}")

    criar_semaforo(investir, vender_mais, melhorar, descontinuar, total_valor, total_margem)
    criar_top_investir(investir)
    criar_vender_mais(vender_mais)
    criar_cuidado_margem(melhorar)
    criar_descontinuar(descontinuar)
    criar_matriz_decisao(familias, media_margem, media_qtd)
    criar_comparativo(tipos, materiais)
    criar_plano_acao(investir, vender_mais, melhorar, descontinuar, total_valor, total_margem, tipos, materiais)
    criar_ranking(familias)

    print("\n" + "=" * 60)
    print(f"TODOS OS GRAFICOS EXPORTADOS NA PASTA: {PASTA_GRAFICOS}/")
    print("=" * 60)

if __name__ == "__main__":
    dados = carregar_dados()
    gerar_painel_decisao(dados)
