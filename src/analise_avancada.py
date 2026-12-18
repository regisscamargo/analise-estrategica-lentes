"""
==============================================================================
ANÁLISE AVANÇADA DE VENDAS - RELATÓRIO EXECUTIVO
==============================================================================

Implementação: Regis Camargo (colaboração técnica)
Propósito: Análise estratégica de portfólio de lentes em apoio a pesquisa de mestrado
Base de dados: dados_vendas.json

MÓDULOS DE ANÁLISE:
1. Filtros por período (mensal, trimestral, anual)
2. Filtros por família de produto
3. Filtros por tipo de lente
4. Filtros por material
5. Análise de sazonalidade
6. Análise de rentabilidade
7. Matriz BCG interativa
8. Rankings dinâmicos
"""

import json
import csv
from collections import defaultdict
from datetime import datetime, timedelta
from io import StringIO

import os

CAMINHO_DADOS = os.environ.get("DADOS_VENDAS", os.path.join(os.path.dirname(__file__), "..", "data", "dados_vendas.json"))

def carregar_dados():
    with open(CAMINHO_DADOS, "r", encoding="utf-8") as f:
        return json.load(f)

def analisar_faturamento_mensal(dados):
    """Análise de faturamento por mês"""
    mensal = defaultdict(lambda: {"valor": 0, "qtd": 0, "margem": 0})

    for d in dados:
        mes = d["Data_Venda"][:7]
        mensal[mes]["valor"] += d["Valor_Total"]
        mensal[mes]["qtd"] += d["Quantidade"]
        mensal[mes]["margem"] += d["Margem"]

    return dict(sorted(mensal.items()))

def analisar_por_familia(dados, familia=None):
    """Análise filtrada por família"""
    if familia:
        dados = [d for d in dados if familia in d["Familia"]]

    familias = defaultdict(lambda: {"valor": 0, "qtd": 0, "margem": 0, "itens": []})
    for d in dados:
        fam = d["Familia"]
        familias[fam]["valor"] += d["Valor_Total"]
        familias[fam]["qtd"] += d["Quantidade"]
        familias[fam]["margem"] += d["Margem"]
        familias[fam]["itens"].append(d)

    return dict(familias)

def analisar_por_tipo(dados, tipo=None):
    """Análise filtrada por tipo de lente"""
    if tipo:
        dados = [d for d in dados if d["Tipo"] == tipo]

    tipos = defaultdict(lambda: {"valor": 0, "qtd": 0, "margem": 0, "qtd_vendas": 0})
    for d in dados:
        t = d["Tipo"]
        tipos[t]["valor"] += d["Valor_Total"]
        tipos[t]["qtd"] += d["Quantidade"]
        tipos[t]["margem"] += d["Margem"]
        tipos[t]["qtd_vendas"] += 1

    for t in tipos:
        tipos[t]["ticket_medio"] = tipos[t]["valor"] / tipos[t]["qtd_vendas"] if tipos[t]["qtd_vendas"] > 0 else 0
        tipos[t]["margem_pct"] = (tipos[t]["margem"] / tipos[t]["valor"] * 100) if tipos[t]["valor"] > 0 else 0

    return dict(tipos)

def analisar_por_material(dados, material=None):
    """Análise filtrada por material"""
    if material:
        dados = [d for d in dados if d["Material"] == material]

    materiais = defaultdict(lambda: {"valor": 0, "qtd": 0, "margem": 0, "qtd_vendas": 0})
    for d in dados:
        m = d["Material"]
        materiais[m]["valor"] += d["Valor_Total"]
        materiais[m]["qtd"] += d["Quantidade"]
        materiais[m]["margem"] += d["Margem"]
        materiais[m]["qtd_vendas"] += 1

    for m in materiais:
        materiais[m]["ticket_medio"] = materiais[m]["valor"] / materiais[m]["qtd_vendas"] if materiais[m]["qtd_vendas"] > 0 else 0
        materiais[m]["margem_pct"] = (materiais[m]["margem"] / materiais[m]["valor"] * 100) if materiais[m]["valor"] > 0 else 0

    return dict(materiais)

def analisar_sazonalidade(dados):
    """Análise de sazonalidade por dia da semana e hora"""
    dias_semana = ["Segunda", "Terça", "Quarta", "Quinta", "Sexta", "Sábado", "Domingo"]
    saz = defaultdict(lambda: {"valor": 0, "qtd": 0, "vendas": 0})

    for d in dados:
        data = datetime.strptime(d["Data_Venda"], "%Y-%m-%d")
        dia = dias_semana[data.weekday()]
        saz[dia]["valor"] += d["Valor_Total"]
        saz[dia]["qtd"] += d["Quantidade"]
        saz[dia]["vendas"] += 1

    return dict(saz)

def matriz_bcg(dados, familia=None):
    """Calcula Matriz BCG detalhada"""
    if familia:
        dados = [d for d in dados if familia in d["Familia"]]

    familias = defaultdict(lambda: {"qtd": 0, "valor": 0, "margem": 0})
    for d in dados:
        fam = d["Familia"]
        familias[fam]["qtd"] += d["Quantidade"]
        familias[fam]["valor"] += d["Valor_Total"]
        familias[fam]["margem"] += d["Margem"]

    total_qtd = sum(f["qtd"] for f in familias.values())
    total_valor = sum(f["valor"] for f in familias.values())
    total_margem = sum(f["margem"] for f in familias.values())

    media_qtd = total_qtd / len(familias) if familias else 1
    media_margem_pct = (total_margem / total_valor * 100) if total_valor > 0 else 0

    bcg = {}
    for fam, f in familias.items():
        participacao = (f["qtd"] / total_qtd * 100) if total_qtd > 0 else 0
        margem_pct = (f["margem"] / f["valor"] * 100) if f["valor"] > 0 else 0

        if f["qtd"] >= media_qtd and margem_pct >= media_margem_pct:
            quadrante = "ESTRELA"
            prioridade = 1
        elif f["qtd"] >= media_qtd and margem_pct < media_margem_pct:
            quadrante = "VACA_LEITEIRA"
            prioridade = 2
        elif f["qtd"] < media_qtd and margem_pct >= media_margem_pct:
            quadrante = "OPORTUNIDADE"
            prioridade = 3
        else:
            quadrante = "ABACAXI"
            prioridade = 4

        bcg[fam] = {
            "qtd": f["qtd"],
            "valor": f["valor"],
            "margem": f["margem"],
            "margem_pct": margem_pct,
            "participacao": participacao,
            "quadrante": quadrante,
            "prioridade": prioridade
        }

    return bcg, total_qtd, total_valor, total_margem, media_qtd, media_margem_pct

def ranking_estrategico(dados):
    """Ranking estratégico综合评分"""
    familias = defaultdict(lambda: {"valor": 0, "qtd": 0, "margem": 0, "margem_pct": 0})

    for d in dados:
        fam = d["Familia"]
        familias[fam]["valor"] += d["Valor_Total"]
        familias[fam]["qtd"] += d["Quantidade"]
        familias[fam]["margem"] += d["Margem"]

    total_valor = sum(f["valor"] for f in familias.values())
    total_qtd = sum(f["qtd"] for f in familias.values())
    total_margem = sum(f["margem"] for f in familias.values())

    for fam, f in familias.items():
        f["participacao_valor"] = (f["valor"] / total_valor * 100) if total_valor > 0 else 0
        f["participacao_qtd"] = (f["qtd"] / total_qtd * 100) if total_qtd > 0 else 0
        f["margem_pct"] = (f["margem"] / f["valor"] * 100) if f["valor"] > 0 else 0

        score_vendas = f["participacao_valor"] * 0.4 + f["participacao_qtd"] * 0.3
        score_margem = max(0, f["margem_pct"]) * 0.3
        f["score_estrategico"] = score_vendas + score_margem

    return sorted(familias.items(), key=lambda x: x[1]["score_estrategico"], reverse=True)

def filtro_periodo(dados, data_inicio=None, data_fim=None):
    """Filtra dados por período"""
    if not data_inicio and not data_fim:
        return dados

    resultado = []
    for d in dados:
        data = datetime.strptime(d["Data_Venda"], "%Y-%m-%d")
        if data_inicio and datetime.strptime(data_inicio, "%Y-%m-%d") > data:
            continue
        if data_fim and datetime.strptime(data_fim, "%Y-%m-%d") < data:
            continue
        resultado.append(d)

    return resultado

def gerar_relatorio_completo(dados):
    """Gera relatório completo com todas as análises"""
    print("\n" + "=" * 80)
    print("RELATÓRIO EXECUTIVO - ANÁLISE DE VENDAS DE LENTES")
    print("=" * 80)

    total_qtd = sum(d["Quantidade"] for d in dados)
    total_valor = sum(d["Valor_Total"] for d in dados)
    total_margem = sum(d["Margem"] for d in dados)
    margem_pct_geral = (total_margem / total_valor * 100) if total_valor > 0 else 0

    print(f"\n📊 RESUMO EXECUTIVO")
    print("-" * 40)
    print(f"Total de unidades vendidas: {total_qtd:,}")
    print(f"Faturamento total: R$ {total_valor:,.2f}")
    print(f"Margem total: R$ {total_margem:,.2f} ({margem_pct_geral:.1f}%)")
    print(f"Ticket médio: R$ {total_valor / len(dados):,.2f}")

    print(f"\n📈 FATURAMENTO MENSAL")
    print("-" * 40)
    mensal = analisar_faturamento_mensal(dados)
    for mes, dados_mes in mensal.items():
        msg = f"{mes}: R$ {dados_mes['valor']:,.2f} | {dados_mes['qtd']} un | Margem: {dados_mes['margem']/dados_mes['valor']*100:.1f}%"
        print(f"  {msg}")

    print(f"\n🔍 ANÁLISE POR TIPO DE LENTE")
    print("-" * 40)
    por_tipo = analisar_por_tipo(dados)
    for tipo, dados_tipo in sorted(por_tipo.items(), key=lambda x: x[1]["valor"], reverse=True):
        print(f"  {tipo}:")
        print(f"    - Vendas: {dados_tipo['qtd']} un | Valor: R$ {dados_tipo['valor']:,.2f}")
        print(f"    - Margem: {dados_tipo['margem_pct']:.1f}% | Ticket médio: R$ {dados_tipo['ticket_medio']:.2f}")

    print(f"\n🔍 ANÁLISE POR MATERIAL")
    print("-" * 40)
    por_material = analisar_por_material(dados)
    for mat, dados_mat in sorted(por_material.items(), key=lambda x: x[1]["valor"], reverse=True):
        print(f"  {mat}:")
        print(f"    - Vendas: {dados_mat['qtd']} un | Valor: R$ {dados_mat['valor']:,.2f}")
        print(f"    - Margem: {dados_mat['margem_pct']:.1f}% | Ticket médio: R$ {dados_mat['ticket_medio']:.2f}")

    print(f"\n🎯 MATRIZ BCG")
    print("-" * 40)
    bcg, tot_qtd, tot_valor, tot_margem, med_qtd, med_margem = matriz_bcg(dados)
    quadrantes = {"ESTRELA": [], "VACA_LEITEIRA": [], "OPORTUNIDADE": [], "ABACAXI": []}
    for fam, dados_bcg in bcg.items():
        quadrantes[dados_bcg["quadrante"]].append((fam, dados_bcg))

    for quad_nome, items in quadrantes.items():
        print(f"\n  {quad_nome} ({len(items)} produtos):")
        for fam, db in items[:3]:
            print(f"    - {fam[:40]:<40} | Qtd: {db['qtd']:3} | Part: {db['participacao']:5.1f}% | Margem: {db['margem_pct']:6.1f}%")

    print(f"\n🏆 TOP 10 - RANKING ESTRATÉGICO")
    print("-" * 40)
    ranking = ranking_estrategico(dados)[:10]
    for i, (fam, dados_rank) in enumerate(ranking, 1):
        print(f"  {i:2}. {fam[:35]:<35} | Score: {dados_rank['score_estrategico']:6.1f} | Margem: {dados_rank['margem_pct']:6.1f}%")

    print("\n" + "=" * 80)

if __name__ == "__main__":
    dados = carregar_dados()
    gerar_relatorio_completo(dados)
