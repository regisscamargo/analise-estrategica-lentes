"""
Mineração de Regras de Associação - Análise de Atributos de Lentes
Algoritmo Apriori simplificado (sem dependências externas)
"""

import json
from collections import defaultdict, Counter
from itertools import combinations

import os

CAMINHO_DADOS = os.environ.get("DADOS_VENDAS", os.path.join(os.path.dirname(__file__), "..", "data", "dados_vendas.json"))

def carregar_dados():
    with open(CAMINHO_DADOS, "r", encoding="utf-8") as f:
        return json.load(f)

def converter_para_transacoes(dados):
    transacoes = []
    for d in dados:
        itens = {
            f"Tipo={d['Tipo']}",
            f"Material={d['Material']}",
            f"Revestimento={d['Revestimento']}",
            f"Indice={d['Indice']}"
        }
        transacoes.append(itens)
    return transacoes

def calcular_suporte(transacoes, itemset):
    count = sum(1 for t in transacoes if itemset.issubset(t))
    return count / len(transacoes)

def encontrar_frequentes(transacoes, min_suporte, k=1):
    item_counts = defaultdict(int)
    for t in transacoes:
        for item in combinations(sorted(t), k):
            item_counts[frozenset(item)] += 1
    
    n = len(transacoes)
    frequentes = {}
    for itemset, count in item_counts.items():
        suporte = count / n
        if suporte >= min_suporte:
            frequentes[itemset] = suporte
    return frequentes

def gerar_regras(transacoes, frequentes, min_confianca):
    regras = []
    n = len(transacoes)
    
    for itemset, suporte_itemset in frequentes.items():
        if len(itemset) < 2:
            continue
        
        for i in range(1, len(itemset)):
            for antecedente in combinations(sorted(itemset), i):
                antecedente = frozenset(antecedente)
                consequente = itemset - antecedente
                
                if not consequente:
                    continue
                
                suporte_ant = calcular_suporte(transacoes, antecedente)
                suporte_consq = calcular_suporte(transacoes, consequente)
                
                if suporte_ant > 0:
                    confianca = suporte_itemset / suporte_ant
                else:
                    confianca = 0
                
                if suporte_consq > 0:
                    lift = confianca / suporte_consq
                else:
                    lift = 0
                
                if confianca >= min_confianca:
                    regras.append({
                        'antecedente': sorted(antecedente),
                        'consequente': sorted(consequente),
                        'suporte': suporte_itemset,
                        'confianca': confianca,
                        'lift': lift
                    })
    
    return sorted(regras, key=lambda x: x['lift'], reverse=True)

def formatar_itemset(itemset):
    return " + ".join(sorted(itemset))

def executar_mineracao(min_suporte=0.05, min_confianca=0.3):
    print("=" * 80)
    print("MINERAÇÃO DE REGRAS DE ASSOCIAÇÃO - ANÁLISE DE ATRIBUTOS DE LENTES")
    print("=" * 80)
    
    dados = carregar_dados()
    transacoes = converter_para_transacoes(dados)
    
    print(f"\n📊 RESUMO DA BASE")
    print(f"Total de transações: {len(transacoes)}")
    print(f"Período: Dezembro/2025 - Março/2026")
    print(f"Parâmetros: Suporte mínimo = {min_suporte:.0%}, Confiança mínima = {min_confianca:.0%}")
    
    print(f"\n🔍 ITEMSETS FREQUENTES (Suporte >= {min_suporte:.0%})")
    print("-" * 60)
    
    frequentes_k1 = encontrar_frequentes(transacoes, min_suporte, k=1)
    frequentes_k2 = encontrar_frequentes(transacoes, min_suporte, k=2)
    frequentes_k3 = encontrar_frequentes(transacoes, min_suporte, k=3)
    
    frequentes = {**frequentes_k1, **frequentes_k2, **frequentes_k3}
    
    print(f"\nItemsets frequentes encontrados: {len(frequentes)}")
    
    print(f"\n📋 TOP 15 ITEMSETS POR SUPORTE")
    print("-" * 60)
    top_frequentes = sorted(frequentes.items(), key=lambda x: x[1], reverse=True)[:15]
    for i, (itemset, suporte) in enumerate(top_frequentes, 1):
        count = int(suporte * len(transacoes))
        print(f"{i:2}. {formatar_itemset(itemset):<45} | Suporte: {suporte:.1%} ({count} ocorrências)")
    
    print(f"\n🔗 REGRAS DE ASSOCIAÇÃO (Confiança >= {min_confianca:.0%})")
    print("-" * 60)
    
    regras = gerar_regras(transacoes, frequentes, min_confianca)
    
    print(f"\nRegras encontradas: {len(regras)}")
    
    print(f"\n🏆 TOP 20 REGRAS POR LIFT")
    print("=" * 80)
    print(f"{'#':<3} {'SE':<35} {'ENTÃO':<25} {'Suporte':<10} {'Confiança':<10} {'Lift':<8}")
    print("-" * 80)
    
    for i, regra in enumerate(regras[:20], 1):
        ant = formatar_itemset(regra['antecedente'])
        cons = formatar_itemset(regra['consequente'])
        print(f"{i:<3} {ant:<35} {cons:<25} {regra['suporte']:<10.1%} {regra['confianca']:<10.1%} {regra['lift']:<8.2f}")
    
    print(f"\n📈 ANÁLISE POR CATEGORIA")
    print("=" * 80)
    
    regras_tipo = [r for r in regras if any('Tipo=' in i for i in r['antecedente'])]
    regras_material = [r for r in regras if any('Material=' in i for i in r['antecedente'])]
    
    print(f"\n🎯 Regras envolvendo TIPO:")
    for r in regras_tipo[:5]:
        ant = formatar_itemset(r['antecedente'])
        cons = formatar_itemset(r['consequente'])
        print(f"   {ant} → {cons} (Lift: {r['lift']:.2f})")
    
    print(f"\n🎯 Regras envolvendo MATERIAL:")
    for r in regras_material[:5]:
        ant = formatar_itemset(r['antecedente'])
        cons = formatar_itemset(r['consequente'])
        print(f"   {ant} → {cons} (Lift: {r['lift']:.2f})")
    
    print(f"\n" + "=" * 80)
    print("INTERPRETAÇÃO DAS MÉTRICAS:")
    print("-" * 80)
    print("• Suporte: Frequência com que os itens aparecem juntos nas transações")
    print("• Confiança: Probabilidade de o consequente ocorrer dado o antecedente")
    print("• Lift: Quanto o antecedente aumenta a probabilidade do consequente")
    print("  - Lift = 1: Independência")
    print("  - Lift > 1: Correlação positiva")
    print("  - Lift < 1: Correlação negativa")
    print("=" * 80)
    
    return regras, frequentes

if __name__ == "__main__":
    regras, frequentes = executar_mineracao(min_suporte=0.05, min_confianca=0.3)
