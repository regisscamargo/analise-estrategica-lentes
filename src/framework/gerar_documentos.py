"""Gera os relatórios da pesquisa em Markdown usando o resultado S0."""
from __future__ import annotations

import json
from pathlib import Path


ROOT = Path(__file__).resolve().parents[2]
DOCS = ROOT / "docs"
DATA = json.loads((ROOT / "resultados" / "framework" / "resultado_framework.json").read_text(encoding="utf-8"))


def br(value: float, digits: int = 2) -> str:
    return f"{float(value):,.{digits}f}".replace(",", "X").replace(".", ",").replace("X", ".")


def percent(value: float, digits: int = 2) -> str:
    return f"{br(value, digits)}%"


def make_docs() -> tuple[str, str]:
    ranking = DATA["S0"]["ranking"]
    weights = DATA["ahp"]["global_weights"]
    matrices = DATA["ahp"]["matrices"]
    abc = DATA["comparison_abc"]
    scenarios = DATA["scenario_results"]
    s1 = DATA["sensitivity"]["S1_summary"]
    base = DATA["base"]
    qualification = DATA["qualification"]
    families = qualification["families"]

    labels = {
        "interdep_pos": "Interdependências positivas",
        "margem": "Margem bruta",
        "disponibilidade": "Disponibilidade de recursos produtivos",
        "faturamento": "Faturamento no período",
        "personalizacao": "Grau de personalização do produto",
        "interdep_neg": "Interdependências negativas",
        "volume": "Volume vendido",
        "fornecedor": "Dependência de fornecedor",
        "exigencia": "Exigência técnica da surfaçagem",
    }
    weight_rows = "\n".join(
        f"| {labels[k]} | {percent(v*100, 2)} | {('custo' if k in ('interdep_neg','fornecedor') else 'benefício')} |"
        for k, v in sorted(weights.items(), key=lambda item: item[1], reverse=True)
    )
    cr_rows = "\n".join(
        f"| {name.capitalize()} | {br(block['CR'], 4)} |"
        for name, block in matrices.items()
    )
    top_rows = "\n".join(
        f"| {r['rank']} | {r['family']} | {br(r['final_score'], 3)} | {r['abc_rank']} |"
        for r in ranking[:10]
    )

    scenario_labels = {
        "S1": "Pesos ±20% (18 rodadas)",
        "S2": "Cortes do lift por quartis",
        "S3": "Cortes da matriz negativa (0,20; 0,40; 0,60)",
        "S4": "Canibalização por proximidade de preço",
        "S5": "S4 com ponderação por volume",
        "S6": "Ordem alternativa no bloco de valor",
        "S7": "Sem disponibilidade; renormalização dos pesos restantes",
        "S8": "Exigência técnica como custo",
    }
    scenario_rows = [
        f"| S1 | {scenario_labels['S1']} | {br(s1['spearman_min'],4)} a {br(s1['spearman_max'],4)} | {br(s1['top10_min_pct'],0)} a {br(s1['top10_max_pct'],0)} | {br(s1['top20_min_pct'],0)} a {br(s1['top20_max_pct'],0)} |"
    ]
    for key in ("S2", "S3", "S4", "S5", "S6", "S7", "S8"):
        c = scenarios[key]
        scenario_rows.append(
            f"| {key} | {scenario_labels[key]} | {br(c['spearman_vs_S0'],4)} | {br(c['top10_overlap_pct'],0)} | {br(c['top20_overlap_pct'],0)} |"
        )

    lift_rows = "\n".join([
        "| 0 | lift < 1,00 |", "| 1 | 1,00 ≤ lift < 1,20 |",
        "| 2 | 1,20 ≤ lift < 1,50 |", "| 3 | 1,50 ≤ lift < 2,00 |",
        "| 4 | lift ≥ 2,00 |",
    ])
    matrix_names = {"dimensoes": "Dimensões", "valor": "Valor (3ª rodada)",
                    "aderencia": "Aderência estratégica", "resiliencia": "Resiliência"}
    cr_rows = "\n".join(f"| {matrix_names[k]} | {br(matrices[k]['CR'],4)} |" for k in matrices)
    p = DATA["parameters"]
    qcuts = p["lift_quartile_cuts"][1:]
    old_rho = DATA["spearman_S0_vs_07_10_configuration"]
    first_date, last_date = base["first_date"], base["last_date"]

    guide = f"""# Guia do processo para leitura não técnica

**Rodada:** S0, recalculada conforme o briefing final  
**Base:** {base['records']} registros, de {first_date} a {last_date}  
**Coorte do ranking:** {qualification['family_count']} famílias da Classe A qualificadas

## Para que serve

O estudo organiza informações de vendas e julgamentos numéricos do respondente em uma priorização de famílias de lentes. O ranking combina nove critérios e mostra como a posição muda quando as decisões metodológicas são alteradas.

## Quais dados entram

- Os {base['records']} registros da base dão origem às regras de associação e aos agregados do portfólio.
- O portfólio completo contém {DATA['family_count_total']} famílias distintas. A curva ABC e a caracterização geral usam esse universo, conforme o briefing.
- O DEMATEL e o WSM classificam as mesmas {qualification['family_count']} famílias da Classe A qualificadas, registradas em `src/framework/familias_qualificadas.json`.
- A base não contém identificador de pedido. Portanto, não permite contar pedidos nem distinguir pedidos com vários produtos. As regras representam coocorrência de atributos em um registro, não compras agrupadas por pedido.

## Como o ranking é calculado

### AHP: importância dos critérios

O respondente comparou os critérios em três rodadas no bloco de valor. A terceira rodada foi usada no ranking; as duas anteriores estão preservadas no apêndice E. Os pesos globais calculados são:

| Critério | Peso global | Sentido |
|---|---:|---|
{weight_rows}

| Matriz | RC |
|---|---:|
{cr_rows}

Disponibilidade tem nota constante 9 e peso global de 18,53%. Ela contribui igualmente para todas as famílias e não altera suas posições. O critério permanece no modelo; S7 registra a comparação sem ele.

### DEMATEL positivo: associações

O Apriori usa suporte mínimo de 5% e confiança mínima de 30%. Foram encontradas {DATA['association_rules']} regras. O lift recebe níveis de 0 a 4 com os cortes fixos:

| Nível | Faixa |
|---:|---|
{lift_rows}

O cenário S2 substitui os cortes fixos pelos quartis observados ({br(qcuts[0],4)}, {br(qcuts[1],4)} e {br(qcuts[2],4)}). A matriz positiva é simétrica, uma limitação porque as regras podem ter direção.

### DEMATEL negativo: canibalização

No cenário principal, a canibalização é a semelhança Jaccard multiplicada pela diferença relativa de preço: `|preço_i - preço_j| / max(preço_i, preço_j)`. Os valores são discretizados pelos quartis 0,25, 0,50 e 0,75. A rede negativa é tratada como custo antes da soma ponderada. S0 não usa ponderação por volume.

### WSM: nota final

O WSM soma, para cada família, o peso global multiplicado pela nota de cada critério. Os critérios de custo são invertidos antes da soma. A exigência técnica é benefício em S0; S8 testa o sentido como custo.

## Resultado principal

| Posição WSM | Família | Nota F | Posição ABC |
|---:|---|---:|---:|
{top_rows}

Na comparação das {qualification['family_count']} famílias, o Spearman WSM × ABC é {br(abc['spearman'],4)}. Há {abc['top10_common']} famílias em comum no top 10 e {abc['top20_common']} no top 20; {abc['subiram']} subiram, {abc['desceram']} desceram e {abc['mesma_posicao']} mantiveram a posição.

## Sensibilidade

Cada cenário é comparado a S0. As sobreposições do top 10 e top 20 são percentuais.

| Cenário | Alteração | Spearman | Sobreposição top 10 (%) | Sobreposição top 20 (%) |
|---|---|---:|---:|---:|
{chr(10).join(scenario_rows)}

S1 resume o mínimo e o máximo das 18 perturbações. S6 é a maior mudança: Spearman {br(scenarios['S6']['spearman_vs_S0'],4)}, abaixo da referência de 0,90, com 70% de sobreposição no top 10 e no top 20. S0 contra a configuração anterior, reproduzida como S5, tem Spearman {br(old_rho,4)}, acima do limite de 0,95 definido no briefing.

## Limitações para a interpretação

- O ranking é uma prioridade relativa condicionada aos dados e julgamentos usados; não representa previsão de venda ou lucro.
- Sem identificador de pedido, não se inferem compras casadas nem pedidos com múltiplos itens.
- A matriz positiva simétrica não separa influência exercida e recebida na entrada; R e C são calculados no DEMATEL e definidos corretamente nos relatórios.
- A base aponta 32 famílias da Classe A com margem acumulada negativa. Os registros não permitem decidir se custos maiores que preços refletem condições válidas ou erro de lançamento.
- A base é um recorte: cerca de 342 registros não entraram na análise e a lista dos excluídos não foi preservada; a cobertura mensal é irregular e julho de 2026 é parcial.
- O preço unitário registrado é um preço médio por linha, não um preço de tabela nem o preço de uma transação individual.

## Arquivos de apoio

Os gráficos G1–G9 e as tabelas T1–T10 acompanham este repositório em `resultados/framework/`. O arquivo `docs/RESPOSTAS_BRIEFING.md` registra as respostas às perguntas metodológicas, incluindo a conferência de margem e o inventário dos gráficos. A caracterização dos registros excluídos, da cobertura mensal e da natureza do preço está em `docs/LIMITACOES_DADOS_E_PRECO.md`.
"""

    top_rule = DATA["rules"][0] if DATA["rules"] else None
    rules_note = "Foram calculadas {len(DATA['rules'])} regras a partir dos {base['records']} registros; suporte mínimo 5%, confiança mínima 30%." if top_rule else "Nenhuma regra foi encontrada."
    negative_coverage = DATA["negative_coverage"]
    positive_coverage = DATA["positive_coverage"]
    top10 = ranking[:10]
    top10_technical = "\n".join(
        f"| {r['rank']} | {r['family']} | {br(r['final_score'],3)} | {r['abc_rank']} |"
        for r in top10
    )
    scenario_detail = []
    scenario_detail.append(
        f"| S1 | ±20% em cada um dos nove pesos (18 rodadas) | {br(s1['spearman_min'],4)} a {br(s1['spearman_max'],4)} | {br(s1['top10_min_pct'],0)} a {br(s1['top10_max_pct'],0)} | {br(s1['top20_min_pct'],0)} a {br(s1['top20_max_pct'],0)} | {', '.join(s1['entram_top10']) or 'Nenhuma'} | {', '.join(s1['saem_top10']) or 'Nenhuma'} |"
    )
    for key in ("S2", "S3", "S4", "S5", "S6", "S7", "S8"):
        c = scenarios[key]
        scenario_detail.append(
            f"| {key} | {scenario_labels[key]} | {br(c['spearman_vs_S0'],4)} | {br(c['top10_overlap_pct'],0)} | {br(c['top20_overlap_pct'],0)} | {', '.join(c['enter_top10']) or 'Nenhuma'} | {', '.join(c['leave_top10']) or 'Nenhuma'} |"
        )

    technical = f"""# Relatório técnico: AHP, DEMATEL e WSM

**Versão:** rodada final S0  
**Base:** `{base['file']}`  
**Registros:** {base['records']}  
**Unidade de análise do ranking:** {qualification['family_count']} famílias da Classe A qualificadas
**Ambiente:** Python {DATA['software_versions']['python']}, NumPy {DATA['software_versions']['numpy']}, pandas {DATA['software_versions']['pandas']}, Matplotlib {DATA['software_versions']['matplotlib']}

## 1. Escopo e proveniência

A execução usa a base de vendas fornecida pela empresa, com {base['records']} registros ({first_date} a {last_date}) e {DATA['family_count_total']} famílias distintas. A caracterização geral ABC e a adaptação da matriz BCG usam o universo completo. O DEMATEL e o WSM usam somente as {qualification['family_count']} famílias da Classe A qualificadas, registradas em `src/framework/familias_qualificadas.json`.

- SHA-256 da base: `{base['sha256']}`.
- Regra Apriori: suporte mínimo 5%; confiança mínima 30%; {DATA['association_rules']} regras nos {base['records']} registros.
- O campo de pedido não existe. As regras medem coocorrência de atributos dentro dos registros, não pedidos com mais de um produto.
- `Preco_Unitario` é o preço unitário médio de venda apurado por linha, não um preço de tabela nem o preço de uma transação individual. A cobertura mensal é irregular e o recorte excluiu registros sem classificação e campos inconsistentes; detalhes em `docs/LIMITACOES_DADOS_E_PRECO.md`.

## 2. AHP

As matrizes foram montadas a partir dos julgamentos numéricos do respondente, com média geométrica e cálculo do autovetor principal. As três rodadas de maximização de valor estão na planilha: CR recalculados 0,2541, 0,1009 e 0,0559; somente a terceira compõe S0.

| Matriz | CR recalculado |
|---|---:|
{cr_rows}

| Critério | Peso global (%) | Sentido em S0 |
|---|---:|---|
{weight_rows}

O bloco 2×2 de aderência tem RC zero por construção; isso não é descrito como consistência perfeita do respondente. A disponibilidade permanece com nota 9 em todos os quatro tipos, peso de 18,53%, e contribuição constante para as {qualification['family_count']} famílias.

## 3. DEMATEL positivo

As regras Apriori são obtidas dos {base['records']} registros. Para cada par de famílias da coorte, aplicam-se as regras cujos antecedentes e consequentes ligam atributos distintos. O nível de lift é ponderado pela confiança. S0 usa os intervalos fixos:

{lift_rows}

A matriz de entrada positiva é mantida simétrica. O cálculo não separa na matriz a direção entre antecedente e consequente; essa simetria é uma limitação metodológica declarada. A cobertura da rede positiva entre os pares das {qualification['family_count']} famílias é {percent(positive_coverage)}.

S2 usa limites observados por quartis: Q1 = {br(qcuts[0],4)}, Q2 = {br(qcuts[1],4)} e Q3 = {br(qcuts[2],4)}.

## 4. DEMATEL negativo

Para cada par `i,j`:

`dpreco(i,j) = |preco_i - preco_j| / max(preco_i, preco_j)`  
`canib(i,j) = Jaccard(i,j) × dpreco(i,j)`

S0 discretiza os valores positivos por quartis 0,25, 0,50 e 0,75. Não aplica ponderação por volume e mantém o critério como custo, invertendo a nota antes da soma WSM. S4 testa proximidade de preço sem ponderação por volume; S5 adiciona essa ponderação, reproduzindo a configuração anterior.

A cobertura negativa é {percent(negative_coverage)} dos pares avaliados nas {qualification['family_count']} famílias.

## 5. DEMATEL e WSM

`X = D / max(máxima soma de linha, máxima soma de coluna)`  
`T = X(I - X)⁻¹`  
`R = soma da linha = influência exercida`  
`C = soma da coluna = influência recebida`  
`R + C = proeminência; R - C = relação`

O WSM calcula `F_i = Σ_j (e_ij × w_j)` para as nove notas normalizadas. S0 trata interdependências negativas e dependência de fornecedor como custo; exigência técnica é benefício. S8 testa exigência como custo. S7 remove a disponibilidade e renormaliza os demais pesos.

## 6. Resultado S0

| Posição WSM | Família | F | Posição ABC |
|---:|---|---:|---:|
{top10_technical}

S0 processa {base['records']} registros, encontra {DATA['association_rules']} regras e classifica {DATA['family_count_class_a']} famílias na unidade de análise. Cobertura positiva: {percent(positive_coverage)}; cobertura negativa: {percent(negative_coverage)}; famílias desconectadas nas duas redes: {DATA['disconnected_families']}; grupos com vetor de atributos idêntico: {len(DATA['identical_attribute_groups'])}.

Contra ABC, Spearman = {br(abc['spearman'],4)}, top 10 em comum = {abc['top10_common']}, top 20 em comum = {abc['top20_common']}; subiram {abc['subiram']}, desceram {abc['desceram']}, mesma posição {abc['mesma_posicao']}.

## 7. Sensibilidade S1–S8

| Cenário | Alteração | Spearman vs. S0 | Top 10 (%) | Top 20 (%) | Entram no top 10 | Saem do top 10 |
|---|---|---:|---:|---:|---|---|
{chr(10).join(scenario_detail)}

S1 resume a faixa das 18 rodadas; as listas de entrada e saída são a união das famílias que apareceram em qualquer uma delas. S6 apresenta Spearman {br(scenarios['S6']['spearman_vs_S0'],4)}, abaixo da linha de referência 0,90. S0 comparado a S5 tem Spearman {br(old_rho,4)}, acima do corte de 0,95 estabelecido para a diferença frente à configuração de 07/10.

## 8. Outras verificações

- ABC: Classe A = {qualification['family_count']} famílias e {percent(DATA['class_abc']['A']['revenue_pct'])} do faturamento; Classe B = {DATA['class_abc']['B']['families']}; Classe C = {DATA['class_abc']['C']['families']}.
- BCG adaptada: {DATA['family_count_total']} famílias, cortes pelas medianas de {br(DATA['bcg_adapted']['median_volume_units'], 0)} unidades e margem bruta de {percent(DATA['bcg_adapted']['median_gross_margin_pct'])}.
- Margens negativas: 32 famílias da Classe A; em 32 dos 33 registros associados, o custo unitário supera o preço. A base não contém auditoria que permita distinguir erro de registro de condição comercial válida.
- G1–G9 são a referência gráfica desta rodada.

## 9. Reprodutibilidade

Na raiz do repositório, com Python 3.12 e as dependências listadas em `requirements.txt`:

```bash
python3 src/framework/gerar_entrega.py
python3 src/framework/gerar_planilhas.py
python3 src/framework/gerar_documentos.py
```

A base consolidada em `data/dados_vendas.json` provém dos CSVs e dos dados fornecidos pela empresa. O pipeline usa os {base['records']} registros para as regras e a caracterização do portfólio, e as {qualification['family_count']} famílias qualificadas para as redes e o ranking. As planilhas exportadas contêm valores estáticos, sem fórmulas.

O ranking é condicionado à base observada, às matrizes AHP e às decisões metodológicas. Não constitui previsão de venda nem substitui a avaliação gerencial.
"""
    return guide, technical



def main() -> None:
    guide, technical = make_docs()
    outputs = [
        ("GUIA_NAO_TECNICO_DO_PROCESSO", guide, "Guia do processo para leitura não técnica"),
        ("RELATORIO_TECNICO_AHP_DEMATEL_WSM", technical, "Relatório técnico AHP DEMATEL WSM"),
    ]
    for stem, content, _title in outputs:
        (DOCS / f"{stem}.md").write_text(content, encoding="utf-8")
    print("Documentos Markdown atualizados:")
    for stem, _, _ in outputs:
        print(f"- docs/{stem}.md")


if __name__ == "__main__":
    main()
