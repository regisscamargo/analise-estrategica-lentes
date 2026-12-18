"""
===============================================================================
ANÁLISE COMPLETA DE ATRIBUTOS
===============================================================================

Implementação: Regis Camargo (colaboração técnica)
Propósito: Análise multidimensional de atributos de lentes
           para apoio técnico a pesquisa de mestrado

Este script gera:
1. Análise de combinações de atributos (Tipo x Material x Revestimento)
2. Matriz BCG por atributos
3. Análise Pareto (ABC)
4. Heatmaps de correlação
5. Rankings por atributo
6. Recomendações por combinação
"""

import json
import os
from collections import defaultdict
from itertools import combinations

try:
    import matplotlib
    matplotlib.use('Agg')
    import matplotlib.pyplot as plt
    import matplotlib.patches as mpatches
    import numpy as np
    MATPLOTLIB_DISPONIVEL = True
except ImportError:
    MATPLOTLIB_DISPONIVEL = False
    print("[AVISO] matplotlib não disponivel.")

CAMINHO_DADOS = os.environ.get("DADOS_VENDAS", os.path.join(os.path.dirname(__file__), "..", "data", "dados_vendas.json"))
PASTA_SAIDA = os.environ.get("PASTA_SAIDA", os.path.join(os.path.dirname(__file__), "..", "resultados", "analise_atributos"))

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

def processar_por_atributos(dados):
    por_tipo = defaultdict(lambda: {"valor": 0, "qtd": 0, "margem": 0, "vendas": 0})
    por_material = defaultdict(lambda: {"valor": 0, "qtd": 0, "margem": 0, "vendas": 0})
    por_revestimento = defaultdict(lambda: {"valor": 0, "qtd": 0, "margem": 0, "vendas": 0})
    por_indice = defaultdict(lambda: {"valor": 0, "qtd": 0, "margem": 0, "vendas": 0})

    por_tipo_material = defaultdict(lambda: {"valor": 0, "qtd": 0, "margem": 0})
    por_tipo_revest = defaultdict(lambda: {"valor": 0, "qtd": 0, "margem": 0})
    por_mat_rev = defaultdict(lambda: {"valor": 0, "qtd": 0, "margem": 0})
    por_tipo_material_revest = defaultdict(lambda: {"valor": 0, "qtd": 0, "margem": 0})

    por_familia = defaultdict(lambda: {"valor": 0, "qtd": 0, "margem": 0})

    for d in dados:
        tipo = d["Tipo"]
        material = d["Material"]
        revest = d["Revestimento"]
        indice = d["Indice"]
        familia = d["Familia"]

        por_tipo[tipo]["valor"] += d["Valor_Total"]
        por_tipo[tipo]["qtd"] += d["Quantidade"]
        por_tipo[tipo]["margem"] += d["Margem"]
        por_tipo[tipo]["vendas"] += 1

        por_material[material]["valor"] += d["Valor_Total"]
        por_material[material]["qtd"] += d["Quantidade"]
        por_material[material]["margem"] += d["Margem"]
        por_material[material]["vendas"] += 1

        por_revestimento[revest]["valor"] += d["Valor_Total"]
        por_revestimento[revest]["qtd"] += d["Quantidade"]
        por_revestimento[revest]["margem"] += d["Margem"]
        por_revestimento[revest]["vendas"] += 1

        por_indice[indice]["valor"] += d["Valor_Total"]
        por_indice[indice]["qtd"] += d["Quantidade"]
        por_indice[indice]["margem"] += d["Margem"]
        por_indice[indice]["vendas"] += 1

        por_tipo_material[(tipo, material)]["valor"] += d["Valor_Total"]
        por_tipo_material[(tipo, material)]["qtd"] += d["Quantidade"]
        por_tipo_material[(tipo, material)]["margem"] += d["Margem"]

        por_tipo_revest[(tipo, revest)]["valor"] += d["Valor_Total"]
        por_tipo_revest[(tipo, revest)]["qtd"] += d["Quantidade"]
        por_tipo_revest[(tipo, revest)]["margem"] += d["Margem"]

        por_mat_rev[(material, revest)]["valor"] += d["Valor_Total"]
        por_mat_rev[(material, revest)]["qtd"] += d["Quantidade"]
        por_mat_rev[(material, revest)]["margem"] += d["Margem"]

        por_tipo_material_revest[(tipo, material, revest)]["valor"] += d["Valor_Total"]
        por_tipo_material_revest[(tipo, material, revest)]["qtd"] += d["Quantidade"]
        por_tipo_material_revest[(tipo, material, revest)]["margem"] += d["Margem"]

        por_familia[familia]["valor"] += d["Valor_Total"]
        por_familia[familia]["qtd"] += d["Quantidade"]
        por_familia[familia]["margem"] += d["Margem"]

    total_valor = sum(d["Valor_Total"] for d in dados)
    total_qtd = sum(d["Quantidade"] for d in dados)
    total_margem = sum(d["Margem"] for d in dados)

    for attrs in [por_tipo, por_material, por_revestimento, por_indice]:
        for a in attrs.values():
            a["margem_pct"] = (a["margem"] / a["valor"] * 100) if a["valor"] > 0 else 0
            a["part_valor"] = (a["valor"] / total_valor * 100) if total_valor > 0 else 0

    for combo in [por_tipo_material, por_tipo_revest, por_mat_rev, por_tipo_material_revest]:
        for a in combo.values():
            a["margem_pct"] = (a["margem"] / a["valor"] * 100) if a["valor"] > 0 else 0

    return {
        "por_tipo": dict(por_tipo),
        "por_material": dict(por_material),
        "por_revestimento": dict(por_revestimento),
        "por_indice": dict(por_indice),
        "por_tipo_material": dict(por_tipo_material),
        "por_tipo_revest": dict(por_tipo_revest),
        "por_mat_rev": dict(por_mat_rev),
        "por_tipo_material_revest": dict(por_tipo_material_revest),
        "por_familia": dict(por_familia),
        "total_valor": total_valor,
        "total_qtd": total_qtd,
        "total_margem": total_margem
    }

def formatar_nome(nome, max_len=50):
    if len(nome) <= max_len:
        return nome
    return nome[:max_len-3] + "..."

def gerar_relatorio_completo(dados, analise):
    print("\n" + "=" * 80)
    print("RELATORIO COMPLETO - ANALISE DE ATRIBUTOS")
    print("=" * 80)

    print(f"\n### RESUMO GERAL ###")
    print(f"Total de vendas: {analise['total_qtd']:,} unidades")
    print(f"Faturamento total: R$ {analise['total_qtd']:,.2f}")
    print(f"Margem total: R$ {analise['total_margem']:,.2f} ({analise['total_margem']/analise['total_valor']*100:.1f}%)")

    print(f"\n### RANKING POR TIPO ###")
    for tipo, d in sorted(analise["por_tipo"].items(), key=lambda x: x[1]["valor"], reverse=True):
        print(f"  {tipo:<15} | Qtd: {d['qtd']:4} | Valor: R$ {d['valor']:9,.0f} | Margem: {d['margem_pct']:6.1f}%")

    print(f"\n### RANKING POR MATERIAL ###")
    for mat, d in sorted(analise["por_material"].items(), key=lambda x: x[1]["valor"], reverse=True):
        print(f"  {mat:<12} | Qtd: {d['qtd']:4} | Valor: R$ {d['valor']:9,.0f} | Margem: {d['margem_pct']:6.1f}%")

    print(f"\n### RANKING POR REVESTIMENTO ###")
    for rev, d in sorted(analise["por_revestimento"].items(), key=lambda x: x[1]["valor"], reverse=True):
        print(f"  {rev:<15} | Qtd: {d['qtd']:4} | Valor: R$ {d['valor']:9,.0f} | Margem: {d['margem_pct']:6.1f}%")

    print(f"\n### TOP 10 COMBINACOES TIPO + MATERIAL ###")
    for combo, d in sorted(analise["por_tipo_material"].items(), key=lambda x: x[1]["valor"], reverse=True)[:10]:
        tipo, mat = combo
        print(f"  {tipo:<15} + {mat:<12} | Qtd: {d['qtd']:4} | Valor: R$ {d['valor']:9,.0f} | Margem: {d['margem_pct']:6.1f}%")

    print(f"\n### TOP 10 COMBINACOES TIPO + MATERIAL + REVESTIMENTO ###")
    for combo, d in sorted(analise["por_tipo_material_revest"].items(), key=lambda x: x[1]["valor"], reverse=True)[:10]:
        tipo, mat, rev = combo
        print(f"  {tipo:<12} + {mat:<10} + {rev:<12} | Qtd: {d['qtd']:3} | Valor: R$ {d['valor']:8,.0f} | Margem: {d['margem_pct']:5.1f}%")

    print("\n" + "=" * 80)

def criar_analise_tipo_material(analise):
    fig, axes = plt.subplots(2, 2, figsize=(18, 14))
    fig.patch.set_facecolor('white')
    fig.suptitle('ANALISE POR TIPO DE LENTE', fontsize=18, fontweight='bold', y=1.02)

    por_tipo = analise["por_tipo"]
    tipos = sorted(por_tipo.items(), key=lambda x: x[1]["valor"], reverse=True)

    nomes = [t[0] for t in tipos]
    valores = [t[1]["valor"] for t in tipos]
    margens = [t[1]["margem_pct"] for t in tipos]
    quantidades = [t[1]["qtd"] for t in tipos]
    cores = [VERDE if m >= 0 else VERMELHO for m in margens]

    bars1 = axes[0, 0].bar(nomes, valores, color=AZUL, edgecolor='white', width=0.6)
    axes[0, 0].set_title('FATURAMENTO POR TIPO (R$)', fontsize=13, fontweight='bold')
    axes[0, 0].set_ylabel('Faturamento (R$)', fontsize=11)
    for bar, v in zip(bars1, valores):
        axes[0, 0].text(bar.get_x() + bar.get_width()/2., bar.get_height() + 500,
                        f'R$ {v/1000:.0f}k', ha='center', fontsize=10, fontweight='bold')
    axes[0, 0].spines['top'].set_visible(False)
    axes[0, 0].spines['right'].set_visible(False)

    bars2 = axes[0, 1].bar(nomes, margens, color=cores, edgecolor='white', width=0.6)
    axes[0, 1].set_title('MARGEM POR TIPO (%)', fontsize=13, fontweight='bold')
    axes[0, 1].set_ylabel('Margem (%)', fontsize=11)
    axes[0, 1].axhline(y=0, color='black', linewidth=1)
    for bar, m in zip(bars2, margens):
        y_pos = bar.get_height() + (0.5 if m >= 0 else -1.5)
        axes[0, 1].text(bar.get_x() + bar.get_width()/2., y_pos, f'{m:.1f}%', ha='center', fontsize=10, fontweight='bold')
    axes[0, 1].spines['top'].set_visible(False)
    axes[0, 1].spines['right'].set_visible(False)

    bars3 = axes[1, 0].bar(nomes, quantidades, color=LARANJA, edgecolor='white', width=0.6)
    axes[1, 0].set_title('QUANTIDADE VENDIDA POR TIPO', fontsize=13, fontweight='bold')
    axes[1, 0].set_ylabel('Quantidade', fontsize=11)
    for bar, q in zip(bars3, quantidades):
        axes[1, 0].text(bar.get_x() + bar.get_width()/2., bar.get_height() + 2,
                        f'{q}', ha='center', fontsize=10, fontweight='bold')
    axes[1, 0].spines['top'].set_visible(False)
    axes[1, 0].spines['right'].set_visible(False)

    ticket_medio = [t[1]["valor"] / t[1]["qtd"] if t[1]["qtd"] > 0 else 0 for t in tipos]
    bars4 = axes[1, 1].bar(nomes, ticket_medio, color=ROXO, edgecolor='white', width=0.6)
    axes[1, 1].set_title('TICKET MEDIO POR TIPO (R$)', fontsize=13, fontweight='bold')
    axes[1, 1].set_ylabel('Ticket Medio (R$)', fontsize=11)
    for bar, t in zip(bars4, ticket_medio):
        axes[1, 1].text(bar.get_x() + bar.get_width()/2., bar.get_height() + 10,
                        f'R$ {t:.0f}', ha='center', fontsize=10, fontweight='bold')
    axes[1, 1].spines['top'].set_visible(False)
    axes[1, 1].spines['right'].set_visible(False)

    plt.tight_layout()
    plt.savefig(f"{PASTA_SAIDA}/01_analise_tipo.png", dpi=150, bbox_inches='tight', facecolor='white')
    plt.close()
    print("[OK] 01_analise_tipo.png")

def criar_analise_material(analise):
    fig, axes = plt.subplots(2, 2, figsize=(18, 14))
    fig.patch.set_facecolor('white')
    fig.suptitle('ANALISE POR MATERIAL', fontsize=18, fontweight='bold', y=1.02)

    por_material = analise["por_material"]
    materiais = sorted(por_material.items(), key=lambda x: x[1]["valor"], reverse=True)

    nomes = [m[0] for m in materiais]
    valores = [m[1]["valor"] for m in materiais]
    margens = [m[1]["margem_pct"] for m in materiais]
    quantidades = [m[1]["qtd"] for m in materiais]
    cores = [VERDE if m >= 0 else VERMELHO for m in margens]

    bars1 = axes[0, 0].bar(nomes, valores, color=AZUL, edgecolor='white', width=0.6)
    axes[0, 0].set_title('FATURAMENTO POR MATERIAL (R$)', fontsize=13, fontweight='bold')
    axes[0, 0].set_ylabel('Faturamento (R$)', fontsize=11)
    for bar, v in zip(bars1, valores):
        axes[0, 0].text(bar.get_x() + bar.get_width()/2., bar.get_height() + 500,
                        f'R$ {v/1000:.0f}k', ha='center', fontsize=10, fontweight='bold')
    axes[0, 0].spines['top'].set_visible(False)
    axes[0, 0].spines['right'].set_visible(False)

    bars2 = axes[0, 1].bar(nomes, margens, color=cores, edgecolor='white', width=0.6)
    axes[0, 1].set_title('MARGEM POR MATERIAL (%)', fontsize=13, fontweight='bold')
    axes[0, 1].set_ylabel('Margem (%)', fontsize=11)
    axes[0, 1].axhline(y=0, color='black', linewidth=1)
    for bar, m in zip(bars2, margens):
        y_pos = bar.get_height() + (0.5 if m >= 0 else -1.5)
        axes[0, 1].text(bar.get_x() + bar.get_width()/2., y_pos, f'{m:.1f}%', ha='center', fontsize=10, fontweight='bold')
    axes[0, 1].spines['top'].set_visible(False)
    axes[0, 1].spines['right'].set_visible(False)

    bars3 = axes[1, 0].bar(nomes, quantidades, color=LARANJA, edgecolor='white', width=0.6)
    axes[1, 0].set_title('QUANTIDADE VENDIDA POR MATERIAL', fontsize=13, fontweight='bold')
    axes[1, 0].set_ylabel('Quantidade', fontsize=11)
    for bar, q in zip(bars3, quantidades):
        axes[1, 0].text(bar.get_x() + bar.get_width()/2., bar.get_height() + 2,
                        f'{q}', ha='center', fontsize=10, fontweight='bold')
    axes[1, 0].spines['top'].set_visible(False)
    axes[1, 0].spines['right'].set_visible(False)

    ticket_medio = [m[1]["valor"] / m[1]["qtd"] if m[1]["qtd"] > 0 else 0 for m in materiais]
    bars4 = axes[1, 1].bar(nomes, ticket_medio, color=ROXO, edgecolor='white', width=0.6)
    axes[1, 1].set_title('TICKET MEDIO POR MATERIAL (R$)', fontsize=13, fontweight='bold')
    axes[1, 1].set_ylabel('Ticket Medio (R$)', fontsize=11)
    for bar, t in zip(bars4, ticket_medio):
        axes[1, 1].text(bar.get_x() + bar.get_width()/2., bar.get_height() + 10,
                        f'R$ {t:.0f}', ha='center', fontsize=10, fontweight='bold')
    axes[1, 1].spines['top'].set_visible(False)
    axes[1, 1].spines['right'].set_visible(False)

    plt.tight_layout()
    plt.savefig(f"{PASTA_SAIDA}/02_analise_material.png", dpi=150, bbox_inches='tight', facecolor='white')
    plt.close()
    print("[OK] 02_analise_material.png")

def criar_analise_revestimento(analise):
    fig, axes = plt.subplots(2, 2, figsize=(18, 14))
    fig.patch.set_facecolor('white')
    fig.suptitle('ANALISE POR REVESTIMENTO', fontsize=18, fontweight='bold', y=1.02)

    por_rev = analise["por_revestimento"]
    revestimentos = sorted(por_rev.items(), key=lambda x: x[1]["valor"], reverse=True)

    nomes = [r[0] for r in revestimentos]
    valores = [r[1]["valor"] for r in revestimentos]
    margens = [r[1]["margem_pct"] for r in revestimentos]
    quantidades = [r[1]["qtd"] for r in revestimentos]
    cores = [VERDE if m >= 0 else VERMELHO for m in margens]

    bars1 = axes[0, 0].bar(nomes, valores, color=AZUL, edgecolor='white', width=0.6)
    axes[0, 0].set_title('FATURAMENTO POR REVESTIMENTO (R$)', fontsize=13, fontweight='bold')
    axes[0, 0].set_ylabel('Faturamento (R$)', fontsize=11)
    for bar, v in zip(bars1, valores):
        axes[0, 0].text(bar.get_x() + bar.get_width()/2., bar.get_height() + 500,
                        f'R$ {v/1000:.0f}k', ha='center', fontsize=10, fontweight='bold')
    axes[0, 0].spines['top'].set_visible(False)
    axes[0, 0].spines['right'].set_visible(False)
    axes[0, 0].tick_params(axis='x', rotation=20)

    bars2 = axes[0, 1].bar(nomes, margens, color=cores, edgecolor='white', width=0.6)
    axes[0, 1].set_title('MARGEM POR REVESTIMENTO (%)', fontsize=13, fontweight='bold')
    axes[0, 1].set_ylabel('Margem (%)', fontsize=11)
    axes[0, 1].axhline(y=0, color='black', linewidth=1)
    for bar, m in zip(bars2, margens):
        y_pos = bar.get_height() + (0.5 if m >= 0 else -1.5)
        axes[0, 1].text(bar.get_x() + bar.get_width()/2., y_pos, f'{m:.1f}%', ha='center', fontsize=10, fontweight='bold')
    axes[0, 1].spines['top'].set_visible(False)
    axes[0, 1].spines['right'].set_visible(False)
    axes[0, 1].tick_params(axis='x', rotation=20)

    bars3 = axes[1, 0].bar(nomes, quantidades, color=LARANJA, edgecolor='white', width=0.6)
    axes[1, 0].set_title('QUANTIDADE POR REVESTIMENTO', fontsize=13, fontweight='bold')
    axes[1, 0].set_ylabel('Quantidade', fontsize=11)
    for bar, q in zip(bars3, quantidades):
        axes[1, 0].text(bar.get_x() + bar.get_width()/2., bar.get_height() + 2,
                        f'{q}', ha='center', fontsize=10, fontweight='bold')
    axes[1, 0].spines['top'].set_visible(False)
    axes[1, 0].spines['right'].set_visible(False)
    axes[1, 0].tick_params(axis='x', rotation=20)

    ticket_medio = [r[1]["valor"] / r[1]["qtd"] if r[1]["qtd"] > 0 else 0 for r in revestimentos]
    bars4 = axes[1, 1].bar(nomes, ticket_medio, color=ROXO, edgecolor='white', width=0.6)
    axes[1, 1].set_title('TICKET MEDIO POR REVESTIMENTO (R$)', fontsize=13, fontweight='bold')
    axes[1, 1].set_ylabel('Ticket Medio (R$)', fontsize=11)
    for bar, t in zip(bars4, ticket_medio):
        axes[1, 1].text(bar.get_x() + bar.get_width()/2., bar.get_height() + 10,
                        f'R$ {t:.0f}', ha='center', fontsize=10, fontweight='bold')
    axes[1, 1].spines['top'].set_visible(False)
    axes[1, 1].spines['right'].set_visible(False)
    axes[1, 1].tick_params(axis='x', rotation=20)

    plt.tight_layout()
    plt.savefig(f"{PASTA_SAIDA}/03_analise_revestimento.png", dpi=150, bbox_inches='tight', facecolor='white')
    plt.close()
    print("[OK] 03_analise_revestimento.png")

def criar_heatmap_tipo_material(analise):
    por_tipo_material = analise["por_tipo_material"]

    tipos = sorted(set(k[0] for k in por_tipo_material.keys()))
    materiais = sorted(set(k[1] for k in por_tipo_material.keys()))

    dados_matriz = np.zeros((len(tipos), len(materiais)))
    for i, t in enumerate(tipos):
        for j, m in enumerate(materiais):
            dados_matriz[i, j] = por_tipo_material.get((t, m), {}).get("valor", 0)

    dados_margem = np.zeros((len(tipos), len(materiais)))
    for i, t in enumerate(tipos):
        for j, m in enumerate(materiais):
            dados_margem[i, j] = por_tipo_material.get((t, m), {}).get("margem_pct", 0)

    fig, axes = plt.subplots(1, 2, figsize=(20, 8))
    fig.patch.set_facecolor('white')
    fig.suptitle('HEATMAP: TIPO x MATERIAL', fontsize=16, fontweight='bold', y=1.02)

    im1 = axes[0].imshow(dados_matriz, cmap='YlOrRd', aspect='auto')
    axes[0].set_xticks(np.arange(len(materiais)))
    axes[0].set_yticks(np.arange(len(tipos)))
    axes[0].set_xticklabels(materiais, fontsize=10, rotation=30, ha='right')
    axes[0].set_yticklabels(tipos, fontsize=10)
    axes[0].set_xlabel('MATERIAL', fontsize=12, fontweight='bold')
    axes[0].set_ylabel('TIPO', fontsize=12, fontweight='bold')
    axes[0].set_title('FATURAMENTO (R$)', fontsize=13, fontweight='bold')
    plt.colorbar(im1, ax=axes[0], label='Valor (R$)')

    for i in range(len(tipos)):
        for j in range(len(materiais)):
            texto = f'R$ {dados_matriz[i, j]/1000:.0f}k'
            cor = 'white' if dados_matriz[i, j] > dados_matriz.max() * 0.6 else PRETO
            axes[0].text(j, i, texto, ha='center', va='center', fontsize=8, color=cor, fontweight='bold')

    im2 = axes[1].imshow(dados_margem, cmap='RdYlGn', aspect='auto', vmin=-30, vmax=50)
    axes[1].set_xticks(np.arange(len(materiais)))
    axes[1].set_yticks(np.arange(len(tipos)))
    axes[1].set_xticklabels(materiais, fontsize=10, rotation=30, ha='right')
    axes[1].set_yticklabels(tipos, fontsize=10)
    axes[1].set_xlabel('MATERIAL', fontsize=12, fontweight='bold')
    axes[1].set_ylabel('TIPO', fontsize=12, fontweight='bold')
    axes[1].set_title('MARGEM (%)', fontsize=13, fontweight='bold')
    plt.colorbar(im2, ax=axes[1], label='Margem (%)')

    for i in range(len(tipos)):
        for j in range(len(materiais)):
            texto = f'{dados_margem[i, j]:.1f}%'
            cor = 'white' if abs(dados_margem[i, j]) > 25 else PRETO
            axes[1].text(j, i, texto, ha='center', va='center', fontsize=8, color=cor, fontweight='bold')

    plt.tight_layout()
    plt.savefig(f"{PASTA_SAIDA}/04_heatmap_tipo_material.png", dpi=150, bbox_inches='tight', facecolor='white')
    plt.close()
    print("[OK] 04_heatmap_tipo_material.png")

def criar_heatmap_tipo_revestimento(analise):
    por_tipo_revest = analise["por_tipo_revest"]

    tipos = sorted(set(k[0] for k in por_tipo_revest.keys()))
    revestimentos = sorted(set(k[1] for k in por_tipo_revest.keys()))

    dados_matriz = np.zeros((len(tipos), len(revestimentos)))
    for i, t in enumerate(tipos):
        for j, r in enumerate(revestimentos):
            dados_matriz[i, j] = por_tipo_revest.get((t, r), {}).get("valor", 0)

    dados_margem = np.zeros((len(tipos), len(revestimentos)))
    for i, t in enumerate(tipos):
        for j, r in enumerate(revestimentos):
            dados_margem[i, j] = por_tipo_revest.get((t, r), {}).get("margem_pct", 0)

    fig, axes = plt.subplots(1, 2, figsize=(20, 8))
    fig.patch.set_facecolor('white')
    fig.suptitle('HEATMAP: TIPO x REVESTIMENTO', fontsize=16, fontweight='bold', y=1.02)

    im1 = axes[0].imshow(dados_matriz, cmap='YlOrRd', aspect='auto')
    axes[0].set_xticks(np.arange(len(revestimentos)))
    axes[0].set_yticks(np.arange(len(tipos)))
    axes[0].set_xticklabels(revestimentos, fontsize=9, rotation=30, ha='right')
    axes[0].set_yticklabels(tipos, fontsize=10)
    axes[0].set_xlabel('REVESTIMENTO', fontsize=12, fontweight='bold')
    axes[0].set_ylabel('TIPO', fontsize=12, fontweight='bold')
    axes[0].set_title('FATURAMENTO (R$)', fontsize=13, fontweight='bold')
    plt.colorbar(im1, ax=axes[0], label='Valor (R$)')

    for i in range(len(tipos)):
        for j in range(len(revestimentos)):
            texto = f'R$ {dados_matriz[i, j]/1000:.0f}k'
            cor = 'white' if dados_matriz[i, j] > dados_matriz.max() * 0.6 else PRETO
            axes[0].text(j, i, texto, ha='center', va='center', fontsize=7, color=cor, fontweight='bold')

    im2 = axes[1].imshow(dados_margem, cmap='RdYlGn', aspect='auto', vmin=-30, vmax=50)
    axes[1].set_xticks(np.arange(len(revestimentos)))
    axes[1].set_yticks(np.arange(len(tipos)))
    axes[1].set_xticklabels(revestimentos, fontsize=9, rotation=30, ha='right')
    axes[1].set_yticklabels(tipos, fontsize=10)
    axes[1].set_xlabel('REVESTIMENTO', fontsize=12, fontweight='bold')
    axes[1].set_ylabel('TIPO', fontsize=12, fontweight='bold')
    axes[1].set_title('MARGEM (%)', fontsize=13, fontweight='bold')
    plt.colorbar(im2, ax=axes[1], label='Margem (%)')

    for i in range(len(tipos)):
        for j in range(len(revestimentos)):
            texto = f'{dados_margem[i, j]:.1f}%'
            cor = 'white' if abs(dados_margem[i, j]) > 25 else PRETO
            axes[1].text(j, i, texto, ha='center', va='center', fontsize=7, color=cor, fontweight='bold')

    plt.tight_layout()
    plt.savefig(f"{PASTA_SAIDA}/05_heatmap_tipo_revestimento.png", dpi=150, bbox_inches='tight', facecolor='white')
    plt.close()
    print("[OK] 05_heatmap_tipo_revestimento.png")

def criar_heatmap_material_revestimento(analise):
    por_mat_rev = analise["por_mat_rev"]

    materiais = sorted(set(k[0] for k in por_mat_rev.keys()))
    revestimentos = sorted(set(k[1] for k in por_mat_rev.keys()))

    dados_matriz = np.zeros((len(materiais), len(revestimentos)))
    for i, m in enumerate(materiais):
        for j, r in enumerate(revestimentos):
            dados_matriz[i, j] = por_mat_rev.get((m, r), {}).get("valor", 0)

    dados_margem = np.zeros((len(materiais), len(revestimentos)))
    for i, m in enumerate(materiais):
        for j, r in enumerate(revestimentos):
            dados_margem[i, j] = por_mat_rev.get((m, r), {}).get("margem_pct", 0)

    fig, axes = plt.subplots(1, 2, figsize=(20, 8))
    fig.patch.set_facecolor('white')
    fig.suptitle('HEATMAP: MATERIAL x REVESTIMENTO', fontsize=16, fontweight='bold', y=1.02)

    im1 = axes[0].imshow(dados_matriz, cmap='YlOrRd', aspect='auto')
    axes[0].set_xticks(np.arange(len(revestimentos)))
    axes[0].set_yticks(np.arange(len(materiais)))
    axes[0].set_xticklabels(revestimentos, fontsize=9, rotation=30, ha='right')
    axes[0].set_yticklabels(materiais, fontsize=10)
    axes[0].set_xlabel('REVESTIMENTO', fontsize=12, fontweight='bold')
    axes[0].set_ylabel('MATERIAL', fontsize=12, fontweight='bold')
    axes[0].set_title('FATURAMENTO (R$)', fontsize=13, fontweight='bold')
    plt.colorbar(im1, ax=axes[0], label='Valor (R$)')

    for i in range(len(materiais)):
        for j in range(len(revestimentos)):
            texto = f'R$ {dados_matriz[i, j]/1000:.0f}k'
            cor = 'white' if dados_matriz[i, j] > dados_matriz.max() * 0.6 else PRETO
            axes[0].text(j, i, texto, ha='center', va='center', fontsize=7, color=cor, fontweight='bold')

    im2 = axes[1].imshow(dados_margem, cmap='RdYlGn', aspect='auto', vmin=-30, vmax=50)
    axes[1].set_xticks(np.arange(len(revestimentos)))
    axes[1].set_yticks(np.arange(len(materiais)))
    axes[1].set_xticklabels(revestimentos, fontsize=9, rotation=30, ha='right')
    axes[1].set_yticklabels(materiais, fontsize=10)
    axes[1].set_xlabel('REVESTIMENTO', fontsize=12, fontweight='bold')
    axes[1].set_ylabel('MATERIAL', fontsize=12, fontweight='bold')
    axes[1].set_title('MARGEM (%)', fontsize=13, fontweight='bold')
    plt.colorbar(im2, ax=axes[1], label='Margem (%)')

    for i in range(len(materiais)):
        for j in range(len(revestimentos)):
            texto = f'{dados_margem[i, j]:.1f}%'
            cor = 'white' if abs(dados_margem[i, j]) > 25 else PRETO
            axes[1].text(j, i, texto, ha='center', va='center', fontsize=7, color=cor, fontweight='bold')

    plt.tight_layout()
    plt.savefig(f"{PASTA_SAIDA}/06_heatmap_material_revestimento.png", dpi=150, bbox_inches='tight', facecolor='white')
    plt.close()
    print("[OK] 06_heatmap_material_revestimento.png")

def criar_pareto(analise):
    por_familia = analise["por_familia"]

    familias = sorted(por_familia.items(), key=lambda x: x[1]["valor"], reverse=True)

    total_valor = sum(f[1]["valor"] for f in familias)
    acumulado = 0
    dados_pareto = []

    for i, (fam, d) in enumerate(familias):
        acumulado += d["valor"]
        dados_pareto.append({
            "familia": fam,
            "valor": d["valor"],
            "qtd": d["qtd"],
            "margem": d["margem"],
            "margem_pct": d["margem"] / d["valor"] * 100 if d["valor"] > 0 else 0,
            "part_pct": d["valor"] / total_valor * 100 if total_valor > 0 else 0,
            "acumulado_pct": acumulado / total_valor * 100 if total_valor > 0 else 0
        })

    classe_a = []
    classe_b = []
    classe_c = []

    for i, d in enumerate(dados_pareto):
        if i < 3:
            d["classe"] = "A"
            classe_a.append(d)
        elif d["acumulado_pct"] <= 80:
            d["classe"] = "A"
            classe_a.append(d)
        elif d["acumulado_pct"] <= 95:
            d["classe"] = "B"
            classe_b.append(d)
        else:
            d["classe"] = "C"
            classe_c.append(d)

    fig, axes = plt.subplots(1, 2, figsize=(18, 8))
    fig.patch.set_facecolor('white')
    fig.suptitle('ANALISE PARETO (CURVA ABC)', fontsize=16, fontweight='bold', y=1.02)

    nomes = [f"{i+1}. {formatar_nome(d['familia'], 30)}" for i, d in enumerate(dados_pareto[:15])]
    valores = [d["valor"] for d in dados_pareto[:15]]
    acumulado_pct = [d["acumulado_pct"] for d in dados_pareto[:15]]

    cores_barras = []
    for d in dados_pareto[:15]:
        if d["classe"] == "A":
            cores_barras.append(VERDE)
        elif d["classe"] == "B":
            cores_barras.append(AMARELO)
        else:
            cores_barras.append(VERMELHO)

    bars = axes[0].bar(range(len(nomes)), valores, color=cores_barras, edgecolor='white', width=0.7)
    axes[0].set_xticks(range(len(nomes)))
    axes[0].set_xticklabels(nomes, rotation=45, ha='right', fontsize=8)
    axes[0].set_ylabel('Faturamento (R$)', fontsize=11, fontweight='bold')
    axes[0].set_title('TOP 15 PRODUTOS - CLASSE A/B/C', fontsize=13, fontweight='bold')
    for bar, v in zip(bars, valores):
        axes[0].text(bar.get_x() + bar.get_width()/2., bar.get_height() + 200,
                    f'R$ {v/1000:.0f}k', ha='center', fontsize=7, fontweight='bold')

    legend_elements = [
        mpatches.Patch(color=VERDE, label='Classe A (80% receita)'),
        mpatches.Patch(color=AMARELO, label='Classe B (15% receita)'),
        mpatches.Patch(color=VERMELHO, label='Classe C (5% receita)')
    ]
    axes[0].legend(handles=legend_elements, loc='upper right', fontsize=9)
    axes[0].spines['top'].set_visible(False)
    axes[0].spines['right'].set_visible(False)

    x_pos = range(len(dados_pareto))
    axes[1].plot(x_pos, [d["acumulado_pct"] for d in dados_pareto], 'b-o', linewidth=2, markersize=5)
    axes[1].axhline(y=80, color=VERDE, linestyle='--', linewidth=2, label='Limite Classe A (80%)')
    axes[1].axhline(y=95, color=AMARELO, linestyle='--', linewidth=2, label='Limite Classe B (95%)')
    axes[1].fill_between(x_pos, [d["acumulado_pct"] for d in dados_pareto], alpha=0.2, color=AZUL)
    axes[1].set_xlabel('Produto (ordenado por valor)', fontsize=11, fontweight='bold')
    axes[1].set_ylabel('Faturamento Acumulado (%)', fontsize=11, fontweight='bold')
    axes[1].set_title('CURVA ABC - FATURAMENTO ACUMULADO', fontsize=13, fontweight='bold')
    axes[1].set_ylim(0, 105)
    axes[1].legend(loc='lower right', fontsize=9)
    axes[1].grid(True, alpha=0.3)
    axes[1].spines['top'].set_visible(False)
    axes[1].spines['right'].set_visible(False)

    plt.tight_layout()
    plt.savefig(f"{PASTA_SAIDA}/07_pareto_abc.png", dpi=150, bbox_inches='tight', facecolor='white')
    plt.close()
    print("[OK] 07_pareto_abc.png")

    return classe_a, classe_b, classe_c

def criar_top_combinacoes(analise):
    fig, axes = plt.subplots(2, 1, figsize=(18, 14))
    fig.patch.set_facecolor('white')
    fig.suptitle('TOP COMBINACOES DE ATRIBUTOS', fontsize=16, fontweight='bold', y=1.02)

    tipo_material = sorted(analise["por_tipo_material"].items(), key=lambda x: x[1]["valor"], reverse=True)[:12]
    nomes_tm = [f"{combo[0]} + {combo[1]}" for combo, _ in tipo_material]
    valores_tm = [dados["valor"] for _, dados in tipo_material]
    margens_tm = [dados["margem_pct"] for _, dados in tipo_material]

    y_pos = np.arange(len(nomes_tm))
    cores_tm = [VERDE if m >= 0 else VERMELHO for m in margens_tm]

    bars1 = axes[0].barh(y_pos, valores_tm, color=cores_tm, edgecolor='white', height=0.7)
    axes[0].set_yticks(y_pos)
    axes[0].set_yticklabels(nomes_tm, fontsize=10)
    axes[0].invert_yaxis()
    axes[0].set_xlabel('Faturamento (R$)', fontsize=11, fontweight='bold')
    axes[0].set_title('TOP 12: TIPO + MATERIAL', fontsize=13, fontweight='bold')
    for i, (v, m) in enumerate(zip(valores_tm, margens_tm)):
        axes[0].text(v + 100, i, f'R$ {v/1000:.0f}k | {m:.1f}%', va='center', fontsize=9, fontweight='bold')
    axes[0].spines['top'].set_visible(False)
    axes[0].spines['right'].set_visible(False)

    tipo_mat_rev = sorted(analise["por_tipo_material_revest"].items(), key=lambda x: x[1]["valor"], reverse=True)[:12]
    nomes_tmr = [f"{combo[0]} + {combo[1]} + {combo[2]}" for combo, _ in tipo_mat_rev]
    valores_tmr = [dados["valor"] for _, dados in tipo_mat_rev]
    margens_tmr = [dados["margem_pct"] for _, dados in tipo_mat_rev]

    y_pos = np.arange(len(nomes_tmr))
    cores_tmr = [VERDE if m >= 0 else VERMELHO for m in margens_tmr]

    bars2 = axes[1].barh(y_pos, valores_tmr, color=cores_tmr, edgecolor='white', height=0.7)
    axes[1].set_yticks(y_pos)
    axes[1].set_yticklabels(nomes_tmr, fontsize=9)
    axes[1].invert_yaxis()
    axes[1].set_xlabel('Faturamento (R$)', fontsize=11, fontweight='bold')
    axes[1].set_title('TOP 12: TIPO + MATERIAL + REVESTIMENTO', fontsize=13, fontweight='bold')
    for i, (v, m) in enumerate(zip(valores_tmr, margens_tmr)):
        axes[1].text(v + 100, i, f'R$ {v/1000:.0f}k | {m:.1f}%', va='center', fontsize=9, fontweight='bold')
    axes[1].spines['top'].set_visible(False)
    axes[1].spines['right'].set_visible(False)

    plt.tight_layout()
    plt.savefig(f"{PASTA_SAIDA}/08_top_combinacoes.png", dpi=150, bbox_inches='tight', facecolor='white')
    plt.close()
    print("[OK] 08_top_combinacoes.png")

def criar_matriz_bcg_atributos(analise):
    por_familia = analise["por_familia"]
    total_valor = analise["total_valor"]
    total_qtd = analise["total_qtd"]
    total_margem = analise["total_margem"]

    media_qtd = total_qtd / len(por_familia) if por_familia else 1
    media_margem_pct = (total_margem / total_valor * 100) if total_valor > 0 else 0

    fig, ax = plt.subplots(figsize=(16, 12))
    fig.patch.set_facecolor('white')

    for fam, d in por_familia.items():
        x = d["qtd"]
        y = d["margem"] / d["valor"] * 100 if d["valor"] > 0 else 0
        tamanho = (d["valor"] / total_valor) * 2000 + 30

        if d["qtd"] >= media_qtd and y >= media_margem_pct:
            cor = VERDE
            alpha = 0.8
        elif d["qtd"] >= media_qtd and y < media_margem_pct:
            cor = AZUL
            alpha = 0.7
        elif d["qtd"] < media_qtd and y >= media_margem_pct:
            cor = AMARELO
            alpha = 0.7
        else:
            cor = VERMELHO
            alpha = 0.6

        ax.scatter(x, y, s=tamanho, c=cor, alpha=alpha, edgecolors='white', linewidths=1.5)
        if tamanho > 100:
            ax.annotate(formatar_nome(fam, 25), (x, y), xytext=(5, 5), textcoords='offset points', fontsize=6, alpha=0.8)

    ax.axhline(y=media_margem_pct, color=CINZA, linestyle='--', linewidth=2, alpha=0.7)
    ax.axvline(x=media_qtd, color=CINZA, linestyle='--', linewidth=2, alpha=0.7)
    ax.axhline(y=0, color='black', linewidth=1, alpha=0.5)

    ax.set_xlabel('QUANTIDADE VENDIDA', fontsize=14, fontweight='bold')
    ax.set_ylabel('MARGEM (%)', fontsize=14, fontweight='bold')
    ax.set_title('MATRIZ BCG - ANALISE DE PORTFOLIO', fontsize=16, fontweight='bold', pad=20)

    legend_elements = [
        mpatches.Patch(color=VERDE, label='ESTRELA (Alta Margem + Alto Volume)'),
        mpatches.Patch(color=AZUL, label='VACA LEITEIRA (Baixa Margem + Alto Volume)'),
        mpatches.Patch(color=AMARELO, label='OPORTUNIDADE (Alta Margem + Baixo Volume)'),
        mpatches.Patch(color=VERMELHO, label='ABACAXI (Baixa Margem + Baixo Volume)')
    ]
    ax.legend(handles=legend_elements, loc='upper right', fontsize=10, framealpha=0.95)

    ax.text(media_qtd * 1.5, media_margem_pct * 1.3, 'ESTRELA', ha='center', fontsize=12, fontweight='bold', color=VERDE)
    ax.text(media_qtd * 0.2, media_margem_pct * 1.3, 'OPORTUNIDADE', ha='center', fontsize=12, fontweight='bold', color=AMARELO)
    ax.text(media_qtd * 1.5, media_margem_pct * 0.3, 'VACA', ha='center', fontsize=12, fontweight='bold', color=AZUL)
    ax.text(media_qtd * 0.2, media_margem_pct * 0.3, 'ABACAXI', ha='center', fontsize=12, fontweight='bold', color=VERMELHO)

    ax.grid(True, alpha=0.3, linestyle='--')
    ax.spines['top'].set_visible(False)
    ax.spines['right'].set_visible(False)

    plt.tight_layout()
    plt.savefig(f"{PASTA_SAIDA}/09_matriz_bcg.png", dpi=150, bbox_inches='tight', facecolor='white')
    plt.close()
    print("[OK] 09_matriz_bcg.png")

def criar_resumo_executivo(dados, analise, classe_a, classe_b, classe_c):
    fig, ax = plt.subplots(figsize=(18, 16))
    fig.patch.set_facecolor('white')

    ax.set_xlim(0, 10)
    ax.set_ylim(0, 16)
    ax.axis('off')

    ax.text(5, 15.5, 'RESUMO EXECUTIVO - ANALISE DE ATRIBUTOS', ha='center', fontsize=20, fontweight='bold', color=PRETO)
    ax.text(5, 15.0, 'Portfolio de Lentes - Relatorio de Entrega Final', ha='center', fontsize=12, color=CINZA)

    total_valor = analise["total_valor"]
    total_qtd = analise["total_qtd"]
    total_margem = analise["total_margem"]
    margem_pct_geral = (total_margem / total_valor * 100) if total_valor > 0 else 0

    ax.add_patch(plt.Rectangle((0.3, 13.5), 9.4, 1.3, facecolor=AZUL_CLARO, alpha=0.3, edgecolor=AZUL, linewidth=3))
    ax.text(5, 14.4, 'NUMEROS GERAIS', ha='center', fontsize=14, fontweight='bold', color=AZUL)
    ax.text(0.5, 13.9, f'Faturamento Total: R$ {total_valor:,.0f}', fontsize=11, color=PRETO)
    ax.text(0.5, 13.6, f'Quantidade Vendida: {total_qtd:,} unidades | Margem Geral: {margem_pct_geral:.1f}%', fontsize=11, color=PRETO)

    a_valor = sum(d["valor"] for d in classe_a)
    b_valor = sum(d["valor"] for d in classe_b)
    c_valor = sum(d["valor"] for d in classe_c)

    ax.add_patch(plt.Rectangle((0.3, 12.0), 9.4, 1.3, facecolor=VERDE_CLARO, alpha=0.3, edgecolor=VERDE, linewidth=3))
    ax.text(5, 12.9, 'CURVA ABC - FATURAMENTO', ha='center', fontsize=14, fontweight='bold', color=VERDE)
    ax.text(0.5, 12.4, f'Classe A: {len(classe_a)} produtos = R$ {a_valor:,.0f} ({a_valor/total_valor*100:.1f}%)', fontsize=11, color=VERDE)
    ax.text(0.5, 12.1, f'Classe B: {len(classe_b)} produtos = R$ {b_valor:,.0f} ({b_valor/total_valor*100:.1f}%)', fontsize=11, color=AMARELO)
    ax.text(5.5, 12.4, f'Classe C: {len(classe_c)} produtos = R$ {c_valor:,.0f} ({c_valor/total_valor*100:.1f}%)', fontsize=11, color=VERMELHO)

    por_tipo = analise["por_tipo"]
    top_tipo = sorted(por_tipo.items(), key=lambda x: x[1]["valor"], reverse=True)[:2]
    pior_tipo = sorted(por_tipo.items(), key=lambda x: x[1]["margem_pct"])[:1]

    ax.add_patch(plt.Rectangle((0.3, 10.5), 4.5, 1.3, facecolor=VERDE_CLARO, alpha=0.3, edgecolor=VERDE, linewidth=2))
    ax.text(2.5, 11.4, 'TOP TIPO (Faturamento)', ha='center', fontsize=12, fontweight='bold', color=VERDE)
    for i, (t, d) in enumerate(top_tipo):
        ax.text(0.5, 10.9 - i*0.35, f'{t}: R$ {d["valor"]/1000:.0f}k ({d["margem_pct"]:.1f}%)', fontsize=10, color=PRETO)

    ax.add_patch(plt.Rectangle((5.2, 10.5), 4.5, 1.3, facecolor=VERMELHO_CLARO, alpha=0.3, edgecolor=VERMELHO, linewidth=2))
    ax.text(7.5, 11.4, 'CUIDADO - Menor Margem', ha='center', fontsize=12, fontweight='bold', color=VERMELHO)
    if pior_tipo:
        t, d = pior_tipo[0]
        ax.text(5.4, 10.9, f'{t}: {d["margem_pct"]:.1f}%', fontsize=10, color=VERMELHO, fontweight='bold')

    por_material = analise["por_material"]
    top_mat = sorted(por_material.items(), key=lambda x: x[1]["valor"], reverse=True)[:2]
    melhor_mat = sorted(por_material.items(), key=lambda x: x[1]["margem_pct"], reverse=True)[:1]

    ax.add_patch(plt.Rectangle((0.3, 9.0), 4.5, 1.3, facecolor=AZUL_CLARO, alpha=0.3, edgecolor=AZUL, linewidth=2))
    ax.text(2.5, 9.9, 'TOP MATERIAL (Faturamento)', ha='center', fontsize=12, fontweight='bold', color=AZUL)
    for i, (m, d) in enumerate(top_mat):
        ax.text(0.5, 9.4 - i*0.35, f'{m}: R$ {d["valor"]/1000:.0f}k', fontsize=10, color=PRETO)

    ax.add_patch(plt.Rectangle((5.2, 9.0), 4.5, 1.3, facecolor=VERDE_CLARO, alpha=0.3, edgecolor=VERDE, linewidth=2))
    ax.text(7.5, 9.9, 'Melhor Margem - Material', ha='center', fontsize=12, fontweight='bold', color=VERDE)
    if melhor_mat:
        m, d = melhor_mat[0]
        ax.text(5.4, 9.4, f'{m}: {d["margem_pct"]:.1f}%', fontsize=10, color=VERDE, fontweight='bold')

    por_rev = analise["por_revestimento"]
    top_rev = sorted(por_rev.items(), key=lambda x: x[1]["valor"], reverse=True)[:3]

    ax.add_patch(plt.Rectangle((0.3, 7.5), 9.4, 1.3, facecolor=ROXO, alpha=0.2, edgecolor=ROXO, linewidth=2))
    ax.text(5, 8.4, 'TOP REVESTIMENTOS (Faturamento)', ha='center', fontsize=12, fontweight='bold', color=ROXO)
    ax.text(0.5, 7.9, f'{top_rev[0][0]}: R$ {top_rev[0][1]["valor"]/1000:.0f}k | {top_rev[1][0]}: R$ {top_rev[1][1]["valor"]/1000:.0f}k | {top_rev[2][0]}: R$ {top_rev[2][1]["valor"]/1000:.0f}k', fontsize=9, color=PRETO)

    tipo_mat = analise["por_tipo_material"]
    melhor_combo = sorted(tipo_mat.items(), key=lambda x: x[1]["margem_pct"], reverse=True)[:3]
    pior_combo = sorted(tipo_mat.items(), key=lambda x: x[1]["margem_pct"])[:3]

    ax.add_patch(plt.Rectangle((0.3, 6.0), 4.5, 1.3, facecolor=VERDE_CLARO, alpha=0.3, edgecolor=VERDE, linewidth=2))
    ax.text(2.5, 6.9, 'Melhor Combo (Tipo+Material)', ha='center', fontsize=11, fontweight='bold', color=VERDE)
    for i, (combo, d) in enumerate(melhor_combo[:2]):
        ax.text(0.5, 6.4 - i*0.35, f'{combo[0]}+{combo[1]}: {d["margem_pct"]:.1f}%', fontsize=9, color=PRETO)

    ax.add_patch(plt.Rectangle((5.2, 6.0), 4.5, 1.3, facecolor=VERMELHO_CLARO, alpha=0.3, edgecolor=VERMELHO, linewidth=2))
    ax.text(7.5, 6.9, 'Pior Combo (Tipo+Material)', ha='center', fontsize=11, fontweight='bold', color=VERMELHO)
    for i, (combo, d) in enumerate(pior_combo[:2]):
        ax.text(5.4, 6.4 - i*0.35, f'{combo[0]}+{combo[1]}: {d["margem_pct"]:.1f}%', fontsize=9, color=PRETO)

    ax.add_patch(plt.Rectangle((0.3, 4.5), 9.4, 1.3, facecolor=AMARELO_CLARO, alpha=0.3, edgecolor=AMARELO, linewidth=2))
    ax.text(5, 5.4, 'RECOMENDACOES DE ACOES', ha='center', fontsize=13, fontweight='bold', color=AMARELO)
    ax.text(0.5, 4.9, f'1. Focar nos {len(classe_a)} produtos Classe A = {a_valor/total_valor*100:.0f}% do faturamento', fontsize=10, color=PRETO)
    ax.text(0.5, 4.5, f'2. Analisar composicao dos produtos Classe C para possivel descontinuacao', fontsize=10, color=PRETO)

    if classe_a:
        ax.text(5, 4.0, f'TOP 3 CLASSE A:', fontsize=11, fontweight='bold', color=VERDE)
        for i, d in enumerate(classe_a[:3]):
            ax.text(5, 3.6 - i*0.3, f'- {formatar_nome(d["familia"], 50)}', fontsize=9, color=PRETO)

    ax.text(5, 2.0, 'Resumo de atributos - Analise de Atributos', ha='center', fontsize=9, color=CINZA, style='italic')

    plt.tight_layout()
    plt.savefig(f"{PASTA_SAIDA}/10_resumo_executivo.png", dpi=150, bbox_inches='tight', facecolor='white')
    plt.close()
    print("[OK] 10_resumo_executivo.png")

def gerar_analise_completa(dados):
    if not MATPLOTLIB_DISPONIVEL:
        print("[ERRO] matplotlib nao disponivel")
        return

    if not os.path.exists(PASTA_SAIDA):
        os.makedirs(PASTA_SAIDA)
        print(f"[INFO] Pasta '{PASTA_SAIDA}' criada")

    print("\n" + "=" * 60)
    print("GERANDO ANALISE COMPLETA DE ATRIBUTOS")
    print("=" * 60)

    analise = processar_por_atributos(dados)

    gerar_relatorio_completo(dados, analise)

    criar_analise_tipo_material(analise)
    criar_analise_material(analise)
    criar_analise_revestimento(analise)
    criar_heatmap_tipo_material(analise)
    criar_heatmap_tipo_revestimento(analise)
    criar_heatmap_material_revestimento(analise)
    classe_a, classe_b, classe_c = criar_pareto(analise)
    criar_top_combinacoes(analise)
    criar_matriz_bcg_atributos(analise)
    criar_resumo_executivo(dados, analise, classe_a, classe_b, classe_c)

    print("\n" + "=" * 60)
    print(f"ANALISE COMPLETA EXPORTADA NA PASTA: {PASTA_SAIDA}/")
    print("=" * 60)

if __name__ == "__main__":
    dados = carregar_dados()
    gerar_analise_completa(dados)
