import json
import csv
from collections import defaultdict
from datetime import datetime

import os

CAMINHO_DADOS = os.environ.get("DADOS_VENDAS", os.path.join(os.path.dirname(__file__), "..", "data", "dados_vendas.json"))
PASTA_GRAFICOS = os.environ.get("PASTA_GRAFICOS", os.path.join(os.path.dirname(__file__), "..", "resultados", "graficos", "analise_vendas"))
RELATORIO_SAIDA = os.environ.get("RELATORIO_SAIDA", os.path.join(os.path.dirname(__file__), "..", "resultados", "relatorio_vendas.md"))


def carregar_dados():
    with open(CAMINHO_DADOS, "r", encoding="utf-8") as f:
        return json.load(f)

def analise_top_vendas(dados):
    vendas_por_familia = defaultdict(int)
    for d in dados:
        vendas_por_familia[d["Familia"]] += d["Quantidade"]

    return sorted(vendas_por_familia.items(), key=lambda x: x[1], reverse=True)[:10]

def analise_margem(dados):
    margem_por_familia = defaultdict(lambda: {"margem": 0, "qtd": 0})
    for d in dados:
        fam = d["Familia"]
        margem_por_familia[fam]["margem"] += d["Margem"]
        margem_por_familia[fam]["qtd"] += d["Quantidade"]

    for fam in margem_por_familia:
        qtd = margem_por_familia[fam]["qtd"]
        if qtd > 0:
            margem_por_familia[fam]["margem_pct"] = margem_por_familia[fam]["margem"] / (qtd * 100)
        else:
            margem_por_familia[fam]["margem_pct"] = 0

    return sorted(margem_por_familia.items(), key=lambda x: x[1]["margem"], reverse=True)[:10]

def analise_valor(dados):
    valor_por_familia = defaultdict(float)
    for d in dados:
        valor_por_familia[d["Familia"]] += d["Valor_Total"]

    return sorted(valor_por_familia.items(), key=lambda x: x[1], reverse=True)[:10]

def analise_tipo(dados):
    por_tipo = defaultdict(lambda: {"qtd": 0, "valor": 0, "margem": 0})
    for d in dados:
        t = d["Tipo"]
        por_tipo[t]["qtd"] += d["Quantidade"]
        por_tipo[t]["valor"] += d["Valor_Total"]
        por_tipo[t]["margem"] += d["Margem"]

    return dict(por_tipo)

def analise_material(dados):
    por_material = defaultdict(lambda: {"qtd": 0, "valor": 0, "margem": 0})
    for d in dados:
        m = d["Material"]
        por_material[m]["qtd"] += d["Quantidade"]
        por_material[m]["valor"] += d["Valor_Total"]
        por_material[m]["margem"] += d["Margem"]

    return dict(por_material)

def analise_bcg(dados):
    vendas_por_familia = defaultdict(int)
    margem_por_familia = defaultdict(float)
    valor_por_familia = defaultdict(float)

    for d in dados:
        fam = d["Familia"]
        vendas_por_familia[fam] += d["Quantidade"]
        margem_por_familia[fam] += d["Margem"]
        valor_por_familia[fam] += d["Valor_Total"]

    total_vendas = sum(vendas_por_familia.values())
    media_vendas = total_vendas / len(vendas_por_familia) if vendas_por_familia else 1
    media_margem = sum(margem_por_familia.values()) / len(margem_por_familia) if margem_por_familia else 0

    bcg = {}
    for fam in vendas_por_familia:
        qtd = vendas_por_familia[fam]
        margem = margem_por_familia[fam]
        valor = valor_por_familia[fam]
        participacao = (qtd / total_vendas * 100) if total_vendas > 0 else 0

        if qtd >= media_vendas and margem >= 0:
            quadrante = "ESTRELA"
        elif qtd >= media_vendas and margem < 0:
            quadrante = "VACA_LEITEIRA"
        elif qtd < media_vendas and margem >= 0:
            quadrante = "OPORTUNIDADE"
        else:
            quadrante = "ABACAXI"

        bcg[fam] = {
            "quantidade": qtd,
            "margem": margem,
            "valor": valor,
            "participacao": participacao,
            "quadrante": quadrante
        }

    return bcg

def imprimir_relatorio(dados):
    print("=" * 70)
    print("RELATÓRIO DE ANÁLISE DE VENDAS - LENTES DE ÓCULOS")
    print("=" * 70)

    total_qtd = sum(d["Quantidade"] for d in dados)
    total_valor = sum(d["Valor_Total"] for d in dados)
    total_margem = sum(d["Margem"] for d in dados)

    print(f"\n### RESUMO GERAL ###")
    print(f"Total de vendas: {total_qtd} unidades")
    print(f"Valor total: R$ {total_valor:,.2f}")
    print(f"Margem total: R$ {total_margem:,.2f} ({total_margem/total_valor*100:.1f}%)")

    print(f"\n### TOP 10 FAMÍLIAS POR QUANTIDADE VENDIDA ###")
    top_vendas = analise_top_vendas(dados)
    for i, (fam, qtd) in enumerate(top_vendas, 1):
        print(f"{i:2}. {fam[:45]:<45} | {qtd:3} un")

    print(f"\n### TOP 10 FAMÍLIAS POR MARGEM TOTAL ###")
    top_margem = analise_margem(dados)
    for i, (fam, dados_margem) in enumerate(top_margem, 1):
        print(f"{i:2}. {fam[:35]:<35} | Margem: R$ {dados_margem['margem']:8.2f} | {dados_margem['margem_pct']:.1f}%")

    print(f"\n### TOP 10 FAMÍLIAS POR VALOR TOTAL ###")
    top_valor = analise_valor(dados)
    for i, (fam, valor) in enumerate(top_valor, 1):
        print(f"{i:2}. {fam[:35]:<35} | Valor: R$ {valor:9.2f}")

    print(f"\n### ANÁLISE POR TIPO DE LENTE ###")
    por_tipo = analise_tipo(dados)
    for tipo, dados_tipo in sorted(por_tipo.items(), key=lambda x: x[1]["valor"], reverse=True):
        margem_pct = (dados_tipo["margem"] / dados_tipo["valor"] * 100) if dados_tipo["valor"] > 0 else 0
        print(f"  {tipo:<15} | Qtd: {dados_tipo['qtd']:4} | Valor: R$ {dados_tipo['valor']:9.2f} | Margem: {margem_pct:6.1f}%")

    print(f"\n### ANÁLISE POR MATERIAL ###")
    por_material = analise_material(dados)
    for mat, dados_mat in sorted(por_material.items(), key=lambda x: x[1]["valor"], reverse=True):
        margem_pct = (dados_mat["margem"] / dados_mat["valor"] * 100) if dados_mat["valor"] > 0 else 0
        print(f"  {mat:<12} | Qtd: {dados_mat['qtd']:4} | Valor: R$ {dados_mat['valor']:9.2f} | Margem: {margem_pct:6.1f}%")

    print(f"\n### MATRIZ BCG ###")
    bcg = analise_bcg(dados)
    quadrantes = {"ESTRELA": [], "VACA_LEITEIRA": [], "OPORTUNIDADE": [], "ABACAXI": []}
    for fam, dados_bcg in bcg.items():
        quadrantes[dados_bcg["quadrante"]].append((fam, dados_bcg))

    for quad, items in quadrantes.items():
        print(f"\n  {quad} ({len(items)} itens):")
        for fam, dados_bcg in items[:5]:
            print(f"    - {fam[:40]:<40} | Qtd: {dados_bcg['quantidade']:3} | Part: {dados_bcg['participacao']:5.1f}%")

    print("\n" + "=" * 70)

def gerar_graficos(dados):
    print("\n[INFO] Gerando gráficos...")
    os.makedirs(PASTA_GRAFICOS, exist_ok=True)

    try:
        import matplotlib
        matplotlib.use('Agg')
        import matplotlib.pyplot as plt
        import numpy as np
        from collections import Counter

        plt.style.use('seaborn-v0_8-whitegrid')

        top_vendas = analise_top_vendas(dados)[:8]
        familias = [f[0][:25] + "..." if len(f[0]) > 25 else f[0] for f in top_vendas]
        quantidades = [f[1] for f in top_vendas]

        fig, ax = plt.subplots(figsize=(12, 6))
        bars = ax.barh(range(len(familias)), quantidades, color='#3498db', edgecolor='#2c3e50')
        ax.set_yticks(range(len(familias)))
        ax.set_yticklabels(familias)
        ax.invert_yaxis()
        ax.set_xlabel('Quantidade Vendida', fontsize=12, fontweight='bold')
        ax.set_title('Top 8 Famílias por Quantidade Vendida', fontsize=14, fontweight='bold')

        for i, v in enumerate(quantidades):
            ax.text(v + 0.5, i, str(v), va='center', fontweight='bold')

        plt.tight_layout()
        plt.savefig(os.path.join(PASTA_GRAFICOS, 'grafico_top_vendas.png'), dpi=150, bbox_inches='tight')
        plt.close()
        print("  [OK] grafico_top_vendas.png")

        top_margem = analise_margem(dados)[:8]
        familias = [f[0][:25] + "..." if len(f[0]) > 25 else f[0] for f in top_margem]
        margens = [f[1]['margem'] for f in top_margem]
        cores = ['#27ae60' if m >= 0 else '#e74c3c' for m in margens]

        fig, ax = plt.subplots(figsize=(12, 6))
        bars = ax.barh(range(len(familias)), margens, color=cores, edgecolor='#2c3e50')
        ax.set_yticks(range(len(familias)))
        ax.set_yticklabels(familias)
        ax.invert_yaxis()
        ax.set_xlabel('Margem Total (R$)', fontsize=12, fontweight='bold')
        ax.set_title('Top 8 Famílias por Margem Total', fontsize=14, fontweight='bold')
        ax.axvline(x=0, color='black', linewidth=1)

        for i, v in enumerate(margens):
            cor = 'white' if margens[i] < 0 else 'black'
            ax.text(v + (5 if v >= 0 else -5), i, f'R$ {v:.0f}', va='center', ha='left' if v >= 0 else 'right', fontweight='bold', color=cor)

        plt.tight_layout()
        plt.savefig(os.path.join(PASTA_GRAFICOS, 'grafico_top_margem.png'), dpi=150, bbox_inches='tight')
        plt.close()
        print("  [OK] grafico_top_margem.png")

        por_tipo = analise_tipo(dados)
        tipos = list(por_tipo.keys())
        valores = [por_tipo[t]['valor'] for t in tipos]
        margens = [por_tipo[t]['margem'] for t in tipos]

        fig, ax = plt.subplots(figsize=(10, 6))
        x = np.arange(len(tipos))
        width = 0.35

        bars1 = ax.bar(x - width/2, valores, width, label='Valor Total', color='#3498db', edgecolor='#2c3e50')
        ax2 = ax.twinx()
        bars2 = ax2.bar(x + width/2, margens, width, label='Margem', color='#27ae60', edgecolor='#2c3e50')

        ax.set_xlabel('Tipo de Lente', fontsize=12, fontweight='bold')
        ax.set_ylabel('Valor Total (R$)', fontsize=12, fontweight='bold', color='#3498db')
        ax2.set_ylabel('Margem (R$)', fontsize=12, fontweight='bold', color='#27ae60')
        ax.set_xticks(x)
        ax.set_xticklabels(tipos, rotation=15, ha='right')
        ax.set_title('Análise por Tipo de Lente', fontsize=14, fontweight='bold')
        ax.legend(loc='upper left')
        ax2.legend(loc='upper right')

        plt.tight_layout()
        plt.savefig(os.path.join(PASTA_GRAFICOS, 'grafico_por_tipo.png'), dpi=150, bbox_inches='tight')
        plt.close()
        print("  [OK] grafico_por_tipo.png")

        por_material = analise_material(dados)
        materiais = list(por_material.keys())
        quantidades = [por_material[m]['qtd'] for m in materiais]

        fig, ax = plt.subplots(figsize=(10, 6))
        colors = ['#e74c3c', '#3498db', '#2ecc71', '#f39c12', '#9b59b6']
        wedges, texts, autotexts = ax.pie(quantidades, labels=materiais, autopct='%1.1f%%',
                                          colors=colors[:len(materiais)], explode=[0.02]*len(materiais))
        ax.set_title('Distribuição por Material', fontsize=14, fontweight='bold')

        plt.tight_layout()
        plt.savefig(os.path.join(PASTA_GRAFICOS, 'grafico_por_material.png'), dpi=150, bbox_inches='tight')
        plt.close()
        print("  [OK] grafico_por_material.png")

        bcg = analise_bcg(dados)
        quadrantes_count = Counter(d['quadrante'] for d in bcg.values())

        fig, ax = plt.subplots(figsize=(8, 8))
        colors = {'ESTRELA': '#2ecc71', 'VACA_LEITEIRA': '#3498db',
                  'OPORTUNIDADE': '#f39c12', 'ABACAXI': '#e74c3c'}
        labels = list(quadrantes_count.keys())
        sizes = list(quadrantes_count.values())
        pie_colors = [colors[q] for q in labels]

        wedges, texts, autotexts = ax.pie(sizes, labels=labels, autopct='%1.1f%%',
                                           colors=pie_colors, explode=[0.05]*len(labels),
                                           textprops={'fontsize': 11})
        ax.set_title('Distribuição BCG - Quadrantes', fontsize=14, fontweight='bold')

        plt.tight_layout()
        plt.savefig(os.path.join(PASTA_GRAFICOS, 'grafico_bcg.png'), dpi=150, bbox_inches='tight')
        plt.close()
        print("  [OK] grafico_bcg.png")

        fig, ax = plt.subplots(figsize=(10, 6))
        for quad, cor in colors.items():
            items = [(f, d) for f, d in bcg.items() if d['quadrante'] == quad]
            if items:
                ax.scatter([d['quantidade'] for f, d in items],
                          [d['margem'] for f, d in items],
                          s=200, c=cor, label=quad, alpha=0.7, edgecolors='black')

        ax.set_xlabel('Quantidade Vendida', fontsize=12, fontweight='bold')
        ax.set_ylabel('Margem Total (R$)', fontsize=12, fontweight='bold')
        ax.set_title('Matriz BCG - Visão Geral', fontsize=14, fontweight='bold')
        ax.legend()
        ax.grid(True, alpha=0.3)

        plt.tight_layout()
        plt.savefig(os.path.join(PASTA_GRAFICOS, 'grafico_bcg_dispersao.png'), dpi=150, bbox_inches='tight')
        plt.close()
        print("  [OK] grafico_bcg_dispersao.png")

        print("\n[INFO] Todos os gráficos exportados com sucesso!")

    except ImportError as e:
        print(f"\n[AVISO] Bibliotecas de gráfico não disponíveis: {e}")
        print("[INFO] Relatório textual exportado com sucesso!")

if __name__ == "__main__":
    import io
    from contextlib import redirect_stdout

    dados = carregar_dados()
    buffer = io.StringIO()
    with redirect_stdout(buffer):
        imprimir_relatorio(dados)
    relatorio = buffer.getvalue()
    print(relatorio)

    os.makedirs(os.path.dirname(RELATORIO_SAIDA), exist_ok=True)
    with open(RELATORIO_SAIDA, "w", encoding="utf-8") as arquivo:
        arquivo.write("# Relatório descritivo de vendas\n\n```text\n" + relatorio + "```\n")

    gerar_graficos(dados)
