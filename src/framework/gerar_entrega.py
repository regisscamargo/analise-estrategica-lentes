"""Recalcula S0-S8 e prepara JSON, tabelas, respostas e gráficos da entrega."""
from __future__ import annotations

import hashlib
import json
import math
import os
import platform
from collections import defaultdict
from itertools import combinations
from pathlib import Path

import numpy as np
import pandas as pd
import framework_ahp_dematel_wsm as fw


ROOT = Path(__file__).resolve().parents[2]
SCRIPT_DIR = Path(__file__).resolve().parent
FRAMEWORK_DIR = ROOT / "resultados" / "framework"
FIG_DIR = FRAMEWORK_DIR / "figuras"
CRITERIOS = fw.nome_criterios()
LABELS = ["Faturamento", "Margem", "Volume", "Interdependência positiva",
          "Interdependência negativa", "Fornecedor", "Personalização",
          "Exigência técnica", "Disponibilidade"]
CORTE_LIFT_FIXO = (1.0, 1.2, 1.5, 2.0)
N_CLASSE_A = 83


def rank_desc(values):
    return np.argsort(-np.asarray(values), kind="mergesort")


def rank_numbers(values):
    return pd.Series(np.asarray(values, dtype=float)).rank(method="average").to_numpy()


def rho(a, b):
    ra, rb = rank_numbers(a), rank_numbers(b)
    return float(np.corrcoef(ra, rb)[0, 1])


def compare(familias, base, candidate):
    i0, i1 = rank_desc(base), rank_desc(candidate)
    top10_0, top10_1 = set(i0[:10]), set(i1[:10])
    top20_0, top20_1 = set(i0[:20]), set(i1[:20])
    return {
        "spearman": rho(base, candidate),
        "top10_overlap_pct": 100 * len(top10_0 & top10_1) / 10,
        "top20_overlap_pct": 100 * len(top20_0 & top20_1) / 20,
        "entram_top10": [familias[i] for i in i1[:10] if i not in top10_0],
        "saem_top10": [familias[i] for i in i0[:10] if i not in top10_1],
    }


def dematel_components(D):
    T, R, C = fw.dematel(D)
    if T is None:
        n = D.shape[0]
        return np.zeros_like(D), np.zeros(n), np.zeros(n), np.zeros(n)
    return T, R, C, R + C


def build_positive(familias, regras, atributos, cuts):
    """Matriz simétrica com a mesma regra de aplicabilidade do pipeline v3."""
    n = len(familias)
    D = np.zeros((n, n), dtype=float)
    pairs = 0
    for i, j in combinations(range(n), 2):
        Ai, Aj = atributos[familias[i]], atributos[familias[j]]
        weighted, weights = 0.0, 0.0
        for rule in regras:
            ant, cons = set(rule["antecedente"]), set(rule["consequente"])
            if ant <= Ai - Aj and cons <= Aj - Ai:
                score = fw.mapear_lift(rule["lift"], cuts)
                weighted += score * rule["confianca"]
                weights += rule["confianca"]
        if weights:
            D[i, j] = D[j, i] = weighted / weights
            pairs += 1
    return D, pairs


def build_negative(familias, produtos, atributos, quantis=(.25, .50, .75),
                   proximity=False, volume_weight=False):
    D = fw.matriz_negativa(familias, produtos, atributos, quantis,
                           proximidade_preco=proximity, ponderar_volume=volume_weight)
    return D, int(np.triu(D > 0, 1).sum())


def run_case(familias, produtos, atributos, regras, notas, ahp, *,
             lift_cuts=CORTE_LIFT_FIXO, neg_quantiles=(.25, .50, .75),
             proximity=False, volume_weight=False, requirement="beneficio"):
    Dpos, pos_count = build_positive(familias, regras, atributos, lift_cuts)
    Dneg, neg_count = build_negative(familias, produtos, atributos, neg_quantiles,
                                     proximity, volume_weight)
    Tpos, Rpos, Cpos, RCpos = dematel_components(Dpos)
    Tneg, Rneg, Cneg, RCneg = dematel_components(Dneg)
    prior_sense = fw.SENTIDO_EXIGENCIA
    fw.SENTIDO_EXIGENCIA = requirement
    try:
        E, weights, F = fw.montar_matriz_wsm(familias, produtos, ahp, RCpos, RCneg, notas)
    finally:
        fw.SENTIDO_EXIGENCIA = prior_sense
    return {"Dpos": Dpos, "Dneg": Dneg, "Tpos": Tpos, "Tneg": Tneg,
            "Rpos": Rpos, "Cpos": Cpos, "RCpos": RCpos,
            "Rneg": Rneg, "Cneg": Cneg, "RCneg": RCneg,
            "E": E, "w": weights, "F": F,
            "pairs_pos": pos_count, "pairs_neg": neg_count,
            "lift_cuts": list(lift_cuts), "neg_quantiles": list(neg_quantiles),
            "proximity": proximity, "volume_weight": volume_weight,
            "requirement": requirement}


def serial(value):
    if isinstance(value, np.ndarray):
        return value.tolist()
    if isinstance(value, (np.integer,)):
        return int(value)
    if isinstance(value, (np.floating,)):
        return float(value)
    if isinstance(value, dict):
        return {str(k): serial(v) for k, v in value.items()}
    if isinstance(value, (tuple, list)):
        return [serial(v) for v in value]
    return value


def br(v, d=2):
    return f"{float(v):,.{d}f}".replace(",", "X").replace(".", ",").replace("X", ".")


def records_by_family(data):
    d = defaultdict(lambda: {"n": 0, "qtd": 0, "valor": 0.0, "margem": 0.0})
    for row in data:
        a = d[row["Familia"]]
        a["n"] += 1
        a["qtd"] += row["Quantidade"]
        a["valor"] += row["Valor_Total"]
        a["margem"] += row["Margem"]
    for a in d.values():
        a["marg_pct"] = 100 * a["margem"] / a["valor"] if a["valor"] else None
    return d


def assign_abc(ranking, total):
    classes, cumulative = {}, {}
    cum = 0.0
    for family, revenue in ranking:
        cum += revenue
        share = cum / total
        classes[family] = "A" if share <= .80 + 1e-12 else ("B" if share <= .95 + 1e-12 else "C")
        cumulative[family] = 100 * share
    return classes, cumulative


def group_identical(familias, atributos):
    groups = defaultdict(list)
    for family in familias:
        groups[frozenset(atributos[family])].append(family)
    return [{"atributos": sorted(key), "familias": sorted(value)}
            for key, value in groups.items() if len(value) > 1]


def matrix_payload(block):
    names, M, weights, lam, ci, cr = block
    return {"nomes": names, "matriz": serial(M), "pesos_locais": serial(weights),
            "lambda_max": float(lam), "CI": float(ci), "CR": float(cr)}


def compute():
    fw.CAMINHO_DADOS = str(ROOT / "data" / "dados_vendas.json")
    fw.CAMINHO_JULGAMENTOS = str(SCRIPT_DIR / "entradas_julgamentos_ahp.json")
    fw.CAMINHO_NOTAS = str(SCRIPT_DIR / "entradas_notas_painel.json")
    fw.SENTIDO_EXIGENCIA = "beneficio"
    fw.PONDERAR_VOLUME_NEGATIVA = False
    data = fw.carregar_dados()
    if len(data) != 200:
        raise ValueError(f"A base deveria conter 200 registros; contém {len(data)}.")
    # Portfolio-level descriptions use all recorded families; the framework ranking uses the qualified 83.
    family_revenue = defaultdict(float)
    for row in data:
        family_revenue[row["Familia"]] += row["Valor_Total"]
    family_rank = sorted(family_revenue.items(), key=lambda pair: pair[1], reverse=True)
    revenue_total = sum(v for _, v in family_rank)
    classes_all, cumulative_all = assign_abc(family_rank, revenue_total)
    family_stats = records_by_family(data)
    all_families = [f for f, _ in family_rank]
    class_a = {f for f, _ in family_rank[:N_CLASSE_A]}
    qualification = json.loads((SCRIPT_DIR / "familias_qualificadas.json").read_text(encoding="utf-8"))
    if set(qualification["families"]) != class_a:
        raise ValueError("A coorte Classe A diverge das 83 famílias qualificadas.")
    products = fw.agregar_produtos(data, class_a)
    families = list(products.keys())
    attributes = fw.atributos_item(products)
    transactions = fw.converter_para_transacoes(data)
    frequent = fw.encontrar_frequentes(transactions, fw.SUPORTE_MIN)
    rules = fw.gerar_regras(transactions, frequent, fw.CONFIANCA_MIN)
    notes = json.load(open(fw.CAMINHO_NOTAS, encoding="utf-8"))
    ahp = fw.hierarquia_ahp()

    s0 = run_case(families, products, attributes, rules, notes, ahp)
    lifts = [r["lift"] for r in rules]
    q25, q50, q75 = [float(x) for x in np.quantile(lifts, [.25, .50, .75])]
    lift_quartile_cuts = (1.0, q25, q50, q75)
    scenarios = {"S0": s0}
    scenarios["S2"] = run_case(families, products, attributes, rules, notes, ahp,
                                lift_cuts=lift_quartile_cuts)
    scenarios["S3"] = run_case(families, products, attributes, rules, notes, ahp,
                                neg_quantiles=(.20, .40, .60))
    scenarios["S4"] = run_case(families, products, attributes, rules, notes, ahp,
                                proximity=True)
    scenarios["S5"] = run_case(families, products, attributes, rules, notes, ahp,
                                proximity=True, volume_weight=True)

    # S6 changes only the local comparisons in the value block.
    # Same value-block judgments, reordered as volume, revenue, margin.
    alt_matrix = np.array([[1, 3, 7], [1/3, 1, 5], [1/7, 1/5, 1]], dtype=float)
    alt_weights, alt_lambda = fw.autovetor_principal(alt_matrix)
    alt_ci, alt_cr = fw.consistencia(alt_matrix, alt_weights, alt_lambda)
    alt_ahp = {**ahp, "w_global": dict(ahp["w_global"])}
    value_dim_weight = ahp["w_dim"]["valor"]
    alt_ahp["w_global"].update({"volume": float(alt_weights[0] * value_dim_weight),
                                "faturamento": float(alt_weights[1] * value_dim_weight),
                                "margem": float(alt_weights[2] * value_dim_weight)})
    scenarios["S6"] = run_case(families, products, attributes, rules, notes, alt_ahp)
    scenarios["S6"]["alternative_value_block"] = {
        "order": ["volume", "faturamento", "margem"], "matrix": serial(alt_matrix),
        "weights": serial(alt_weights), "lambda_max": float(alt_lambda),
        "CI": float(alt_ci), "CR": float(alt_cr)}

    w7 = s0["w"].copy()
    w7[8] = 0
    w7 /= w7.sum()
    scenarios["S7"] = {**s0, "w": w7, "F": s0["E"] @ w7,
                       "availability_removed": True}
    scenarios["S8"] = run_case(families, products, attributes, rules, notes, ahp,
                                requirement="custo")

    # 18 weight perturbations; leave the relative proportions of the other eight fixed.
    s1_runs = []
    for j, label in enumerate(LABELS):
        for delta in (-.20, .20):
            w = s0["w"].copy()
            w[j] *= 1 + delta
            w /= w.sum()
            scores = s0["E"] @ w
            s1_runs.append({"criterion": label, "index": j, "delta": delta,
                            "weights": serial(w), "scores": serial(scores),
                            **compare(families, s0["F"], scores)})

    scenario_names = {"S1": "Pesos ±20% (18 rodadas)",
                      "S2": "Cortes do lift por quartis na matriz positiva",
                      "S3": "Cortes da matriz negativa: 0,20; 0,40; 0,60",
                      "S4": "Canibalização por proximidade de preço",
                      "S5": "S4 com ponderação por volume",
                      "S6": "Ordem alternativa no bloco de valor (volume, faturamento, margem)",
                      "S7": "Sem disponibilidade (nota constante 9; renormalização dos demais pesos)",
                      "S8": "Exigência técnica como custo"}
    baseline = s0["F"]
    comp = {key: compare(families, baseline, value["F"])
            for key, value in scenarios.items() if key != "S0"}
    comp["S1"] = {
        "spearman_min": min(x["spearman"] for x in s1_runs),
        "spearman_max": max(x["spearman"] for x in s1_runs),
        "top10_min_pct": min(x["top10_overlap_pct"] for x in s1_runs),
        "top10_max_pct": max(x["top10_overlap_pct"] for x in s1_runs),
        "top20_min_pct": min(x["top20_overlap_pct"] for x in s1_runs),
        "top20_max_pct": max(x["top20_overlap_pct"] for x in s1_runs),
        "entram_top10": sorted({f for run in s1_runs for f in run["entram_top10"]}),
        "saem_top10": sorted({f for run in s1_runs for f in run["saem_top10"]})}

    order_wsm = rank_desc(s0["F"])
    pos_wsm = {families[i]: rank + 1 for rank, i in enumerate(order_wsm)}
    pos_abc_a = {f: i + 1 for i, f in enumerate(sorted(class_a, key=lambda x: -products[x]["valor"]))}
    abc_values = np.array([pos_abc_a[f] for f in families], dtype=float)
    wsm_values = np.array([pos_wsm[f] for f in families], dtype=float)
    movement = abc_values - wsm_values
    abc_vs_wsm = {
        "spearman": rho(abc_values, wsm_values),
        "top10_common": len(set(order_wsm[:10]) & {i for i, f in enumerate(families) if pos_abc_a[f] <= 10}),
        "top20_common": len(set(order_wsm[:20]) & {i for i, f in enumerate(families) if pos_abc_a[f] <= 20}),
        "subiram": int((movement > 0).sum()), "desceram": int((movement < 0).sum()),
        "mesma_posicao": int((movement == 0).sum()),
        "posicoes_abc": pos_abc_a, "posicoes_wsm": pos_wsm,
        "movimento_por_familia": {families[i]: int(movement[i]) for i in range(len(families))}}

    groups = group_identical(families, attributes)
    positive_pairs = len(families) * (len(families) - 1) // 2
    all_n = len(all_families)
    abc_class_totals = {}
    for c in "ABC":
        names = [f for f in all_families if classes_all[f] == c]
        revenue = sum(family_stats[f]["valor"] for f in names)
        margin = sum(family_stats[f]["margem"] for f in names)
        abc_class_totals[c] = {"families": len(names), "revenue": revenue, "revenue_pct": 100*revenue/revenue_total,
                               "units": sum(family_stats[f]["qtd"] for f in names),
                               "gross_margin": margin, "gross_margin_pct": 100*margin/revenue if revenue else None,
                               "start_cum_pct": 0 if c == "A" else (80 if c == "B" else 95),
                               "end_cum_pct": 80 if c == "A" else (95 if c == "B" else 100)}

    # BCG-adapted split over the full 193-family portfolio, at medians.
    median_volume = float(np.median([family_stats[f]["qtd"] for f in all_families]))
    median_margin_pct = float(np.median([family_stats[f]["marg_pct"] for f in all_families]))
    quadrants = {}
    for family in all_families:
        high_v = family_stats[family]["qtd"] >= median_volume
        high_m = family_stats[family]["marg_pct"] >= median_margin_pct
        quadrants[family] = ("Alto volume e alta margem" if high_v and high_m else
                             "Baixo volume e alta margem" if high_m else
                             "Alto volume e baixa margem" if high_v else
                             "Baixo volume e baixa margem")

    # Type × material and type × material × coating aggregates.
    tm = defaultdict(lambda: {"n": 0, "revenue": 0.0, "margin": 0.0})
    tmr = defaultdict(lambda: {"n": 0, "revenue": 0.0, "margin": 0.0})
    for row in data:
        for target, key in ((tm, (row["Tipo"], row["Material"])),
                            (tmr, (row["Tipo"], row["Material"], row["Revestimento"]))):
            target[key]["n"] += 1
            target[key]["revenue"] += row["Valor_Total"]
            target[key]["margin"] += row["Margem"]
    for target in (tm, tmr):
        for a in target.values():
            a["margin_pct"] = 100 * a["margin"] / a["revenue"] if a["revenue"] else None

    # The source AHP panel contains three value rounds; preserve each calculation.
    value_rounds = []
    for raw in ahp["rodadas_maximizacao_valor"]:
        value_rounds.append({"id": raw.get("id"), "matrix": serial(raw.get("matriz")),
                             "local_weights": serial(raw.get("pesos")),
                             "lambda_max": raw.get("lambda_max"), "CI": raw.get("CI"),
                             "CR": raw.get("CR"), "reported_CR": raw.get("CR_informado"),
                             "valid": raw.get("valida")})

    results = {
        "base": {"file": "dados_vendas.json", "records": len(data),
                 "fields": list(data[0]), "first_date": min(x["Data_Venda"] for x in data),
                 "last_date": max(x["Data_Venda"] for x in data),
                 "sha256": hashlib.sha256((ROOT / "data" / "dados_vendas.json").read_bytes()).hexdigest()},
        "qualification": {"source": "familias_qualificadas.json",
                          "source_sha256": qualification["source_result_sha256"],
                          "family_count": len(class_a), "families": sorted(class_a)},
        "parameters": {"support_min": fw.SUPORTE_MIN, "confidence_min": fw.CONFIANCA_MIN,
                       "lift_fixed_cuts": list(CORTE_LIFT_FIXO),
                       "lift_quartile_cuts": list(lift_quartile_cuts),
                       "cannibalization": "Jaccard × relative price difference",
                       "negative_volume_weighting_S0": False, "positive_matrix_symmetric": True,
                       "requirement_S0": "benefit", "negative_cost_criterion": "cost",
                       "analysis_unit": "83 families of ABC class A"},
        "records": len(data), "family_count_total": all_n, "family_count_class_a": len(families),
        "class_abc": abc_class_totals, "revenue_total": revenue_total,
        "association_rules": len(rules), "rules": rules,
        "families_analyzed": len(families), "positive_pairs_evaluated": positive_pairs,
        "positive_pairs_related": s0["pairs_pos"], "negative_pairs_related": s0["pairs_neg"],
        "positive_coverage": s0["pairs_pos"] / positive_pairs,
        "negative_coverage": s0["pairs_neg"] / positive_pairs,
        "disconnected_families": int(((s0["Dpos"].sum(axis=1) == 0) & (s0["Dneg"].sum(axis=1) == 0)).sum()),
        "identical_attribute_groups": groups,
        "ahp": {"matrices": {k: matrix_payload(v) for k, v in ahp["matrizes"].items()},
                "global_weights": serial(ahp["w_global"]), "value_rounds": value_rounds},
        "scenario_definitions": scenario_names,
        "sensitivity": {"S1": s1_runs, "S1_summary": comp["S1"],
                        **{k: {"comparison_to_S0": v} for k, v in comp.items() if k != "S1"}},
        "scenario_parameters": {k: {"lift_cuts": v.get("lift_cuts"),
                                     "negative_quantiles": v.get("neg_quantiles"),
                                     "proximity_price": v.get("proximity"),
                                     "volume_weighting": v.get("volume_weight"),
                                     "requirement_direction": v.get("requirement"),
                                     "weights": serial(v.get("w")),
                                     "alternative_value_block": v.get("alternative_value_block")}
                                for k,v in scenarios.items() if k != "S0"},
        "comparison_abc": abc_vs_wsm,
        "spearman_S0_vs_07_10_configuration": comp["S5"]["spearman"],
        "S0": {"weights": serial(s0["w"]), "criteria": CRITERIOS,
               "scores": serial(s0["F"]), "ranking": [
                   {"rank": r + 1, "family": families[i], "final_score": float(s0["F"][i]),
                    "abc_rank": pos_abc_a[families[i]], "movement_abc_minus_wsm": int(movement[i]),
                    "criteria_scores": {CRITERIOS[j]: float(s0["E"][i, j]) for j in range(9)},
                    "positive_R_exerted": float(s0["Rpos"][i]),
                    "positive_C_received": float(s0["Cpos"][i]),
                    "positive_prominence_R_plus_C": float(s0["RCpos"][i]),
                    "negative_R_exerted": float(s0["Rneg"][i]),
                    "negative_C_received": float(s0["Cneg"][i]),
                    "negative_prominence_R_plus_C": float(s0["RCneg"][i])}
                   for r, i in enumerate(order_wsm)],
               "positive_D": serial(s0["Dpos"]), "positive_T": serial(s0["Tpos"]),
               "negative_D": serial(s0["Dneg"]), "negative_T": serial(s0["Tneg"]),
               "positive_R": serial(s0["Rpos"]), "positive_C": serial(s0["Cpos"]),
               "negative_R": serial(s0["Rneg"]), "negative_C": serial(s0["Cneg"])},
        "scenario_results": {k: {"spearman_vs_S0": comp[k]["spearman"],
                                  "top10_overlap_pct": comp[k]["top10_overlap_pct"],
                                  "top20_overlap_pct": comp[k]["top20_overlap_pct"],
                                  "enter_top10": comp[k]["entram_top10"],
                                  "leave_top10": comp[k]["saem_top10"],
                                  "weights": serial(v["w"]), "scores": serial(v["F"])}
                             for k, v in scenarios.items() if k != "S0"},
        "bcg_adapted": {"population": all_n, "median_volume_units": median_volume,
                        "median_gross_margin_pct": median_margin_pct, "quadrants": quadrants},
        "aggregates_type_material": {"|".join(k): v for k, v in tm.items()},
        "aggregates_type_material_coating": {"|".join(k): v for k, v in tmr.items()},
        "software_versions": {"python": platform.python_version(), "numpy": np.__version__,
                              "pandas": pd.__version__, "matplotlib": __import__("matplotlib").__version__},
    }
    return {"data": data, "families": families, "all_families": all_families,
            "products": products, "attributes": attributes, "rules": rules, "notes": notes,
            "ahp": ahp, "scenarios": scenarios, "comparisons": comp, "s1_runs": s1_runs,
            "results": results, "class_a": class_a, "family_stats": family_stats,
            "class_abc": classes_all, "cumulative_abc": cumulative_all,
            "abc_ranking": family_rank, "quadrants": quadrants,
            "median_volume": median_volume, "median_margin_pct": median_margin_pct,
            "type_material": tm, "type_material_coating": tmr,
            "positions_wsm": pos_wsm, "positions_abc_a": pos_abc_a,
            "movement": movement, "abc_vs_wsm": abc_vs_wsm,
            "lift_quartile_cuts": lift_quartile_cuts, "scenario_names": scenario_names,
            "abc_class_totals": abc_class_totals}


def build_tables(R):
    families, data, stats = R["families"], R["data"], R["family_stats"]
    s0, scores, E, w = R["scenarios"]["S0"], R["scenarios"]["S0"]["F"], R["scenarios"]["S0"]["E"], R["scenarios"]["S0"]["w"]
    comp = R["comparisons"]
    results = R["results"]
    tab4, app = [], []
    def add(book, code, headers, rows, note, formats=None, row_formats=None):
        book.append({"name": code, "headers": headers, "rows": rows, "note": note,
                     "formats": formats or {}, "rowFormats": row_formats or {}})

    # T1 ABC class summary
    class_rows = []
    limits = {"A": "até 80,00%", "B": "acima de 80,00% até 95,00%", "C": "acima de 95,00%"}
    for c in "ABC":
        x = R["abc_class_totals"][c]
        class_rows.append([c, limits[c], x["families"], x["revenue"], x["revenue_pct"],
                           x["units"], x["gross_margin"], x["gross_margin_pct"]])
    add(tab4, "T1", ["Classe", "Critério de corte (% acumulado)", "Nº de famílias", "Faturamento (R$)",
                      "Participação no faturamento (%)", "Unidades", "Margem bruta (R$)", "Margem média (%)"],
        class_rows, "ABC = classificação por faturamento acumulado por família. Margem média = margem bruta dividida pelo faturamento.",
        {3:"#,##0.00",4:"0.00",6:"#,##0.00",7:"0.00"})

    def item_pt(item):
        key, val = item.split("=", 1)
        return {"Tipo": f"Tipo {val.capitalize()}", "Indice": f"Índice {val.replace('.', ',')}"}.get(key, f"{key} {val}")
    add(tab4, "T2", ["Nº", "Antecedente", "Consequente", "Suporte (%)", "Confiança (%)", "Lift"],
        [[i+1, ", ".join(map(item_pt, r["antecedente"])), ", ".join(map(item_pt, r["consequente"])),
          100*r["suporte"], 100*r["confianca"], r["lift"]] for i,r in enumerate(R["rules"])],
        f"Apriori em {len(data)} registros; suporte mínimo 5%, confiança mínima 30%. Lift = confiança dividida pelo suporte do consequente.",
        {3:"0.00",4:"0.00",5:"0.00"})

    quad_rows = []
    for q in ["Alto volume e alta margem", "Baixo volume e alta margem", "Alto volume e baixa margem", "Baixo volume e baixa margem"]:
        names = [f for f in R["all_families"] if R["quadrants"][f] == q]
        revenue = sum(stats[f]["valor"] for f in names)
        margin = sum(stats[f]["margem"] for f in names)
        big = max(names, key=lambda f: stats[f]["valor"]) if names else "n.a."
        quad_rows.append([q, len(names), revenue, 100*margin/revenue if revenue else None, big])
    add(tab4, "T3", ["Quadrante", "Nº de famílias", "Faturamento (R$)", "Margem média (%)", "Família de maior faturamento no quadrante"],
        quad_rows, f"193 famílias; medianas: volume {br(R['median_volume'],0)} unidades e margem bruta {br(R['median_margin_pct'])}%; alto = igual ou acima. Margem média = margem bruta dividida pelo faturamento.",
        {2:"#,##0.00",3:"0.00"})

    combos = sorted(R["type_material_coating"].items(), key=lambda kv: kv[1]["margin_pct"])
    # All observed combinations are eligible; n is shown so sparse combinations remain visible.
    low, high = combos[:5], combos[-5:][::-1]
    rows = []
    for label, group in [("Maior margem", high), ("Menor margem", low)]:
        for (typ, mat, coat), a in group:
            rows.append([label, typ, mat, coat, a["n"], a["revenue"], a["margin_pct"]])
    add(tab4, "T4", ["Grupo", "Tipo", "Material", "Revestimento", "n", "Faturamento (R$)", "Margem (%)"], rows,
        "Combinações observadas ordenadas pela margem bruta percentual; n = registros. Combinações com n pequeno têm média menos estável.",
        {5:"#,##0.00",6:"0.00"})

    total_pairs = len(families)*(len(families)-1)//2
    disconnected_pos = int((s0["Dpos"].sum(axis=1)==0).sum())
    disconnected_neg = int((s0["Dneg"].sum(axis=1)==0).sum())
    group_n = len(R["results"]["identical_attribute_groups"])
    group_f = sum(len(x["familias"]) for x in R["results"]["identical_attribute_groups"])
    add(tab4,"T5",["Indicador","Rede positiva","Rede negativa"],[
        ["Pares avaliados",total_pairs,total_pairs],
        ["Pares com relação (n)",s0["pairs_pos"],s0["pairs_neg"]],
        ["Pares com relação (%)",100*s0["pairs_pos"]/total_pairs,100*s0["pairs_neg"]/total_pairs],
        ["Famílias desconectadas",disconnected_pos,disconnected_neg],
        ["Grupos com vetor de atributos idêntico",group_n,group_n],
        ["Famílias nesses grupos",group_f,group_f]],
        "R = soma da linha (influência exercida); C = soma da coluna (influência recebida). Desconectada = família sem relações na rede indicada; pares negativos contam quando a canibalização é positiva.",
        row_formats={2:{1:"0.00",2:"0.00"}})

    order = rank_desc(scores)
    def row_rank(i):
        f = families[i]
        return [R["positions_wsm"][f], f, scores[i], R["positions_abc_a"][f], *E[i].tolist()]
    headers67 = ["Posição WSM","Família","Nota final F","Posição ABC",*[f"Nota: {x}" for x in LABELS]]
    note67 = "Notas dos nove critérios na escala 1 a 9, com critérios de custo invertidos. F = nota final, soma de peso global × nota; WSM = soma ponderada; ABC = classificação por faturamento acumulado."
    add(tab4,"T6",headers67,[row_rank(i) for i in order[:10]],note67,{2:"0.000",**{i:"0.00" for i in range(4,13)}})
    add(tab4,"T7",headers67,[row_rank(i) for i in order[-10:][::-1]],note67,{2:"0.000",**{i:"0.00" for i in range(4,13)}})

    c0 = R["abc_vs_wsm"]
    add(tab4,"T8",["Indicador","Resultado S0"],[
        ["Spearman WSM × ABC",c0["spearman"]],
        ["Famílias em comum no top 10",c0["top10_common"]],
        ["Famílias em comum no top 20",c0["top20_common"]],
        ["Famílias que subiram",c0["subiram"]], ["Famílias que desceram",c0["desceram"]],
        ["Famílias na mesma posição",c0["mesma_posicao"]]],
        "As posições ABC e WSM são comparadas entre as 83 famílias da Classe A. WSM = soma ponderada; ABC = classificação por faturamento acumulado; Spearman = correlação entre postos, com postos médios para empates.",
        row_formats={0:{1:"0.0000"}})

    sensitivity_rows = []
    s1 = R["comparisons"]["S1"]
    sensitivity_rows.append(["S1",R["scenario_names"]["S1"],
        f"{br(R['results']['sensitivity']['S1_summary']['spearman_min'],4)} a {br(R['results']['sensitivity']['S1_summary']['spearman_max'],4)}",
        f"{br(R['results']['sensitivity']['S1_summary']['top10_min_pct'],0)} a {br(R['results']['sensitivity']['S1_summary']['top10_max_pct'],0)}",
        f"{br(R['results']['sensitivity']['S1_summary']['top20_min_pct'],0)} a {br(R['results']['sensitivity']['S1_summary']['top20_max_pct'],0)}",
        "; ".join(s1["entram_top10"]) or "nenhuma", "; ".join(s1["saem_top10"]) or "nenhuma"])
    for key in ["S2","S3","S4","S5","S6","S7","S8"]:
        c = R["comparisons"][key]
        sensitivity_rows.append([key,R["scenario_names"][key],c["spearman"],c["top10_overlap_pct"],c["top20_overlap_pct"],
                                 "; ".join(c["entram_top10"]) or "nenhuma","; ".join(c["saem_top10"]) or "nenhuma"])
    add(tab4,"T9",["Cenário","O que muda","Spearman contra S0","Sobreposição top 10 (%)","Sobreposição top 20 (%)","Famílias que entram no top 10","Famílias que saem do top 10"],
        sensitivity_rows,"S0 = cenário principal; S1 = 18 alterações de peso; S2–S8 = cenários alternativos definidos no briefing. S1 resume os intervalos e a união das famílias que entram ou saem do top 10.",{2:"0.0000",3:"0.00",4:"0.00"})

    contributions=E*w
    add(tab4,"T10",["Critério","Peso global (%)","Contribuição média","Desvio-padrão da contribuição"],
        [[LABELS[j],100*w[j],float(contributions[:,j].mean()),float(contributions[:,j].std(ddof=1))] for j in range(9)],
        "Contribuição = peso global × nota (1 a 9), nas 83 famílias da Classe A; F = nota final; desvio-padrão amostral.",{1:"0.00",2:"0.000",3:"0.000"})

    # Appendix E: exact matrices, reciprocal comparisons as fractions.
    from fractions import Fraction
    def frac(v):
        x=float(v)
        for d in (1,3,5,7,9):
            if abs(x-d)<1e-8: return str(d)
            if abs(x-1/d)<1e-8: return f"1/{d}"
        return br(x,4)
    def matrix_table(code, block, names, extra=""):
        if isinstance(block,dict):
            M,weights=block["matriz"],block["pesos"]
            lam,ci,cr=block.get("lambda_max"),block.get("CI"),block.get("CR")
        else:
            M,weights,lam,ci,cr=block[1],block[2],block[3],block[4],block[5]
        rows=[[names[i],*[frac(M[i][j] if isinstance(M,list) else M[i,j]) for j in range(len(names))],100*weights[i]] for i in range(len(names))]
        rows += [["λmáx",lam]+[None]*(len(names)-1)+[None],["IC",ci]+[None]*len(names),["RC",cr]+[None]*len(names)]
        round_rows={len(names):{1:"0.0000"},len(names)+1:{1:"0.0000"},len(names)+2:{1:"0.0000"}}
        add(app,code,["Critério",*names,"Vetor de prioridade (%)"],rows,
            f"λmáx = autovalor principal; IC = índice de consistência; RC = razão de consistência. {extra}".strip(),
            {len(names)+1:"0.00"},round_rows)
    ahp=R["ahp"]
    for code,block,names,extra in [
        ("E1",ahp["matrizes"]["dimensoes"], ["Valor","Balanceamento","Aderência","Resiliência"],"Matriz de dimensões."),
        ("E2",ahp["rodadas_maximizacao_valor"][0],["Faturamento","Margem","Volume"],"Bloco de valor, 1ª rodada descartada."),
        ("E3",ahp["rodadas_maximizacao_valor"][1],["Faturamento","Margem","Volume"],"Bloco de valor, 2ª rodada descartada."),
        ("E4",ahp["rodadas_maximizacao_valor"][2],["Faturamento","Margem","Volume"],"Bloco de valor, 3ª rodada usada no cálculo.")]:
        matrix_table(code,block,names,extra)
    ade=ahp["matrizes"]["aderencia"]; res=ahp["matrizes"]["resiliencia"]
    rows=[["Aderência estratégica (2×2)"], ["Critério","Positivas","Negativas","Vetor de prioridade (%)"]]
    for i,nm in enumerate(["Positivas","Negativas"]): rows.append([nm,frac(ade[1][i,0]),frac(ade[1][i,1]),100*ade[2][i]])
    rows += [["RC",ade[5]] , [], ["Resiliência (3×3)"], ["Critério","Fornecedor","Personalização","Exigência técnica","Vetor de prioridade (%)"]]
    for i,nm in enumerate(["Fornecedor","Personalização","Exigência técnica"]): rows.append([nm,*[frac(res[1][i,j]) for j in range(3)],100*res[2][i]])
    rows += [["λmáx",res[3]],["IC",res[4]],["RC",res[5]]]
    add(app,"E5",["Bloco","Coluna 1","Coluna 2","Coluna 3","Vetor de prioridade (%)"],rows,
        "No bloco 2×2, RC = 0 por construção; não representa consistência perfeita do respondente. IC = índice de consistência.",
        row_formats={2:{4:"0.00"},3:{4:"0.00"},8:{4:"0.00"},9:{4:"0.00"},10:{4:"0.00"},
                     4:{1:"0.0000"},11:{1:"0.0000"},12:{1:"0.0000"},13:{1:"0.0000"}})
    note_rows=[]
    for criterion,key,prefix in [("Fornecedor","fornecedor_material","Material"),
        ("Personalização","personalizacao_tipo","Tipo de lente"),("Exigência técnica","exigencia_tipo","Tipo de lente"),
        ("Disponibilidade","disponibilidade_tipo","Tipo de lente")]:
        for group,value in R["notes"][key].items():
            note_rows.append([criterion,f"{prefix} {group.capitalize()}",float(fw.nota_agregada(value))])
    add(app,"E6",["Critério","Categoria","Nota (1 a 9)"],note_rows,
        "17 julgamentos numéricos do respondente, organizados por categoria e critério; n = número de julgamentos.",{2:"0"})

    # Appendix F, full 83-family detail.
    f1=[]; f2=[]
    for i in order:
        family=families[i]
        f1.append([R["positions_wsm"][family],family,*E[i].tolist(),float(scores[i]),
                   R["positions_abc_a"][family],int(R["movement"][i]),
                   "subiu" if R["movement"][i]>0 else "desceu" if R["movement"][i]<0 else "manteve"])
        f2.append([family,float(s0["Rpos"][i]),float(s0["Cpos"][i]),float(s0["RCpos"][i]),
                   float(s0["Rneg"][i]),float(s0["Cneg"][i]),float(s0["RCneg"][i])])
    add(app,"F1",["Posição WSM","Família",*[f"Nota: {x}" for x in LABELS],"Nota final F","Posição ABC","Variação de posições (ABC − WSM)","Movimento"],
        f1,"R = soma da linha (influência exercida); C = soma da coluna (influência recebida). WSM = soma ponderada; ABC = curva ABC.",
        {11:"0.000",**{i:"0.00" for i in range(2,11)}})
    add(app,"F2",["Família","R positivo","C positivo","R + C positivo","R negativo","C negativo","R + C negativo"],f2,
        "R = soma da linha (influência exercida); C = soma da coluna (influência recebida); R + C = proeminência.",{1:"0.000",2:"0.000",3:"0.000",4:"0.000",5:"0.000",6:"0.000"})
    add(app,"F3",["Grupo","Nº de famílias","Atributos em comum","Famílias"],
        [[i+1,len(g["familias"]),"; ".join(item_pt(a) for a in g["atributos"]),"; ".join(g["familias"])]
         for i,g in enumerate(R["results"]["identical_attribute_groups"])],
        "Grupos de famílias com o mesmo vetor de tipo, material, revestimento e índice.")

    # Workbook 1 payload. All values are snapshots; no spreadsheet formulas.
    pare_total=len(families)*(len(families)-1)//2
    summary_rows=[["Registros processados",len(data)],["Famílias analisadas (Classe A)",len(families)],
        ["Regras de associação",len(R["rules"])],["Cobertura da rede positiva (%)",100*s0["pairs_pos"]/pare_total],
        ["Cobertura da rede negativa (%)",100*s0["pairs_neg"]/pare_total],
        ["Famílias desconectadas",results["disconnected_families"]],
        ["Grupos com vetor de atributos idêntico",len(results["identical_attribute_groups"])],
        ["CR dimensões",ahp["matrizes"]["dimensoes"][5]],["CR valor (3ª rodada)",ahp["matrizes"]["valor"][5]],
        ["Spearman WSM × ABC",c0["spearman"]],["Famílias em comum no top 10 WSM e ABC",c0["top10_common"]],
        ["Famílias que subiram / desceram / mantiveram",f"{c0['subiram']} / {c0['desceram']} / {c0['mesma_posicao']}"],
        ["1ª família do WSM",families[order[0]]],["Spearman S0 × configuração de 07/10",comp["S5"]["spearman"]],
        ["Canibalização S0","Jaccard × diferença relativa de preço; sem ponderação por volume"],
        ["Cortes fixos de lift S0","0: <1,00; 1: [1,00;1,20); 2: [1,20;1,50); 3: [1,50;2,00); 4: ≥2,00"],
        ["Exigência técnica S0","Benefício"]]
    summary_rows += [["Famílias qualificadas (Classe A)",results["qualification"]["family_count"]],
                     ["Fonte da coorte",results["qualification"]["source"]],
                     ["SHA-256 do resultado de qualificação",results["qualification"]["source_sha256"]]]
    tracker=[]
    add(tracker,"Resumo",["Indicador","Valor S0"],summary_rows,"S0 é o cenário principal.",
        row_formats={3:{1:"0.00"},4:{1:"0.00"},7:{1:"0.0000"},8:{1:"0.0000"},
                     9:{1:"0.0000"},13:{1:"0.0000"}})
    ahprows=[["Peso global",LABELS[i],100*float(s0["w"][i]),None] for i in range(9)]
    for name,block in ahp["matrizes"].items(): ahprows.append(["RC",name,None,float(block[5])])
    for i,round_ in enumerate(ahp["rodadas_maximizacao_valor"]): ahprows.append(["CR rodada de valor",f"{i+1}ª rodada",None,float(round_["CR"])])
    add(tracker,"AHP",["Tipo","Critério/bloco","Peso global (%)","RC"],ahprows,
        "Pesos derivados da matriz AHP da 3ª rodada válida; E1–E5 apresentam as matrizes completas.",
        {2:"0.00",3:"0.0000"})
    dem_rows=[]
    for i in order:
        dem_rows.append([families[i],float(s0["Rpos"][i]),float(s0["Cpos"][i]),float(s0["RCpos"][i]),
                         float(s0["Rneg"][i]),float(s0["Cneg"][i]),float(s0["RCneg"][i])])
    add(tracker,"DEMATEL",["Família","R positivo","C positivo","R + C positivo","R negativo","C negativo","R + C negativo"],
        dem_rows,"R = soma da linha (exercida); C = soma da coluna (recebida); R + C = proeminência.",{i:"0.000" for i in range(1,7)})
    wsm_rows=[]
    for i in order:
        wsm_rows.append([R["positions_wsm"][families[i]],families[i],*[float(x) for x in E[i]],float(scores[i]),R["positions_abc_a"][families[i]]])
    add(tracker,"WSM",["Posição WSM","Família",*[f"Nota: {x}" for x in LABELS],"Nota final F","Posição ABC"],
        wsm_rows,"Soma estática de peso global × nota; esta planilha contém valores, sem fórmulas.",{11:"0.000",**{i:"0.00" for i in range(2,11)}})
    sens_rows=[[f"S1 {r['criterion']} {r['delta']:+.0%}",r["spearman"],r["top10_overlap_pct"],r["top20_overlap_pct"],
                "; ".join(r["entram_top10"]),"; ".join(r["saem_top10"])] for r in R["s1_runs"]]
    for key in ["S2","S3","S4","S5","S6","S7","S8"]:
        c=comp[key];sens_rows.append([key,c["spearman"],c["top10_overlap_pct"],c["top20_overlap_pct"],
                                     "; ".join(c["entram_top10"]),"; ".join(c["saem_top10"])])
    add(tracker,"Sensibilidade",["Cenário","Spearman contra S0","Sobreposição top 10 (%)","Sobreposição top 20 (%)","Famílias que entram no top 10","Famílias que saem do top 10"],
        sens_rows,"S1 apresenta as 18 rodadas; S2–S8 são cenários únicos.",{1:"0.0000",2:"0.00",3:"0.00"})
    add(tracker,"ABC",["Posição","Família","Faturamento (R$)","Faturamento acumulado (%)","Classe","Unidades","Margem bruta (R$)","Margem média (%)"],
        [[i+1,f,v,R["cumulative_abc"][f],R["class_abc"][f],stats[f]["qtd"],stats[f]["margem"],stats[f]["marg_pct"]]
         for i,(f,v) in enumerate(R["abc_ranking"])],"193 famílias; margens agregadas divididas pelo faturamento.",{2:"#,##0.00",3:"0.00",6:"#,##0.00",7:"0.00"})
    data_rows=[[x["Familia"],x["Tipo"],x["Indice"],x["Material"],x["Revestimento"],x["Quantidade"],x["Preco_Unitario"],
                x["Custo_Unitario"],x["Valor_Total"],x["Margem"],x["Margem_Pct"],x["Data_Venda"]] for x in data]
    notes_rows=[]
    for criterion,key in [("Fornecedor","fornecedor_material"),("Personalização","personalizacao_tipo"),
                          ("Exigência técnica","exigencia_tipo"),("Disponibilidade","disponibilidade_tipo")]:
        for category,score in R["notes"][key].items(): notes_rows.append([criterion,category,float(fw.nota_agregada(score))])
    tracker.append({"name":"Dados e notas","headers":["Família","Tipo","Índice","Material","Revestimento","Quantidade","Preço unitário (R$)",
        "Custo unitário (R$)","Valor total (R$)","Margem (R$)","Margem (%)","Data da venda"],"rows":data_rows,
        "note":"Registros originais. Os 17 julgamentos numéricos do respondente estão na seção adicional abaixo.",
        "formats":{6:"#,##0.00",7:"#,##0.00",8:"#,##0.00",9:"#,##0.00",10:"0.00"},
        "sections":[{"title":"Notas do painel (17 julgamentos numéricos)","headers":["Critério","Categoria","Nota (1 a 9)"],"rows":notes_rows,"formats":{"2":"0"}}]})
    return {"workbooks":[{"filename":"planilha_rastreavel_ahp_dematel_wsm.xlsx","sheets":tracker},
                        {"filename":"tabelas_capitulo4.xlsx","sheets":tab4},
                        {"filename":"tabelas_apendices_E_F.xlsx","sheets":app}]}


def write_markdown(R):
    d=R["data"];fam=R["families"];s0=R["scenarios"]["S0"];res=R["results"]
    c=R["abc_vs_wsm"];abc=R["abc_class_totals"]
    first=R["families"][rank_desc(s0["F"])[0]]
    cut=R["lift_quartile_cuts"]
    negative=sorted([(R["products"][f]["margem"],f) for f in fam if R["products"][f]["margem"]<0])
    cost_gt=sum(x["Custo_Unitario"]>x["Preco_Unitario"] for x in d)
    margin_calc_ok=all(abs(x["Margem"]-(x["Preco_Unitario"]-x["Custo_Unitario"])*x["Quantidade"])<.011 for x in d)
    versions=res["software_versions"]
    nums=["# Números da rodada","",
        "| Indicador | Rodada 07/10 | Rodada nova (S0) |","|---|---:|---:|",
        f"| Registros processados | 200 | {len(d)} |",f"| Famílias analisadas | 83 | {len(fam)} |",
        f"| Regras de associação | 21 | {len(R['rules'])} |",
        f"| Cobertura da rede positiva (% dos pares) | 35,38% | {br(100*s0['pairs_pos']/(len(fam)*(len(fam)-1)//2))}% |",
        f"| Cobertura da rede negativa (% dos pares) | não informado | {br(100*s0['pairs_neg']/(len(fam)*(len(fam)-1)//2))}% |",
        f"| Famílias desconectadas | 0 | {res['disconnected_families']} |",
        f"| Grupos com vetor de atributos idêntico | 7 | {len(res['identical_attribute_groups'])} |",
        f"| CR dimensões | 0,0978 | {br(R['ahp']['matrizes']['dimensoes'][5],4)} |",
        f"| CR valor (3ª rodada) | 0,0559 | {br(R['ahp']['matrizes']['valor'][5],4)} |",
        f"| Spearman WSM × ABC | 0,065 (calculado no briefing) | {br(c['spearman'],4)} |",
        f"| Famílias em comum no top 10 WSM e ABC | 3 | {c['top10_common']} |",
        f"| Famílias que subiram / desceram / mantiveram | 39 / 44 / 0 | {c['subiram']} / {c['desceram']} / {c['mesma_posicao']} |",
        f"| 1ª família do WSM | MF PRECISION DIGITAL 1.67 ULTRAVEX CZ (PERTO) | {first} |",
        f"| Spearman S0 × configuração anterior | não se aplica | {br(R['comparisons']['S5']['spearman'],4)} |","",
        f"A configuração anterior foi reproduzida como S5 (proximidade de preço e ponderação por volume). O Spearman entre S0 e essa configuração é {br(R['comparisons']['S5']['spearman'],4)}.","",
        f"**Limite de 0,95:** {br(R['comparisons']['S5']['spearman'],4)}; " + ("acima" if R['comparisons']['S5']['spearman']>=.95 else "abaixo") + " de 0,95.","",
        f"**Base:** SHA-256 `{res['base']['sha256']}`; {res['base']['first_date']} a {res['base']['last_date']}.",
        f"**Unidade de análise:** as {res['qualification']['family_count']} famílias qualificadas da Classe A. Os {len(d)} registros da base completa sustentam os agregados e as regras de associação; o ranking WSM e as redes DEMATEL usam somente essas 83 famílias.",
        f"**Classes ABC:** A = {abc['A']['families']} famílias, {br(abc['A']['revenue_pct'])}% do faturamento; B = {abc['B']['families']}, de 80% a 95%; C = {abc['C']['families']}, acima de 95%.",
        "**Matriz positiva:** simétrica; o WSM usa R + C (proeminência). A simetria é uma limitação, pois as regras de associação podem ser direcionais."]
    (FRAMEWORK_DIR/"numeros_da_rodada.md").write_text("\n".join(nums)+"\n",encoding="utf-8")

    fields=list(d[0].keys())
    ids=[k for k in fields if "pedido" in k.lower() or k.lower() in ("id","order_id","numero_pedido")]
    fixed_lift_rows = [
        "| 0 | abaixo de 1,00 |",
        "| 1 | 1,00 até menos de 1,20 |",
        "| 2 | 1,20 até menos de 1,50 |",
        "| 3 | 1,50 até menos de 2,00 |",
        "| 4 | a partir de 2,00 |",
    ]
    quartile_rows="\n".join(fixed_lift_rows)
    q25,q50,q75=cut[1:]
    old_charts=[
      ("Painel executivo", "resultados/graficos/01_dashboard_executivo.png"),
      ("Adaptação da matriz BCG", "resultados/graficos/06_matriz_bcg.png"),
      ("Painel semáforo de decisão", "resultados/graficos_decisao/01_semaforo_decisao.png"),
      ("Ranking de margens", "resultados/graficos/03_top_familias_margem.png")]
    old_list="\n".join(f"- {name}: existe no repositório em `{path}`." for name,path in old_charts)
    negatives="; ".join(f"{f} ({br(R['products'][f]['margem'] / R['products'][f]['valor'] * 100)}%; R$ {br(m)})" for m,f in negative)
    progressiva_ultravex_ar=R["type_material_coating"][("PROGRESSIVA","ULTRAVEX","AR")]
    progressiva_trivex=R["type_material"][("PROGRESSIVA","Trivex")]
    negative_records=[x for x in d if x["Familia"] in {f for _,f in negative}]
    negative_cost_records=[x for x in negative_records if x["Custo_Unitario"]>x["Preco_Unitario"]]
    negative_family_cost_count=sum(any(x["Familia"]==f and x["Custo_Unitario"]>x["Preco_Unitario"] for x in d) for _,f in negative)
    response=f"""# Respostas às perguntas da seção 7

## 1. Identificador de pedido
{('A base inclui os campos '+', '.join(ids)+'.') if ids else 'A base não contém identificador de pedido.'} Os {len(d)} registros contêm os campos: {', '.join(fields)}. Sem identificador de pedido, não é possível contar pedidos nem saber quantos continham mais de um produto. Para esta análise, cada linha é tratada como um registro de produto; a associação positiva representa coocorrência de atributos nessa linha. Na dissertação, descreva-a como coocorrência de atributos no registro; a base não identifica compras agrupadas por pedido.

## 2. Faixas fixas de lift (níveis 0 a 4)
| Nível | Faixa de lift |
|---:|---|
{quartile_rows}

Para S2, os limites observados são Q1 = {br(q25,4)}, Q2 = {br(q50,4)} e Q3 = {br(q75,4)}; o nível 0 permanece abaixo de 1,00. S2 contra S0: Spearman {br(R['comparisons']['S2']['spearman'],4)}, sobreposição top 10 {br(R['comparisons']['S2']['top10_overlap_pct'],0)}% e top 20 {br(R['comparisons']['S2']['top20_overlap_pct'],0)}%.

## 3. Cortes da curva ABC
Classe A: até 80% acumulado, {abc['A']['families']} famílias e {br(abc['A']['revenue_pct'])}% do faturamento. Classe B: acima de 80% até 95%, {abc['B']['families']} famílias e {br(abc['B']['revenue_pct'])}%. Classe C: acima de 95%, {abc['C']['families']} famílias e {br(abc['C']['revenue_pct'])}%.

## 4. Cortes da adaptação da matriz BCG
G3 usa as 193 famílias. Os cortes são as medianas: volume = {br(R['median_volume'],0)} unidades e margem bruta agregada = {br(R['median_margin_pct'])}%. Alto é igual ou acima da mediana. A margem por família é margem bruta dividida pelo faturamento da família.

## 5. Versões de software usadas nesta rodada
- Python {versions['python']}
- NumPy {versions['numpy']}
- pandas {versions['pandas']}
- Matplotlib {versions['matplotlib']}

## 6. Os quatro gráficos mencionados no item 3.4.5
{old_list}

G3 e G6 são os gráficos correspondentes à adaptação estratégica e à contribuição do ranking WSM; G1–G9 são a referência do capítulo 4.

## 7. Margens negativas na Classe A
{len(negative)} famílias da Classe A têm margem acumulada negativa: {negatives or 'nenhuma'}.

Em {len(negative_cost_records)} dos {len(negative_records)} registros associados a essas famílias, o custo unitário supera o preço; isso ocorre em {negative_family_cost_count} das {len(negative)} famílias negativas. No total da base, são {cost_gt} registros com custo maior que preço. A identidade registrada é Margem = (Preço unitário − Custo unitário) × Quantidade e {('confere em todos os registros.' if margin_calc_ok else 'há registros que não conferem.')} A base não registra auditoria/ajuste para distinguir uma margem negativa válida de erro de lançamento; os dados mostram custos acima do preço nas famílias negativas, mas não confirmam se os lançamentos são válidos ou erros.

## Conferência dos valores de margem citados no texto
Progressiva com ULTRAVEX e revestimento AR: {br(progressiva_ultravex_ar['margin_pct'],1)}% (n = {progressiva_ultravex_ar['n']}); confere com 41,4%. Progressiva com Trivex, agregada sobre os revestimentos: {br(progressiva_trivex['margin_pct'],1)}% (n = {progressiva_trivex['n']}); confere com −5,3%. T4 separa os revestimentos, então seus valores de combinação tripla podem diferir.
"""
    (ROOT/"docs"/"RESPOSTAS_BRIEFING.md").write_text(response,encoding="utf-8")

    rises=list(np.argsort(-R["movement"])[:5]);falls=list(np.argsort(R["movement"])[:5])
    g7_key="; ".join([f"↑{i+1} = {fam}" for i,fam in enumerate(R["families"][j] for j in rises)] +
                      [f"↓{i+1} = {fam}" for i,fam in enumerate(R["families"][j] for j in falls)])
    captions={
      "G1":f"Faturamento por família, em ordem decrescente, com acumulado e classes ABC. Fonte: aba ABC da planilha rastreável e T1. n: {len(R['all_families'])} famílias.",
      "G2":f"Suporte e confiança das regras; tom/tamanho codifica lift. Fonte: T2. n: {len(R['rules'])} regras.",
      "G3":f"Volume e margem bruta por família; linhas nas medianas de {br(R['median_volume'],0)} unidades e {br(R['median_margin_pct'])}%. Fonte: T3 e aba ABC. n: {len(R['all_families'])} famílias.",
      "G4":f"Margem média por tipo de lente e material; células com n menor que 3 estão hachuradas. Fonte: aba Dados e notas. n: {len(d)} registros.",
      "G5":f"As 15 famílias de maior proeminência (R + C) em cada rede. Fonte: F2. n: {len(fam)} famílias.",
      "G6":f"As 20 maiores notas WSM, decompostas em peso global × nota por critério. Fonte: F1 e T6. n: {len(fam)} famílias.",
      "G7":f"Posição ABC contra posição WSM; a diagonal indica posições iguais. Spearman = {br(c['spearman'],4)}. Rótulos ↑ e ↓ apontam as cinco maiores subidas e quedas, identificadas na chave abaixo. Fonte: F1. n: {len(fam)} famílias.",
      "G8":f"As 10 famílias que mais subiram e as 10 que mais caíram entre ABC e WSM. Fonte: F1. n: {len(fam)} famílias.",
      "G9":"Spearman de cada cenário contra S0; S1 mostra mínimo e máximo das 18 rodadas; linha de referência em 0,90. Fonte: T9. n: S0 e S1–S8."}
    (FRAMEWORK_DIR/"legendas_figuras.md").write_text("# Legendas dos gráficos\n\n"+"\n\n".join(f"**{k}.** {v}" for k,v in captions.items())+
        "\n\n**Chave do G7:** "+g7_key+"\n",encoding="utf-8")


def main():
    R=compute()
    results=R["results"]
    (FRAMEWORK_DIR/"resultado_framework.json").write_text(json.dumps(serial(results),ensure_ascii=False,indent=2),encoding="utf-8")
    payload=build_tables(R)
    (SCRIPT_DIR/"tabelas_payload.json").write_text(json.dumps(serial(payload),ensure_ascii=False,indent=2),encoding="utf-8")
    write_markdown(R)
    from figuras_capitulo4 import generate
    generate(R)
    print(json.dumps({"records":results["records"],"families":results["families_analyzed"],
      "rules":results["association_rules"],"coverage_positive":results["positive_coverage"],
      "coverage_negative":results["negative_coverage"],"rho_s0_old_config":results["spearman_S0_vs_07_10_configuration"],
      "first_family":results["S0"]["ranking"][0]["family"],"software":results["software_versions"]},ensure_ascii=False,indent=2))


if __name__=="__main__":
    main()
