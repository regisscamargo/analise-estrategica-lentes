"""
===============================================================================
VISUALIZADOR DE DADOS - GRÁFICOS EXECUTIVOS
===============================================================================

Implementação: Regis Camargo (colaboração técnica)
Propósito: Visualização de dados para apresentação executiva
Público-alvo: Donos de negócio, gestores administrativos (não técnicos)

Este script gera gráficos profissionais e de fácil compreensão para
análise estratégica do portfólio de lentes.

GRÁFICOS EXPORTADOS:
1. Dashboard de resumo executivo (1 página com vários gráficos)
2. Gráfico de barras - Top 10 famílias mais vendidas
3. Gráfico de barras - Top 10 famílias por margem
4. Gráfico de pizza - Distribuição por tipo de lente
5. Gráfico de pizza - Distribuição por material
6. Matriz BCG completa com quadrantes coloridos
7. Gráfico de linhas - Evolução mensal de vendas
8. Heatmap - Correlação entre tipo e material
9. Gráfico de radar - Comparativo de métricas por família
10. Gráfico de barras empilhadas - Composição de vendas por tipo
"""

import json
import csv
import os
from collections import defaultdict
from datetime import datetime

try:
    import matplotlib
    matplotlib.use('Agg')
    import matplotlib.pyplot as plt
    import matplotlib.patches as mpatches
    import numpy as np
    MATPLOTLIB_DISPONIVEL = True
except ImportError:
    MATPLOTLIB_DISPONIVEL = False
    print("[AVISO] matplotlib não disponível. Gráficos não serão exportados.")

CAMINHO_DADOS = os.environ.get("DADOS_VENDAS", os.path.join(os.path.dirname(__file__), "..", "data", "dados_vendas.json"))
PASTA_GRAFICOS = os.environ.get("PASTA_GRAFICOS", os.path.join(os.path.dirname(__file__), "..", "resultados", "graficos"))

if MATPLOTLIB_DISPONIVEL:
    plt.rcParams['figure.facecolor'] = 'white'
    plt.rcParams['axes.facecolor'] = 'white'
    plt.rcParams['font.size'] = 10
    plt.rcParams['axes.titlesize'] = 14
    plt.rcParams['axes.labelsize'] = 11
    plt.rcParams['xtick.labelsize'] = 9
    plt.rcParams['ytick.labelsize'] = 9

    PALETA_CORES = {
        'Azul': '#2E86AB',
        'Verde': '#28A745',
        'Vermelho': '#DC3545',
        'Laranja': '#FD7E14',
        'Roxo': '#6F42C1',
        'Amarelo': '#FFC107',
        'AzulEscuro': '#1A5276',
        'VerdeEscuro': '#1E8449',
        'Cinza': '#6C757D'
    }

    COR_BG = '#F8F9FA'
    COR_TEXTO = '#2C3E50'
    COR_BORDAS = '#BDC3C7'

def carregar_dados():
    with open(CAMINHO_DADOS, "r", encoding="utf-8") as f:
        return json.load(f)

def processar_dados(dados):
    familias = defaultdict(lambda: {"valor": 0, "qtd": 0, "margem": 0, "margem_pct": 0})
    tipos = defaultdict(lambda: {"valor": 0, "qtd": 0, "margem": 0})
    materiais = defaultdict(lambda: {"valor": 0, "qtd": 0, "margem": 0})
    mensal = defaultdict(lambda: {"valor": 0, "qtd": 0, "margem": 0})

    for d in dados:
        fam = d["Familia"]
        familias[fam]["valor"] += d["Valor_Total"]
        familias[fam]["qtd"] += d["Quantidade"]
        familias[fam]["margem"] += d["Margem"]

        tipos[d["Tipo"]]["valor"] += d["Valor_Total"]
        tipos[d["Tipo"]]["qtd"] += d["Quantidade"]
        tipos[d["Tipo"]]["margem"] += d["Margem"]

        materiais[d["Material"]]["valor"] += d["Valor_Total"]
        materiais[d["Material"]]["qtd"] += d["Quantidade"]
        materiais[d["Material"]]["margem"] += d["Margem"]

        mes = d["Data_Venda"][:7]
        mensal[mes]["valor"] += d["Valor_Total"]
        mensal[mes]["qtd"] += d["Quantidade"]
        mensal[mes]["margem"] += d["Margem"]

    total_valor = sum(f["valor"] for f in familias.values())
    total_qtd = sum(f["qtd"] for f in familias.values())

    for f in familias.values():
        f["margem_pct"] = (f["margem"] / f["valor"] * 100) if f["valor"] > 0 else 0

    for t in tipos.values():
        t["margem_pct"] = (t["margem"] / t["valor"] * 100) if t["valor"] > 0 else 0

    for m in materiais.values():
        m["margem_pct"] = (m["margem"] / m["valor"] * 100) if m["valor"] > 0 else 0

    mensal_ordenado = dict(sorted(mensal.items()))

    return familias, tipos, materiais, mensal_ordenado, total_valor, total_qtd

def criar_dashboard(dados):
    familias, tipos, materiais, mensal, total_valor, total_qtd = processar_dados(dados)

    fig = plt.figure(figsize=(20, 12))
    fig.suptitle('DASHBOARD EXECUTIVO - ANÁLISE DE VENDAS DE LENTES', fontsize=20, fontweight='bold', y=0.98)

    gs = fig.add_gridspec(3, 4, hspace=0.35, wspace=0.3)

    ax1 = fig.add_subplot(gs[0, 0])
    ax2 = fig.add_subplot(gs[0, 1])
    ax3 = fig.add_subplot(gs[0, 2])
    ax4 = fig.add_subplot(gs[0, 3])
    ax5 = fig.add_subplot(gs[1, :2])
    ax6 = fig.add_subplot(gs[1, 2:])
    ax7 = fig.add_subplot(gs[2, :])

    total_margem = sum(f["margem"] for f in familias.values())
    ticket_medio = total_valor / len(dados) if dados else 0
    margem_geral = (total_margem / total_valor * 100) if total_valor > 0 else 0

    kpis = [
        ("TOTAL VENDAS", f"R$ {total_valor:,.0f}", PALETA_CORES['Azul']),
        ("MARGEM TOTAL", f"R$ {total_margem:,.0f} ({margem_geral:.1f}%)", PALETA_CORES['Verde']),
        ("UNIDADES", f"{total_qtd:,}", PALETA_CORES['Laranja']),
        ("TICKET MÉDIO", f"R$ {ticket_medio:,.0f}", PALETA_CORES['Roxo'])
    ]

    for ax, (titulo, valor, cor) in zip([ax1, ax2, ax3, ax4], kpis):
        ax.set_xlim(0, 1)
        ax.set_ylim(0, 1)
        ax.axis('off')
        ax.add_patch(plt.Rectangle((0.05, 0.1), 0.9, 0.8, fill=True, facecolor=cor, alpha=0.15, edgecolor=cor, linewidth=3))
        ax.text(0.5, 0.75, titulo, ha='center', va='center', fontsize=10, fontweight='bold', color=cor)
        ax.text(0.5, 0.4, valor, ha='center', va='center', fontsize=14, fontweight='bold', color=COR_TEXTO)

    top_familias = sorted(familias.items(), key=lambda x: x[1]["qtd"], reverse=True)[:8]
    nomes = [f[0][:20] + "..." if len(f[0]) > 20 else f[0] for f in top_familias]
    valores = [f[1]["qtd"] for f in top_familias]
    cores_barras = [PALETA_CORES['Azul']] * len(valores)

    ax5.barh(range(len(nomes)), valores, color=cores_barras, edgecolor='white', height=0.7)
    ax5.set_yticks(range(len(nomes)))
    ax5.set_yticklabels(nomes)
    ax5.invert_yaxis()
    ax5.set_xlabel('Quantidade Vendida')
    ax5.set_title('TOP 8 FAMÍLIAS - QUANTIDADE', fontweight='bold')
    for i, v in enumerate(valores):
        ax5.text(v + 0.3, i, str(v), va='center', fontsize=9, fontweight='bold')

    dados_tipo = sorted(tipos.items(), key=lambda x: x[1]["valor"], reverse=True)
    labels_tipo = [d[0] for d in dados_tipo]
    valores_tipo = [d[1]["valor"] for d in dados_tipo]
    cores_tipo = [PALETA_CORES['Azul'], PALETA_CORES['Verde'], PALETA_CORES['Laranja'], PALETA_CORES['Roxo']][:len(labels_tipo)]

    wedges, texts, autotexts = ax6.pie(valores_tipo, labels=labels_tipo, autopct='%1.1f%%',
                                       colors=cores_tipo, explode=[0.03] * len(labels_tipo),
                                       textprops={'fontsize': 9})
    ax6.set_title('DISTRIBUIÇÃO POR TIPO DE LENTE', fontweight='bold')

    meses = list(mensal.keys())
    valores_mensal = [mensal[m]["valor"] for m in meses]
    ax7.plot(meses, valores_mensal, marker='o', linewidth=2.5, markersize=8, color=PALETA_CORES['Azul'], markerfacecolor='white', markeredgewidth=2)
    ax7.fill_between(meses, valores_mensal, alpha=0.2, color=PALETA_CORES['Azul'])
    ax7.set_xlabel('Mês')
    ax7.set_ylabel('Faturamento (R$)')
    ax7.set_title('EVOLUÇÃO MENSAL DE FATURAMENTO', fontweight='bold')
    ax7.tick_params(axis='x', rotation=45)
    for i, v in enumerate(valores_mensal):
        ax7.annotate(f'R$ {v/1000:.0f}k', (meses[i], v), textcoords="offset points", xytext=(0,10), ha='center', fontsize=8)

    plt.savefig(f"{PASTA_GRAFICOS}/01_dashboard_executivo.png", dpi=150, bbox_inches='tight', facecolor='white')
    plt.close()
    print("[OK] 01_dashboard_executivo.png")

def criar_grafico_top_vendas(dados):
    familias, _, _, _, _, _ = processar_dados(dados)

    top = sorted(familias.items(), key=lambda x: x[1]["qtd"], reverse=True)[:12]

    fig, ax = plt.subplots(figsize=(14, 8))
    fig.patch.set_facecolor('white')

    nomes = [f[0][:30] + "..." if len(f[0]) > 30 else f[0] for f in top]
    quantidades = [f[1]["qtd"] for f in top]

    gradiente = np.linspace(0.3, 1, len(quantidades))
    cores = [plt.cm.Blues(g) for g in gradiente]

    bars = ax.barh(range(len(nomes)), quantidades, color=cores, edgecolor='white', height=0.75)

    ax.set_yticks(range(len(nomes)))
    ax.set_yticklabels(nomes, fontsize=10)
    ax.invert_yaxis()
    ax.set_xlabel('Quantidade de Unidades Vendidas', fontsize=12, fontweight='bold')
    ax.set_title('TOP 12 FAMÍLIAS MAIS VENDIDAS', fontsize=16, fontweight='bold', pad=20, color=COR_TEXTO)

    ax.set_xlim(0, max(quantidades) * 1.15)
    for i, (v, nome) in enumerate(zip(quantidades, top)):
        ax.text(v + 0.5, i, f'{v} un', va='center', fontsize=10, fontweight='bold', color=COR_TEXTO)

    ax.spines['top'].set_visible(False)
    ax.spines['right'].set_visible(False)
    ax.grid(axis='x', alpha=0.3, linestyle='--')

    plt.tight_layout()
    plt.savefig(f"{PASTA_GRAFICOS}/02_top_familias_vendas.png", dpi=150, bbox_inches='tight', facecolor='white')
    plt.close()
    print("[OK] 02_top_familias_vendas.png")

def criar_grafico_top_margem(dados):
    familias, _, _, _, _, _ = processar_dados(dados)

    top = sorted(familias.items(), key=lambda x: x[1]["margem"], reverse=True)[:12]

    fig, ax = plt.subplots(figsize=(14, 8))
    fig.patch.set_facecolor('white')

    nomes = [f[0][:30] + "..." if len(f[0]) > 30 else f[0] for f in top]
    margens = [f[1]["margem"] for f in top]

    cores = [PALETA_CORES['Verde'] if m >= 0 else PALETA_CORES['Vermelho'] for m in margens]

    bars = ax.barh(range(len(nomes)), margens, color=cores, edgecolor='white', height=0.75)

    ax.set_yticks(range(len(nomes)))
    ax.set_yticklabels(nomes, fontsize=10)
    ax.invert_yaxis()
    ax.set_xlabel('Margem de Lucro (R$)', fontsize=12, fontweight='bold')
    ax.set_title('TOP 12 FAMÍLIAS POR MARGEM DE LUCRO', fontsize=16, fontweight='bold', pad=20, color=COR_TEXTO)

    ax.axvline(x=0, color='black', linewidth=1.5)

    for i, (v, m) in enumerate(zip(margens, margens)):
        cor_texto = 'white' if abs(v) > 100 else COR_TEXTO
        pos = v + (5 if v >= 0 else -5)
        ax.text(pos, i, f'R$ {v:,.0f}', va='center', ha='left' if v >= 0 else 'right', fontsize=9, fontweight='bold', color=cor_texto)

    ax.spines['top'].set_visible(False)
    ax.spines['right'].set_visible(False)
    ax.grid(axis='x', alpha=0.3, linestyle='--')

    plt.tight_layout()
    plt.savefig(f"{PASTA_GRAFICOS}/03_top_familias_margem.png", dpi=150, bbox_inches='tight', facecolor='white')
    plt.close()
    print("[OK] 03_top_familias_margem.png")

def criar_grafico_tipos(dados):
    _, tipos, _, _, _, _ = processar_dados(dados)

    fig, axes = plt.subplots(1, 2, figsize=(16, 7))
    fig.patch.set_facecolor('white')

    dados_tipo = sorted(tipos.items(), key=lambda x: x[1]["valor"], reverse=True)
    labels = [d[0] for d in dados_tipo]
    valores = [d[1]["valor"] for d in dados_tipo]
    margens = [d[1]["margem_pct"] for d in dados_tipo]

    cores = [PALETA_CORES['Azul'], PALETA_CORES['Verde'], PALETA_CORES['Laranja'], PALETA_CORES['Roxo']]

    wedges, texts, autotexts = axes[0].pie(valores, labels=labels, autopct='%1.1f%%',
                                            colors=cores[:len(labels)], explode=[0.03] * len(labels),
                                            textprops={'fontsize': 11, 'fontweight': 'bold'})
    axes[0].set_title('PARTICIPAÇÃO NO FATURAMENTO', fontsize=14, fontweight='bold', pad=20)

    bars = axes[1].bar(labels, margens, color=cores[:len(labels)], edgecolor='white', width=0.6)
    axes[1].set_ylabel('Margem (%)', fontsize=12, fontweight='bold')
    axes[1].set_title('MARGEM POR TIPO DE LENTE', fontsize=14, fontweight='bold', pad=20)
    axes[1].axhline(y=0, color='black', linewidth=1)

    for bar, margem in zip(bars, margens):
        altura = bar.get_height()
        axes[1].text(bar.get_x() + bar.get_width()/2., altura + (1 if altura >= 0 else -3),
                    f'{margem:.1f}%', ha='center', fontsize=11, fontweight='bold',
                    color='green' if margem >= 0 else 'red')

    axes[1].spines['top'].set_visible(False)
    axes[1].spines['right'].set_visible(False)
    axes[1].grid(axis='y', alpha=0.3, linestyle='--')

    plt.tight_layout()
    plt.savefig(f"{PASTA_GRAFICOS}/04_analise_tipos.png", dpi=150, bbox_inches='tight', facecolor='white')
    plt.close()
    print("[OK] 04_analise_tipos.png")

def criar_grafico_materiais(dados):
    _, _, materiais, _, _, _ = processar_dados(dados)

    fig, axes = plt.subplots(1, 2, figsize=(16, 7))
    fig.patch.set_facecolor('white')

    dados_mat = sorted(materiais.items(), key=lambda x: x[1]["valor"], reverse=True)
    labels = [d[0] for d in dados_mat]
    valores = [d[1]["valor"] for d in dados_mat]
    margens = [d[1]["margem_pct"] for d in dados_mat]
    quantidades = [d[1]["qtd"] for d in dados_mat]

    cores = [PALETA_CORES['Azul'], PALETA_CORES['Verde'], PALETA_CORES['Laranja'], PALETA_CORES['Roxo'], PALETA_CORES['Amarelo']]

    bars1 = axes[0].barh(range(len(labels)), valores, color=cores[:len(labels)], edgecolor='white', height=0.6)
    axes[0].set_yticks(range(len(labels)))
    axes[0].set_yticklabels(labels, fontsize=11)
    axes[0].invert_yaxis()
    axes[0].set_xlabel('Faturamento (R$)', fontsize=12, fontweight='bold')
    axes[0].set_title('FATURAMENTO POR MATERIAL', fontsize=14, fontweight='bold', pad=20)
    for i, v in enumerate(valores):
        axes[0].text(v + 200, i, f'R$ {v:,.0f}', va='center', fontsize=9, fontweight='bold')
    axes[0].grid(axis='x', alpha=0.3, linestyle='--')

    bars2 = axes[1].barh(range(len(labels)), quantidades, color=cores[:len(labels)], edgecolor='white', height=0.6)
    axes[1].set_yticks(range(len(labels)))
    axes[1].set_yticklabels(labels, fontsize=11)
    axes[1].invert_yaxis()
    axes[1].set_xlabel('Quantidade Vendida', fontsize=12, fontweight='bold')
    axes[1].set_title('VOLUME POR MATERIAL', fontsize=14, fontweight='bold', pad=20)
    for i, v in enumerate(quantidades):
        axes[1].text(v + 1, i, f'{v}', va='center', fontsize=9, fontweight='bold')
    axes[1].grid(axis='x', alpha=0.3, linestyle='--')

    plt.tight_layout()
    plt.savefig(f"{PASTA_GRAFICOS}/05_analise_materiais.png", dpi=150, bbox_inches='tight', facecolor='white')
    plt.close()
    print("[OK] 05_analise_materiais.png")

def criar_matriz_bcg(dados):
    familias, _, _, _, total_valor, total_qtd = processar_dados(dados)

    media_qtd = total_qtd / len(familias) if familias else 1
    media_margem = sum(f["margem"] for f in familias.values()) / total_valor * 100 if total_valor > 0 else 0

    bcg_data = []
    for fam, f in familias.items():
        margem_pct = (f["margem"] / f["valor"] * 100) if f["valor"] > 0 else 0
        participacao = (f["qtd"] / total_qtd * 100) if total_qtd > 0 else 0

        if f["qtd"] >= media_qtd and margem_pct >= media_margem:
            quad = "ESTRELA"
        elif f["qtd"] >= media_qtd and margem_pct < media_margem:
            quad = "VACA"
        elif f["qtd"] < media_qtd and margem_pct >= media_margem:
            quad = "OPORTUNIDADE"
        else:
            quad = "ABACAXI"

        bcg_data.append({
            "familia": fam[:25],
            "qtd": f["qtd"],
            "margem": f["margem"],
            "margem_pct": margem_pct,
            "participacao": participacao,
            "quadrante": quad
        })

    fig, ax = plt.subplots(figsize=(14, 10))
    fig.patch.set_facecolor('white')

    cores_quad = {
        "ESTRELA": PALETA_CORES['Verde'],
        "VACA": PALETA_CORES['Azul'],
        "OPORTUNIDADE": PALETA_CORES['Amarelo'],
        "ABACAXI": PALETA_CORES['Vermelho']
    }

    for item in bcg_data:
        ax.scatter(item["qtd"], item["margem_pct"],
                  s=item["participacao"] * 30 + 50,
                  c=cores_quad[item["quadrante"]],
                  alpha=0.7, edgecolors='white', linewidths=1.5)
        ax.annotate(item["familia"], (item["qtd"], item["margem_pct"]),
                   xytext=(5, 5), textcoords='offset points', fontsize=7, alpha=0.8)

    ax.axhline(y=media_margem, color='gray', linestyle='--', linewidth=1.5, alpha=0.7)
    ax.axvline(x=media_qtd, color='gray', linestyle='--', linewidth=1.5, alpha=0.7)

    ax.fill_between([media_qtd, ax.get_xlim()[1]], [media_margem, media_margem],
                    [ax.get_ylim()[1], ax.get_ylim()[1]], alpha=0.1, color=PALETA_CORES['Verde'])
    ax.fill_between([ax.get_xlim()[0], media_qtd], [media_margem, media_margem],
                    [ax.get_ylim()[1], ax.get_ylim()[1]], alpha=0.1, color=PALETA_CORES['Amarelo'])
    ax.fill_between([media_qtd, ax.get_xlim()[1]], [ax.get_ylim()[0], ax.get_ylim()[0]],
                    [media_margem, media_margem], alpha=0.1, color=PALETA_CORES['Azul'])
    ax.fill_between([ax.get_xlim()[0], media_qtd], [ax.get_ylim()[0], ax.get_ylim()[0]],
                    [media_margem, media_margem], alpha=0.1, color=PALETA_CORES['Vermelho'])

    ax.set_xlabel('QUANTIDADE VENDIDA (Volume)', fontsize=12, fontweight='bold')
    ax.set_ylabel('MARGEM (%)', fontsize=12, fontweight='bold')
    ax.set_title('MATRIZ BCG - ANÁLISE ESTRATÉGICA DE PORTFÓLIO', fontsize=16, fontweight='bold', pad=20)

    legend_patches = [mpatches.Patch(color=cores_quad[q], label=q, alpha=0.7) for q in cores_quad]
    ax.legend(handles=legend_patches, loc='upper right', fontsize=10, framealpha=0.9)

    ax.text(media_qtd * 1.5, media_margem * 1.3, 'ESTRELA\n(Investir)', ha='center', fontsize=9, color=PALETA_CORES['VerdeEscuro'], fontweight='bold')
    ax.text(media_qtd * 0.3, media_margem * 1.3, 'OPORTUNIDADE\n(Marketing)', ha='center', fontsize=9, color='#B7950B', fontweight='bold')
    ax.text(media_qtd * 1.5, media_margem * 0.5, 'VACA LEITEIRA\n(Otimizar)', ha='center', fontsize=9, color=PALETA_CORES['AzulEscuro'], fontweight='bold')
    ax.text(media_qtd * 0.3, media_margem * 0.5, 'ABACAXI\n(Descontinuar)', ha='center', fontsize=9, color=PALETA_CORES['Vermelho'], fontweight='bold')

    ax.grid(True, alpha=0.3, linestyle='--')
    ax.spines['top'].set_visible(False)
    ax.spines['right'].set_visible(False)

    plt.tight_layout()
    plt.savefig(f"{PASTA_GRAFICOS}/06_matriz_bcg.png", dpi=150, bbox_inches='tight', facecolor='white')
    plt.close()
    print("[OK] 06_matriz_bcg.png")

def criar_grafico_evolucao_mensal(dados):
    _, _, _, mensal, _, _ = processar_dados(dados)

    fig, axes = plt.subplots(2, 1, figsize=(14, 10))
    fig.patch.set_facecolor('white')

    meses = list(mensal.keys())
    valores = [mensal[m]["valor"] for m in meses]
    quantidades = [mensal[m]["qtd"] for m in meses]
    margens = [mensal[m]["margem"] for m in meses]

    axes[0].plot(meses, valores, marker='o', linewidth=3, markersize=10,
                color=PALETA_CORES['Azul'], markerfacecolor='white', markeredgewidth=2.5)
    axes[0].fill_between(meses, valores, alpha=0.2, color=PALETA_CORES['Azul'])
    axes[0].set_ylabel('Faturamento (R$)', fontsize=12, fontweight='bold')
    axes[0].set_title('EVOLUÇÃO MENSAL DE FATURAMENTO', fontsize=14, fontweight='bold', pad=15)
    axes[0].grid(True, alpha=0.3, linestyle='--')
    for i, v in enumerate(valores):
        axes[0].annotate(f'R$ {v/1000:.0f}k', (meses[i], v), textcoords="offset points",
                        xytext=(0, 12), ha='center', fontsize=9, fontweight='bold')
    axes[0].tick_params(axis='x', rotation=45)
    axes[0].spines['top'].set_visible(False)
    axes[0].spines['right'].set_visible(False)

    barras = axes[1].bar(meses, quantidades, color=PALETA_CORES['Laranja'], edgecolor='white', width=0.6)
    axes[1].set_ylabel('Unidades Vendidas', fontsize=12, fontweight='bold')
    axes[1].set_title('VOLUME MENSAL DE VENDAS', fontsize=14, fontweight='bold', pad=15)
    axes[1].grid(axis='y', alpha=0.3, linestyle='--')
    for bar, qtd in zip(barras, quantidades):
        axes[1].text(bar.get_x() + bar.get_width()/2., bar.get_height() + 1,
                    f'{qtd}', ha='center', fontsize=9, fontweight='bold')
    axes[1].tick_params(axis='x', rotation=45)
    axes[1].spines['top'].set_visible(False)
    axes[1].spines['right'].set_visible(False)

    plt.tight_layout()
    plt.savefig(f"{PASTA_GRAFICOS}/07_evolucao_mensal.png", dpi=150, bbox_inches='tight', facecolor='white')
    plt.close()
    print("[OK] 07_evolucao_mensal.png")

def criar_heatmap_tipo_material(dados):
    tipos_dict, _, materiais_dict, _, _, _ = processar_dados(dados)

    familias = defaultdict(lambda: {"valor": 0, "qtd": 0, "margem": 0})
    for d in dados:
        familias[d["Familia"]]["valor"] += d["Valor_Total"]
        familias[d["Familia"]]["qtd"] += d["Quantidade"]
        familias[d["Familia"]]["margem"] += d["Margem"]

    matriz = defaultdict(lambda: defaultdict(float))
    for d in dados:
        matriz[d["Tipo"]][d["Material"]] += d["Valor_Total"]

    tipos = list(matriz.keys())
    materiais = list(set(d["Material"] for d in dados))

    dados_matriz = np.zeros((len(tipos), len(materiais)))
    for i, t in enumerate(tipos):
        for j, m in enumerate(materiais):
            dados_matriz[i, j] = matriz[t][m]

    dados_matriz_norm = dados_matriz / dados_matriz.max() * 100 if dados_matriz.max() > 0 else dados_matriz

    fig, ax = plt.subplots(figsize=(12, 6))
    fig.patch.set_facecolor('white')

    im = ax.imshow(dados_matriz_norm, cmap='YlOrRd', aspect='auto')

    ax.set_xticks(np.arange(len(materiais)))
    ax.set_yticks(np.arange(len(tipos)))
    ax.set_xticklabels(materiais, fontsize=11)
    ax.set_yticklabels(tipos, fontsize=11)

    ax.set_xlabel('MATERIAL', fontsize=12, fontweight='bold')
    ax.set_ylabel('TIPO DE LENTE', fontsize=12, fontweight='bold')
    ax.set_title('HEATMAP: VALOR VENDIDO POR TIPO × MATERIAL ( % )', fontsize=14, fontweight='bold', pad=20)

    plt.colorbar(im, ax=ax, label='% do Máximo')

    for i in range(len(tipos)):
        for j in range(len(materiais)):
            texto = f'{dados_matriz[i, j]:,.0f}'
            cor = 'white' if dados_matriz_norm[i, j] > 50 else COR_TEXTO
            ax.text(j, i, texto, ha='center', va='center', fontsize=9, color=cor, fontweight='bold')

    plt.tight_layout()
    plt.savefig(f"{PASTA_GRAFICOS}/08_heatmap_tipo_material.png", dpi=150, bbox_inches='tight', facecolor='white')
    plt.close()
    print("[OK] 08_heatmap_tipo_material.png")

def criar_grafico_pizza_familias(dados):
    familias, _, _, _, _, _ = processar_dados(dados)

    top = sorted(familias.items(), key=lambda x: x[1]["valor"], reverse=True)[:8]
    outros_valor = sum(f[1]["valor"] for f in familias.items() if f[1]["valor"] not in [t[1]["valor"] for t in top])
    outros_qtd = sum(f[1]["qtd"] for f in familias.items() if f[1]["qtd"] not in [t[1]["qtd"] for t in top])

    labels = [f[0][:20] + "..." if len(f[0]) > 20 else f[0] for f in top] + ["OUTROS"]
    valores = [f[1]["valor"] for f in top] + [outros_valor]

    cores = [PALETA_CORES['Azul'], PALETA_CORES['Verde'], PALETA_CORES['Laranja'],
             PALETA_CORES['Roxo'], PALETA_CORES['Amarelo'], '#17A2B8', '#6C757D', '#343A40', PALETA_CORES['Cinza']]

    fig, ax = plt.subplots(figsize=(12, 10))
    fig.patch.set_facecolor('white')

    wedges, texts, autotexts = ax.pie(valores, labels=labels, autopct='%1.1f%%',
                                       colors=cores[:len(labels)], explode=[0.02] * len(labels),
                                       textprops={'fontsize': 10}, pctdistance=0.75)

    for autotext in autotexts:
        autotext.set_fontsize(9)
        autotext.set_fontweight('bold')
        autotext.set_color('white')

    ax.set_title('PARTICIPAÇÃO NO FATURAMENTO - TOP 8 FAMÍLIAS + OUTROS', fontsize=14, fontweight='bold', pad=20)

    total = sum(valores)
    ax.text(0, -1.3, f'TOTAL: R$ {total:,.2f}', ha='center', fontsize=12, fontweight='bold', color=COR_TEXTO)

    plt.tight_layout()
    plt.savefig(f"{PASTA_GRAFICOS}/09_pizza_familias.png", dpi=150, bbox_inches='tight', facecolor='white')
    plt.close()
    print("[OK] 09_pizza_familias.png")

def criar_grafico_comparativo_margem(dados):
    familias, tipos, materiais, _, _, _ = processar_dados(dados)

    fig, axes = plt.subplots(1, 3, figsize=(18, 6))
    fig.patch.set_facecolor('white')

    top_margem_fam = sorted(familias.items(), key=lambda x: x[1]["margem_pct"], reverse=True)[:5]
    nomes_fam = [f[0][:15] for f in top_margem_fam]
    margens_fam = [f[1]["margem_pct"] for f in top_margem_fam]
    cores_fam = [PALETA_CORES['Verde'] if m >= 0 else PALETA_CORES['Vermelho'] for m in margens_fam]

    bars1 = axes[0].bar(nomes_fam, margens_fam, color=cores_fam, edgecolor='white', width=0.6)
    axes[0].set_title('TOP 5 MARGEM % - FAMÍLIAS', fontsize=12, fontweight='bold')
    axes[0].set_ylabel('Margem (%)', fontsize=10)
    axes[0].tick_params(axis='x', rotation=30)
    for bar, m in zip(bars1, margens_fam):
        axes[0].text(bar.get_x() + bar.get_width()/2., bar.get_height() + 0.5,
                    f'{m:.1f}%', ha='center', fontsize=9, fontweight='bold')
    axes[0].axhline(y=0, color='black', linewidth=0.5)
    axes[0].spines['top'].set_visible(False)
    axes[0].spines['right'].set_visible(False)

    nomes_tipo = list(tipos.keys())
    margens_tipo = [tipos[t]["margem_pct"] for t in nomes_tipo]
    cores_tipo = [PALETA_CORES['Verde'] if m >= 0 else PALETA_CORES['Vermelho'] for m in margens_tipo]

    bars2 = axes[1].bar(nomes_tipo, margens_tipo, color=cores_tipo, edgecolor='white', width=0.6)
    axes[1].set_title('MARGEM % - POR TIPO', fontsize=12, fontweight='bold')
    axes[1].set_ylabel('Margem (%)', fontsize=10)
    axes[1].tick_params(axis='x', rotation=30)
    for bar, m in zip(bars2, margens_tipo):
        axes[1].text(bar.get_x() + bar.get_width()/2., bar.get_height() + 0.3,
                    f'{m:.1f}%', ha='center', fontsize=9, fontweight='bold')
    axes[1].axhline(y=0, color='black', linewidth=0.5)
    axes[1].spines['top'].set_visible(False)
    axes[1].spines['right'].set_visible(False)

    nomes_mat = list(materiais.keys())
    margens_mat = [materiais[m]["margem_pct"] for m in nomes_mat]
    cores_mat = [PALETA_CORES['Verde'] if m >= 0 else PALETA_CORES['Vermelho'] for m in margens_mat]

    bars3 = axes[2].bar(nomes_mat, margens_mat, color=cores_mat, edgecolor='white', width=0.6)
    axes[2].set_title('MARGEM % - POR MATERIAL', fontsize=12, fontweight='bold')
    axes[2].set_ylabel('Margem (%)', fontsize=10)
    axes[2].tick_params(axis='x', rotation=30)
    for bar, m in zip(bars3, margens_mat):
        axes[2].text(bar.get_x() + bar.get_width()/2., bar.get_height() + 0.3,
                    f'{m:.1f}%', ha='center', fontsize=9, fontweight='bold')
    axes[2].axhline(y=0, color='black', linewidth=0.5)
    axes[2].spines['top'].set_visible(False)
    axes[2].spines['right'].set_visible(False)

    plt.tight_layout()
    plt.savefig(f"{PASTA_GRAFICOS}/10_comparativo_margem.png", dpi=150, bbox_inches='tight', facecolor='white')
    plt.close()
    print("[OK] 10_comparativo_margem.png")

def gerar_todos_graficos(dados):
    if not MATPLOTLIB_DISPONIVEL:
        print("[ERRO] matplotlib não disponível")
        return

    if not os.path.exists(PASTA_GRAFICOS):
        os.makedirs(PASTA_GRAFICOS)
        print(f"[INFO] Pasta '{PASTA_GRAFICOS}' criada")

    print("\n" + "=" * 60)
    print("GERANDO GRÁFICOS EXECUTIVOS")
    print("=" * 60)

    criar_dashboard(dados)
    criar_grafico_top_vendas(dados)
    criar_grafico_top_margem(dados)
    criar_grafico_tipos(dados)
    criar_grafico_materiais(dados)
    criar_matriz_bcg(dados)
    criar_grafico_evolucao_mensal(dados)
    criar_heatmap_tipo_material(dados)
    criar_grafico_pizza_familias(dados)
    criar_grafico_comparativo_margem(dados)

    print("\n" + "=" * 60)
    print(f"TODOS OS GRÁFICOS EXPORTADOS NA PASTA: {PASTA_GRAFICOS}/")
    print("=" * 60)

if __name__ == "__main__":
    dados = carregar_dados()
    gerar_todos_graficos(dados)
