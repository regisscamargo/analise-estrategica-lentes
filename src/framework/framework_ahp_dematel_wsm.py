"""
=======================================================================
FRAMEWORK AHP + DEMATEL + WSM ADAPTADO
=======================================================================
Construcao de portfolios resilientes de produtos (Case: lentes oftalmicas)
Base: GRAMBERG et al. (2026), adaptado.

Pipeline:
  1. AHP    - 13 comparacoes par a par -> pesos globais dos 9 criterios
  2. DEMATEL- interdependencias positivas (coocorrencia de atributos / lift Apriori)
             interdependencias negativas (canibalizacao / Jaccard x diferenca de preco)
  3. WSM    - F_i = Soma_j (e_ij * w_j), e_ij em 1..9
  +. Sensibilidade e comparacao com o baseline ABC.

Unidade de analise: 83 produtos da Classe A.
=======================================================================
"""

import json
import os
from pathlib import Path

import numpy as np
from collections import defaultdict, Counter
from itertools import combinations, product

_RAIZ = Path(__file__).resolve().parents[2]
_SCRIPT = Path(__file__).resolve().parent

CAMINHO_DADOS = str(_RAIZ / "data" / "dados_vendas.json")
CAMINHO_JULGAMENTOS = str(_SCRIPT / "entradas_julgamentos_ahp.json")
CAMINHO_NOTAS = str(_SCRIPT / "entradas_notas_painel.json")
PASTA_SAIDA = str(_RAIZ / "resultados" / "framework" / "analises_intermediarias")

# ----------------------------------------------------------------------
# Parametros metodologicos (decisoes registradas)
# ----------------------------------------------------------------------
SUPORTE_MIN = 0.05
CONFIANCA_MIN = 0.30
MIN_REGRAS_POR_PAR = 1          # pares abaixo disso recebem 0
SENTIDO_EXIGENCIA = "beneficio"
PONDERAR_VOLUME_NEGATIVA = False

# Quantis para discretizacao da matriz negativa (canib em 0..4)
QUANTIS_NEGATIVA = [0.25, 0.50, 0.75, 1.00]
LIMITE_CR = 0.10

# RIs tabelados de Saaty (n = 1..9)
RI_SAATY = {1: 0.0, 2: 0.0, 3: 0.58, 4: 0.90, 5: 1.12, 6: 1.24, 7: 1.32, 8: 1.41, 9: 1.45}


# ======================================================================
# 1. CARGA E AGRECACAO
# ======================================================================
def carregar_dados():
    with open(CAMINHO_DADOS, "r", encoding="utf-8") as f:
        return json.load(f)


def faixa_indice(idx):
    i = float(idx)
    if i < 1.55:
        return "1.50"
    if i < 1.60:
        return "1.56-1.59"
    if i < 1.65:
        return "1.60-1.64"
    if i < 1.70:
        return "1.67"
    return "1.74"


def definir_classe_a(dados):
    """Pareto por Valor_Total por familia -> top 83 (80% do faturamento)."""
    por_familia = defaultdict(float)
    for d in dados:
        por_familia[d["Familia"]] += d["Valor_Total"]
    ranking = sorted(por_familia.items(), key=lambda x: x[1], reverse=True)
    corte = len(ranking) if len(ranking) < 83 else 83
    top = [f for f, _ in ranking[:corte]]
    return set(top)


def agregar_produtos(dados, top_familias):
    """Produto = familia. Agrega numericos e vetor de atributos."""
    produtos = {}
    for d in dados:
        fam = d["Familia"]
        if fam not in top_familias:
            continue
        if fam not in produtos:
            produtos[fam] = {
                "familia": fam,
                "qtd": 0, "valor": 0.0, "margem": 0.0,
                "precos": [],
                "a_tipo": set(), "a_mat": set(), "a_rev": set(), "a_ind": set(),
                "registros": 0,
            }
        p = produtos[fam]
        p["qtd"] += d["Quantidade"]
        p["valor"] += d["Valor_Total"]
        p["margem"] += d["Margem"]
        p["precos"].append(d["Preco_Unitario"])
        p["a_tipo"].add(d["Tipo"])
        p["a_mat"].add(d["Material"])
        p["a_rev"].add(d["Revestimento"])
        p["a_ind"].add(d["Indice"])
        p["registros"] += 1
    for p in produtos.values():
        p["preco_medio"] = float(np.mean(p["precos"])) if p["precos"] else 0.0
    return produtos


# ======================================================================
# 2. AHP
# ======================================================================
def ler_julgamentos():
    with open(CAMINHO_JULGAMENTOS, "r", encoding="utf-8") as f:
        return json.load(f)


def montar_matriz(nomes, pares, julg):
    """nomes: lista de criterios; pares: lista (i, j才) na ordem; julg: dict 'i_j' -> valor."""
    n = len(nomes)
    M = np.ones((n, n))
    for a, b in pares:
        chave = a + "_" + b
        bruto = julg[chave]
        v = media_geometrica(bruto if isinstance(bruto, list) else [bruto])
        ia, ib = nomes.index(a), nomes.index(b)
        M[ia, ib] = v
        M[ib, ia] = 1.0 / v
    return M


def media_geometrica(valores):
    """Agrega julgamentos do painel pela média geométrica (Saaty)."""
    x = np.asarray(valores, dtype=float).reshape(-1)
    if x.size == 0 or np.any(x <= 0):
        raise ValueError("A média geométrica exige ao menos um julgamento positivo.")
    return float(np.exp(np.mean(np.log(x))))


def nota_agregada(valor):
    """Aceita nota única ou lista de notas do painel e aplica média geométrica."""
    return media_geometrica(valor if isinstance(valor, list) else [valor])


def autovetor_principal(M):
    """Vetor de prioridades pelo autovetor principal (metodo de Saaty)."""
    vals, vecs = np.linalg.eig(M)
    i = int(np.argmax(vals.real))
    lam = vals.real[i]
    w = np.abs(vecs[:, i].real)
    w = w / w.sum()
    return w, lam


def consistencia(M, w, lam):
    n = M.shape[0]
    ci = max(0.0, (lam - n) / (n - 1)) if n > 1 else 0.0
    ri = RI_SAATY.get(n, 0.0)
    cr = (ci / ri) if ri > 0 else 0.0
    return ci, cr


def hierarquia_ahp():
    """Monta as 5 matrizes de comparacao e calcula pesos globais."""
    j = ler_julgamentos()

    # --- nivel dimensoes (4) ---
    dim_nomes = ["valor", "balanceamento", "aderencia", "resiliencia"]
    dim_pares = [("valor", "balanceamento"), ("valor", "aderencia"),
                 ("valor", "resiliencia"), ("balanceamento", "aderencia"),
                 ("balanceamento", "resiliencia"), ("aderencia", "resiliencia")]
    M_dim = montar_matriz(dim_nomes, dim_pares, j["dimensoes"])
    w_dim, lam_dim = autovetor_principal(M_dim)
    ci_dim, cr_dim = consistencia(M_dim, w_dim, lam_dim)

    # --- nivel valor (3) ---
    val_nomes = ["faturamento", "margem", "volume"]
    val_pares = [("faturamento", "margem"), ("faturamento", "volume"),
                 ("margem", "volume")]
    M_val = montar_matriz(val_nomes, val_pares, j["maximizacao_valor"])
    w_val, lam_val = autovetor_principal(M_val)
    ci_val, cr_val = consistencia(M_val, w_val, lam_val)

    # --- nivel aderencia (2) ---
    ade_nomes = ["positivas", "negativas"]
    ade_pares = [("positivas", "negativas")]
    M_ade = montar_matriz(ade_nomes, ade_pares, j["aderencia_estrategica"])
    w_ade, lam_ade = autovetor_principal(M_ade)
    ci_ade, cr_ade = consistencia(M_ade, w_ade, lam_ade)

    # --- nivel resiliencia (3) ---
    res_nomes = ["fornecedor", "personalizacao", "exigencia"]
    res_pares = [("fornecedor", "personalizacao"), ("fornecedor", "exigencia"),
                 ("personalizacao", "exigencia")]
    M_res = montar_matriz(res_nomes, res_pares, j["resiliencia"])
    w_res, lam_res = autovetor_principal(M_res)
    ci_res, cr_res = consistencia(M_res, w_res, lam_res)

    # --- balanceamento: criterio unico (disponibilidade) ---
    # peso local = 1, global = peso da dimensao

    # pesos globais por criterio (9 criterios)
    # ordem: faturamento, margem, volume, positivas, negativas,
    #        fornecedor, personalizacao, exigencia, disponibilidade
    d_val, d_bal, d_ader, d_res = w_dim
    w_global = {
        "faturamento":   w_val[0] * d_val,
        "margem":        w_val[1] * d_val,
        "volume":        w_val[2] * d_val,
        "interdep_pos":  w_ade[0] * d_ader,
        "interdep_neg":  w_ade[1] * d_ader,
        "fornecedor":    w_res[0] * d_res,
        "personalizacao":w_res[1] * d_res,
        "exigencia":     w_res[2] * d_res,
        "disponibilidade": 1.0 * d_bal,
    }

    rodadas = []
    for rodada in j.get("rodadas_maximizacao_valor", []):
        M_rodada = montar_matriz(val_nomes, val_pares, rodada)
        w_rodada, lam_rodada = autovetor_principal(M_rodada)
        ci_rodada, cr_rodada = consistencia(M_rodada, w_rodada, lam_rodada)
        rodadas.append({**rodada, "matriz": serializar_matriz(M_rodada),
                        "pesos": w_rodada.tolist(), "lambda_max": float(lam_rodada),
                        "CI": float(ci_rodada), "CR": float(cr_rodada)})

    ahp = {
        "matrizes": {
            "dimensoes": (dim_nomes, M_dim, w_dim, lam_dim, ci_dim, cr_dim),
            "valor":     (val_nomes, M_val, w_val, lam_val, ci_val, cr_val),
            "aderencia": (ade_nomes, M_ade, w_ade, lam_ade, ci_ade, cr_ade),
            "resiliencia": (res_nomes, M_res, w_res, lam_res, ci_res, cr_res),
        },
        "w_global": w_global,
        "w_dim": dict(zip(dim_nomes, w_dim)),
        "rodadas_maximizacao_valor": rodadas,
    }
    return ahp


# ======================================================================
# 3. APRIORI (regras para interdependencias positivas)
# ======================================================================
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


def encontrar_frequentes(transacoes, min_suporte):
    item_counts = defaultdict(int)
    n = len(transacoes)
    for t in transacoes:
        for item in combinations(sorted(t), 1):
            item_counts[frozenset({item})] += 1
    frequentes = {k: v / n for k, v in item_counts.items() if v / n >= min_suporte}
    # pares de produtos distintos (atributos diferentes)
    for a, b in combinations(sorted({i for t in transacoes for i in t}), 2):
        itemset = frozenset({a, b})
        sup = calcular_suporte(transacoes, itemset)
        if sup >= min_suporte:
            frequentes[itemset] = sup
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
                        "antecedente": sorted(antecedente),
                        "consequente": sorted(consequente),
                        "suporte": suporte_itemset,
                        "confianca": confianca,
                        "lift": lift,
                    })
    return sorted(regras, key=lambda x: x["lift"], reverse=True)


# ======================================================================
# 4. DEMATEL
# ======================================================================
def atributos_item(produtos):
    """A_i = conjunto de itens de atributos de cada produto."""
    A = {}
    for fam, p in produtos.items():
        s = set()
        for t in p["a_tipo"]:
            s.add(f"Tipo={t}")
        for m in p["a_mat"]:
            s.add(f"Material={m}")
        for r in p["a_rev"]:
            s.add(f"Revestimento={r}")
        for i in p["a_ind"]:
            s.add(f"Indice={i}")
        A[fam] = s
    return A


def mapear_lift(lift, cortes=(1.0, 1.2, 1.5, 2.0)):
    """Discretiza lift em 0..4; cada corte marca o início do nível seguinte."""
    return sum(float(lift) >= corte for corte in cortes)


def matriz_positiva(familias, regras, A, cortes_lift=(1.0, 1.2, 1.5, 2.0)):
    """d_pos(i,j): media de lift(0-4) ponderada por confianca,
    usando regras que ligam atributos DIFERENTES entre i e j."""
    n = len(familias)
    D = np.zeros((n, n))
    cobertura_pares = 0
    total_pares = 0
    for a, b in combinations(range(n), 2):
        fi, fj = familias[a], familias[b]
        total_pares += 1
        A_i, A_j = A[fi], A[fj]
        # regras aplicaveis: antecedente em A_i \ A_j, consequente em A_j \ A_i
        # (e o par oposto, indicando direcao)
        soma_lift, soma_conf = 0.0, 0.0
        val = 0.0
        for r in regras:
            ant = set(r["antecedente"])
            cons = set(r["consequente"])
            if ant.issubset(A_i - A_j) and cons.issubset(A_j - A_i):
                soma_lift += mapear_lift(r["lift"], cortes_lift) * r["confianca"]
                soma_conf += r["confianca"]
        if soma_conf > 0:
            val = soma_lift / soma_conf
            cobertura_pares += 1
        D[a, b] = val
        D[b, a] = val
    cobertura = cobertura_pares / total_pares if total_pares else 0
    return D, cobertura


def matriz_negativa(familias, produtos, A, quantis=(0.25, 0.50, 0.75),
                    proximidade_preco=False, ponderar_volume=False):
    """Jaccard x diferença relativa de preço, em 0..4; opções para sensibilidades."""
    n = len(familias)
    canib = np.zeros((n, n))
    for a, b in combinations(range(n), 2):
        fi, fj = familias[a], familias[b]
        Ai, Aj = A[fi], A[fj]
        inter = len(Ai & Aj)
        uniao = len(Ai | Aj)
        sim = inter / uniao if uniao > 0 else 0.0
        pi = produtos[fi]["preco_medio"]
        pj = produtos[fj]["preco_medio"]
        if max(pi, pj) > 0:
            distancia = abs(pi - pj) / max(pi, pj)
            dpreco = 1.0 - distancia if proximidade_preco else distancia
        else:
            dpreco = 0.0
        val = sim * dpreco
        canib[a, b] = val
        canib[b, a] = val
    # discretizar por quantis
    dis = np.zeros_like(canib)
    vals = canib[canib > 0]
    if vals.size > 0:
        qs = np.quantile(vals, quantis)
        for i in range(n):
            for j in range(n):
                v = canib[i, j]
                if v > 0:
                    if v < qs[0]:
                        dis[i, j] = 1
                    elif v < qs[1]:
                        dis[i, j] = 2
                    elif v < qs[2]:
                        dis[i, j] = 3
                    else:
                        dis[i, j] = 4
    # ponderacao por volume (escolha registrada): produto de maior giro
    # influencia o de menor -> multiplica a celula pela razao de giro
    if ponderar_volume:
        for i in range(n):
            for j in range(i + 1, n):
                vi = produtos[familias[i]]["qtd"]
                vj = produtos[familias[j]]["qtd"]
                base = dis[i, j]
                if vi + vj > 0 and base > 0:
                    # desloca peso para a direcao do maior giro
                    dis[i, j] = base * (vi / (vi + vj))
                    dis[j, i] = base * (vj / (vi + vj))
    return dis


def dematel(D):
    """T = X (I - X)^-1 ; R e C ; proeminencia R+C ; relacao R-C."""
    if D.sum() == 0:
        return None, None, None
    s = max(D.sum(axis=1).max(), D.sum(axis=0).max())
    X = D / s
    I = np.eye(X.shape[0])
    inv = np.linalg.inv(I - X)
    T = X @ inv
    R = T.sum(axis=1)
    C = T.sum(axis=0)
    return T, R, C


def converter_rc_1_9(RC):
    if RC.max() == RC.min():
        return np.ones_like(RC)
    return 1 + 8 * (RC - RC.min()) / (RC.max() - RC.min())


# ======================================================================
# 5. WSM
# ======================================================================
def normalizar_beneficio(vals):
    vmin, vmax = vals.min(), vals.max()
    if vmax == vmin:
        return np.ones_like(vals)
    return 1 + 8 * (vals - vmin) / (vmax - vmin)


def normalizar_custo(vals):
    vmin, vmax = vals.min(), vals.max()
    if vmax == vmin:
        return np.ones_like(vals)
    return 1 + 8 * (vmax - vals) / (vmax - vmin)


def notas_painel_por_produto(produtos, notas):
    """Propaga nota da categoria para todos os produtos que a carregam.
    Produto com mais de um valor na categoria usa a media."""
    notas_forn = {}
    notas_pers = {}
    notas_exig = {}
    notas_disp = {}
    obrigatorias = set()
    materiais = set()
    tipos = set()
    for p in produtos.values():
        materiais.update(p["a_mat"])
        tipos.update(p["a_tipo"])
        obrigatorias.update(p["a_tipo"])
    faltantes_forn = sorted(materiais - set(notas["fornecedor_material"]))
    faltantes_tipo = sorted(tipos - set(notas["personalizacao_tipo"]))
    faltantes_disp = sorted(tipos - set(notas["disponibilidade_tipo"]))
    faltantes = sorted(obrigatorias - set(notas["exigencia_tipo"]))
    if faltantes or faltantes_forn or faltantes_tipo or faltantes_disp:
        raise ValueError(
            "Notas de painel ausentes; produtos não serão descartados. "
            f"fornecedor/materiais={faltantes_forn}; personalização/tipos={faltantes_tipo}; "
            f"exigência/tipos={faltantes}; disponibilidade/tipos={faltantes_disp}. "
            "Preencha entradas_notas_painel.json antes de executar."
        )
    for fam, p in produtos.items():
        # fornecedor -> material
        notas_forn[fam] = np.mean([nota_agregada(notas["fornecedor_material"][m]) for m in p["a_mat"]])
        notas_pers[fam] = np.mean([nota_agregada(notas["personalizacao_tipo"][t]) for t in p["a_tipo"]])
        notas_exig[fam] = np.mean([nota_agregada(notas["exigencia_tipo"][t]) for t in p["a_tipo"]])
        notas_disp[fam] = np.mean([nota_agregada(notas["disponibilidade_tipo"][t]) for t in p["a_tipo"]])
    return notas_forn, notas_pers, notas_exig, notas_disp


def montar_matriz_wsm(familias, produtos, ahp, RC_pos, RC_neg, notas):
    n = len(familias)
    fat = np.array([produtos[f]["valor"] for f in familias])
    marg = np.array([produtos[f]["margem"] for f in familias])
    vol = np.array([produtos[f]["qtd"] for f in familias])

    e_fat = normalizar_beneficio(fat)
    e_marg = normalizar_beneficio(marg)
    e_vol = normalizar_beneficio(vol)
    e_pos = converter_rc_1_9(RC_pos)
    e_neg = converter_rc_1_9(RC_neg) if RC_neg is not None else np.zeros(n)

    notas_forn, notas_pers, notas_exig, notas_disp = notas_painel_por_produto(produtos, notas)

    E = np.column_stack([
        e_fat, e_marg, e_vol, e_pos, e_neg,
        np.array([notas_forn[f] for f in familias]),
        np.array([notas_pers[f] for f in familias]),
        np.array([notas_exig[f] for f in familias]),
        np.array([notas_disp[f] for f in familias]),
    ])

    # criterios de CUSTO precisam inversao (sentido)
    # ordem das colunas: fat, marg, vol, pos, neg, forn, pers, exig, disp
    custo_idx = [4, 5]  # interdep_neg (custo) e fornecedor (custo)
    if SENTIDO_EXIGENCIA == "custo":
        custo_idx.append(7)  # exigencia como custo

    # normalizacao 1..9 ja aplicada; para custo, inverter (ja em 1..9 -> 9..1)
    for c in custo_idx:
        col = E[:, c]
        E[:, c] = 10 - col

    w = np.array([
        ahp["w_global"]["faturamento"],
        ahp["w_global"]["margem"],
        ahp["w_global"]["volume"],
        ahp["w_global"]["interdep_pos"],
        ahp["w_global"]["interdep_neg"],
        ahp["w_global"]["fornecedor"],
        ahp["w_global"]["personalizacao"],
        ahp["w_global"]["exigencia"],
        ahp["w_global"]["disponibilidade"],
    ])
    w_sum = w.sum()
    w = w / w_sum if w_sum > 0 else w

    F = E @ w
    return E, w, F


# ======================================================================
# 6. ANALISE DE SENSIBILIDADE
# ======================================================================
def spearman(x, y):
    rx = np.argsort(np.argsort(x))
    ry = np.argsort(np.argsort(y))
    n = len(x)
    d = rx - ry
    return 1 - 6 * (d ** 2).sum() / (n * (n ** 2 - 1)) if n > 1 else 1.0


def sensibilidade(E, w, F):
    """Varia cada peso em +/-20% (renormalizando) e avalia impacto no ranking."""
    cenarios = {}
    for k in range(len(w)):
        for delta in [-0.20, +0.20]:
            w2 = w.copy()
            w2[k] *= (1 + delta)
            w2 = w2 / w2.sum()
            F2 = E @ w2
            rho = spearman(-F, -F2)
            top10_orig = set(np.argsort(-F)[:10])
            top10_novo = set(np.argsort(-F2)[:10])
            sobreposicao = len(top10_orig & top10_novo) / 10.0
            cenarios[f"{k}_d{delta:+.0%}"] = {
                "criterio_indice": k,
                "variacao_peso": delta,
                "rho": rho,
                "top10_overlap": sobreposicao,
            }
    return cenarios


# ======================================================================
# 7. BASELINE ABC
# ======================================================================
def baseline_abc(produtos):
    ranking = sorted(produtos.values(), key=lambda x: x["valor"], reverse=True)
    return ranking


def nome_criterios():
    return ["faturamento", "margem", "volume", "interdep_pos", "interdep_neg",
            "fornecedor", "personalizacao", "exigencia", "disponibilidade"]


def serializar_matriz(M):
    return M.tolist() if M is not None else None


def gerar_graficos_dematel(familias, RC_pos, RC_neg, ranking, sens):
    """Gera figuras leves e rastreáveis para a dissertação."""
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    os.makedirs(PASTA_SAIDA, exist_ok=True)
    nomes = [f[:28] for f in familias]
    for nome, valores, titulo, arquivo, cor in [
        ("positiva", RC_pos, "DEMATEL positivo — proeminência", "dematel_positivo_proeminencia.png", "#1f77b4"),
        ("negativa", RC_neg, "DEMATEL negativo — proeminência", "dematel_negativo_proeminencia.png", "#d62728"),
    ]:
        ordem = np.argsort(valores)[-15:][::-1]
        fig, ax = plt.subplots(figsize=(11, 7))
        ax.barh([nomes[i] for i in ordem][::-1], valores[ordem][::-1], color=cor)
        ax.set_title(titulo)
        ax.set_xlabel("R + C")
        ax.grid(axis="x", alpha=.25)
        fig.tight_layout()
        fig.savefig(os.path.join(PASTA_SAIDA, arquivo), dpi=180)
        plt.close(fig)

    top = ranking[:15]
    fig, ax = plt.subplots(figsize=(11, 7))
    ax.barh([f[:28] for f, _ in top][::-1], [s for _, s in top][::-1], color="#2ca02c")
    ax.set_title("WSM — 15 maiores notas finais F")
    ax.set_xlabel("Nota F (1 a 9)")
    ax.grid(axis="x", alpha=.25)
    fig.tight_layout()
    fig.savefig(os.path.join(PASTA_SAIDA, "ranking_wsm_top15.png"), dpi=180)
    plt.close(fig)

    labels = [f"{v['criterio_indice']}:{v['variacao_peso']:+.0%}" for v in sens.values()]
    rhos = [v["rho"] for v in sens.values()]
    fig, ax = plt.subplots(figsize=(12, 6))
    ax.bar(labels, rhos, color="#6f42c1")
    ax.axhline(.8, color="#999", linestyle="--", linewidth=1, label="referência 0,80")
    ax.set_title("Sensibilidade — estabilidade do ranking (Spearman)")
    ax.set_ylabel("Correlação de Spearman")
    ax.tick_params(axis="x", rotation=70)
    ax.legend()
    fig.tight_layout()
    fig.savefig(os.path.join(PASTA_SAIDA, "sensibilidade_spearman.png"), dpi=180)
    plt.close(fig)


# ======================================================================
# MAIN
# ======================================================================
def main():
    print("=" * 80)
    print("FRAMEWORK AHP + DEMATEL + WSM - PORTFOLIO DE LENTES")
    print("=" * 80)

    dados = carregar_dados()
    print(f"[1] Dados carregados: {len(dados)} registros")

    top = definir_classe_a(dados)
    produtos = agregar_produtos(dados, top)
    familias = list(produtos.keys())
    n = len(familias)
    print(f"[2] Classe A definida: {n} produtos (familias)")

    # ---- AHP
    ahp = hierarquia_ahp()
    print("\n[3] AHP - pesos globais dos criterios:")
    for nome, w in sorted(ahp["w_global"].items(), key=lambda x: x[1], reverse=True):
        print(f"      {nome:<16} {w:.4f}")
    for grupo, (nomes, M, w, lam, ci, cr) in ahp["matrizes"].items():
        print(f"      CR({grupo}) = {cr:.4f}")
    cr_violacoes = {g: float(v[5]) for g, v in ahp["matrizes"].items() if v[5] > LIMITE_CR}
    if cr_violacoes:
        raise ValueError(f"Matrizes AHP acima do limite CR={LIMITE_CR}: {cr_violacoes}")

    # ---- regras apriori
    transacoes = converter_para_transacoes(dados)
    frequentes = encontrar_frequentes(transacoes, SUPORTE_MIN)
    regras = gerar_regras(transacoes, frequentes, CONFIANCA_MIN)
    print(f"\n[4] Regras apriori: {len(regras)} (suporte>={SUPORTE_MIN:.0%}, conf>={CONFIANCA_MIN:.0%})")

    # ---- DEMATEL positive
    A = atributos_item(produtos)
    D_pos, cobertura = matriz_positiva(familias, regras, A)
    print(f"[5] Matriz positiva: cobertura = {cobertura:.1%} dos pares")
    T_pos, R_pos, C_pos = dematel(D_pos)
    if T_pos is not None:
        RC_pos = R_pos + C_pos
        RC_neg = None
    else:
        RC_pos = np.zeros(n)
        RC_neg = None

    # ---- DEMATEL negative
    D_neg = matriz_negativa(familias, produtos, A)
    T_neg, R_neg, C_neg = dematel(D_neg)
    if T_neg is not None:
        RC_neg = R_neg + C_neg

    # produtos desconectados (zero nas duas matrizes)
    disc = sum(1 for i in range(n) if D_pos[i, :].sum() == 0 and D_neg[i, :].sum() == 0)
    print(f"[6] Produtos desconectados (zero nas duas matrizes): {disc}")

    # ---- notas painel
    with open(CAMINHO_NOTAS, "r", encoding="utf-8") as f:
        notas = json.load(f)

    # ---- WSM
    E, w_ws, F = montar_matriz_wsm(familias, produtos, ahp, RC_pos, RC_neg, notas)
    ranking = sorted(zip(familias, F), key=lambda x: x[1], reverse=True)

    # Critério disponibilidade: valor constante e remoção sem renormalizar a hierarquia.
    disp_constante = bool(np.allclose(E[:, 8], E[0, 8]))
    F_sem_disp = E[:, :8] @ w_ws[:8]
    rho_sem_disp = spearman(-F, -F_sem_disp)

    # Ordem alternativa no bloco de valor: volume, faturamento e margem.
    M_alt = np.array([[1, 5, 1/3], [1/5, 1, 1/7], [3, 7, 1]], dtype=float)
    w_val_alt, lam_alt = autovetor_principal(M_alt)
    ci_alt, cr_alt = consistencia(M_alt, w_val_alt, lam_alt)
    dw = ahp["w_dim"]
    pesos_alt = np.array([
        w_val_alt[0] * dw["valor"], w_val_alt[1] * dw["valor"],
        w_val_alt[2] * dw["valor"], ahp["w_global"]["interdep_pos"],
        ahp["w_global"]["interdep_neg"], ahp["w_global"]["fornecedor"],
        ahp["w_global"]["personalizacao"], ahp["w_global"]["exigencia"],
        ahp["w_global"]["disponibilidade"]])
    pesos_alt /= pesos_alt.sum()
    F_alt = E @ pesos_alt
    rho_alt = spearman(-F, -F_alt)
    ordem_base = np.argsort(-F)
    ordem_alt = np.argsort(-F_alt)
    sobreposicao10 = len(set(ordem_base[:10]) & set(ordem_alt[:10])) / 10
    sobreposicao20 = len(set(ordem_base[:20]) & set(ordem_alt[:20])) / 20

    # Repetição do WSM com outro conjunto explícito de cortes do lift.
    lift_sensibilidade = {}
    for nome_cortes, cortes in {"padrao": (0.25, 0.50, 0.75), "alternativo": (0.20, 0.40, 0.60)}.items():
        D_neg_corte = matriz_negativa(familias, produtos, A, cortes)
        _, Rn, Cn = dematel(D_neg_corte)
        rc_n = Rn + Cn if Rn is not None else np.zeros(n)
        _, _, F_corte = montar_matriz_wsm(familias, produtos, ahp, RC_pos, rc_n, notas)
        idx = np.argsort(-F_corte)
        lift_sensibilidade[nome_cortes] = {
            "cortes_quantile": list(cortes),
            "top10": [familias[i] for i in idx[:10]],
            "top20": [familias[i] for i in idx[:20]],
            "spearman_base": spearman(-F, -F_corte),
            "top10_overlap_base": len(set(ordem_base[:10]) & set(idx[:10])) / 10,
            "top20_overlap_base": len(set(ordem_base[:20]) & set(idx[:20])) / 20,
        }
    print("\n[7] WSM - TOP 10 produtos final:")
    for i, (fam, score) in enumerate(ranking[:10], 1):
        print(f"      {i:2}. {fam[:44]:44} F={score:.3f}")

    # ---- sensibilidade
    cenarios = sensibilidade(E, w_ws, F)
    rhos = [c["rho"] for c in cenarios.values()]
    over = [c["top10_overlap"] for c in cenarios.values()]
    print(f"\n[8] Sensibilidade ({len(cenarios)} cenarios):")
    print(f"      Spearman min/med/max: {min(rhos):.3f} / {np.median(rhos):.3f} / {max(rhos):.3f}")
    print(f"      Sobreposicao top-10 min/media: {min(over):.1%} / {np.mean(over):.1%}")

    # ---- ABC baseline
    abc = baseline_abc(produtos)
    ordem_abc = {p["familia"]: i for i, p in enumerate(abc)}
    ordem_fw = {fam: i for i, (fam, _) in enumerate(ranking)}
    mudancas = []
    for fam in familias:
        mudancas.append(ordem_fw[fam] - ordem_abc[fam])
    m_ = {"subiu": sum(1 for m in mudancas if m < 0),
          "desceu": sum(1 for m in mudancas if m > 0),
          "estavel": sum(1 for m in mudancas if m == 0)}
    print(f"\n[9] Comparacao ABC vs Framework:")
    print(f"      subiu {m_['subiu']}, desceu {m_['desceu']}, estavel {m_['estavel']}")

    # ---- metricas para o texto
    # produtos indistinveis (vetor de atributos identico)
    vct = defaultdict(list)
    for fam in familias:
        vct[frozenset(atributos_item({fam: produtos[fam]})[fam])].append(fam)
    indst = sum(1 for v in vct.values() if len(v) > 1)
    print(f"[10] Produtos indistinguiveis (vetor identico): {indst} grupos")

    # salvar resultado consolidado
    os.makedirs(PASTA_SAIDA, exist_ok=True)
    criterios = nome_criterios()
    linhas_produtos = []
    for i, fam in enumerate(familias):
        linhas_produtos.append({
            "familia": fam, "faturamento": produtos[fam]["valor"],
            "margem": produtos[fam]["margem"], "volume": produtos[fam]["qtd"],
            "preco_medio": produtos[fam]["preco_medio"],
            **{f"e_{c}": float(E[i, j]) for j, c in enumerate(criterios)},
            "nota_F": float(F[i]), "rank_framework": int(ordem_fw[fam] + 1),
            "rank_abc": int(ordem_abc[fam] + 1),
        })
    resultado = {
        "n_produtos": n,
        "cobertura": cobertura,
        "produtos_desconectados": disc,
        "grupos_indistinguiveis": indst,
        "regras_apriori": len(regras),
        "agregacao_painel": "média geométrica dos julgamentos e notas; com respondente único equivale à nota/julgamento informado",
        "pesos_global": ahp["w_global"],
        "ranking_final": [{"familia": fam, "nota_F": float(score)}
                          for fam, score in ranking],
        "sensibilidade": cenarios,
        "verificacao_disponibilidade": {"coluna_constante": disp_constante,
                                         "valores_unicos": sorted(set(E[:, 8].tolist())),
                                         "spearman_com_sem_criterio": rho_sem_disp,
                                         "ranking_identico": bool(np.array_equal(np.argsort(-F), np.argsort(-F_sem_disp)))},
        "cenario_porta_entrada": {"matriz_max_valor": M_alt.tolist(), "pesos_locais": w_val_alt.tolist(),
                                  "lambda_max": float(lam_alt), "CI": float(ci_alt), "CR": float(cr_alt),
                                  "spearman": rho_alt, "sobreposicao_top10": sobreposicao10,
                                  "sobreposicao_top20": sobreposicao20,
                                  "ranking": [{"familia": familias[i], "nota_F": float(F_alt[i])} for i in ordem_alt]},
        "sensibilidade_cortes_lift": lift_sensibilidade,
        "rodadas_maximizacao_valor": ahp["rodadas_maximizacao_valor"],
        "abc_vs_framework": m_,
        "criterios": criterios,
        "pesos_wsm": {c: float(w_ws[i]) for i, c in enumerate(criterios)},
        "ahp_matrizes": {
            grupo: {"nomes": nomes, "matriz": serializar_matriz(M), "pesos": w.tolist(),
                    "lambda_max": float(lam), "CI": float(ci), "CR": float(cr)}
            for grupo, (nomes, M, w, lam, ci, cr) in ahp["matrizes"].items()
        },
        "produtos": linhas_produtos,
        "dematel": {
            "RC_positivo": {f: float(RC_pos[i]) for i, f in enumerate(familias)},
            "RC_negativo": {f: float(RC_neg[i]) for i, f in enumerate(familias)},
            "cobertura_positiva": cobertura,
            "D_positivo": serializar_matriz(D_pos),
            "T_positivo": serializar_matriz(T_pos),
            "D_negativo": serializar_matriz(D_neg),
            "T_negativo": serializar_matriz(T_neg),
        },
    }
    with open(os.path.join(PASTA_SAIDA, "resultado_framework.json"), "w", encoding="utf-8") as f:
        json.dump(resultado, f, indent=2, ensure_ascii=False)

    gerar_graficos_dematel(familias, RC_pos, RC_neg, ranking, cenarios)

    print("\n" + "=" * 80)
    print(f"CONCLUIDO - resultados salvos em {PASTA_SAIDA}/")
    print("=" * 80)


if __name__ == "__main__":
    from gerar_entrega import main as gerar_entrega_completa
    gerar_entrega_completa()
