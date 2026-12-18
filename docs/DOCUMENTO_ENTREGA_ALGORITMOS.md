# Análise de atributos de lentes: relatório metodológico

**Pesquisa:** Análise estratégica de portfólio de lentes oftálmicas  
**Colaboração técnica:** Regis Camargo — implementação e documentação do pipeline  
**Ano:** 2026  
**Dissertação:** de autoria da pesquisadora responsável; este documento registra a colaboração técnica.

---

## 1. Introdução

Este documento descreve a base de dados, os códigos e os resultados da pesquisa sobre o portfólio de lentes oftálmicas. A análise combina estatística descritiva, curva ABC, matriz BCG adaptada, regras de associação e um framework de decisão integrado por AHP, DEMATEL e WSM.

Todo o conjunto de registros analisado provém dos arquivos CSV e das planilhas fornecidos pela empresa parceira. A versão publicada é anonimizada: identificadores de clientes e quaisquer dados de identificação foram removidos antes da inclusão neste repositório.

---

## 2. Base de dados

### 2.1 Proveniência

Os 200 registros consolidados em `data/dados_vendas.json` (e sua equivalente tabular `data/dados_vendas.csv`) foram extraídos e normalizados a partir dos CSVs e dos dados fornecidos pela empresa. Cada linha corresponde a um registro de venda de lente e conserva apenas os atributos necessários à pesquisa.

| Arquivo | Conteúdo |
|---|---|
| `data/dados_vendas.json` | Base completa em JSON (200 registros) |
| `data/dados_vendas.csv` | Base completa em formato tabular |
| `data/classe_a_familias.csv` | 83 famílias da Classe A agregadas |
| `data/classe_a_registros.csv` | 88 registros detalhados das famílias da Classe A |

### 2.2 Estrutura de cada registro

```json
{
  "Familia": "MF PRECISION HD 1.50 CR-39 (INT)",
  "Tipo": "MONOFOCAL",
  "Indice": "1.50",
  "Material": "CR-39",
  "Revestimento": "Incolor",
  "Quantidade": 5,
  "Preco_Unitario": 120.00,
  "Custo_Unitario": 85.00,
  "Valor_Total": 600.00,
  "Margem": 175.00,
  "Margem_Pct": 29.2,
  "Data_Venda": "2025-10-15"
}
```

### 2.3 Domínios observados

| Atributo | Valores distintos |
|---|---|
| Tipo de lente | BIFOCAL, MONOFOCAL, OCUPACIONAL, PROGRESSIVA |
| Material | CR-39, POLI, ULTRAVEX, Trivex, High-Index |
| Revestimento | AR, Blue Care, Fotossensivel, Incolor, PhotoMax |
| Índice de refração | 1.50, 1.56, 1.59, 1.60, 1.67, 1.74 |
| Período | 2025-07-08 a 2026-07-08 |

**Integridade:** SHA-256 da base: `9851abec0506e870082a5479a6bdef7463360909b1c18e4738c0caed94108c0b`.

---

## 3. Códigos da pesquisa

Os scripts estão em `src/`. Todos leem a base em `data/dados_vendas.json` por padrão e podem receber um caminho alternativo pela variável de ambiente `DADOS_VENDAS`.

| Script | Função | Saída principal |
|---|---|---|
| `src/analise_vendas.py` | Rankings, resumos por tipo/material e relatório textual | `resultados/relatorio_vendas.md` |
| `src/analise_avancada.py` | Filtros por período, sazonalidade e matriz BCG | console |
| `src/analise_atributos.py` | Cruzamentos de atributos, curva ABC e resumo executivo | `resultados/analise_atributos/` |
| `src/mineracao_regras.py` | Regras de associação (Apriori) | console |
| `src/visualizacao_graficos.py` | Gráficos executivos | `resultados/graficos/` |
| `src/painel_decisao.py` | Classificação das famílias em ações estratégicas | `resultados/graficos_decisao/` |
| `src/resumo_dados.py` | Resumo da base tabular | console |
| `src/framework/framework_ahp_dematel_wsm.py` | AHP, DEMATEL e WSM | funções reutilizadas pelo pipeline |
| `src/framework/gerar_entrega.py` | Recalcula S0–S8, tabelas e figuras | `resultados/framework/` |
| `src/framework/gerar_planilhas.py` | Exporta as três planilhas de resultados | `resultados/framework/*.xlsx` |
| `src/framework/gerar_documentos.py` | Atualiza os relatórios em Markdown | `docs/` |

### 3.1 Análise descritiva

`analise_vendas.py` agrega os registros por família e calcula:

- top 10 por quantidade, margem total e valor de vendas;
- resumo por tipo de lente e por material;
- totais de quantidade, faturamento e margem.

### 3.2 Análise avançada e matriz BCG

`analise_avancada.py` permite filtrar por período, família, tipo e material, examina a sazonalidade por dia da semana e classifica cada família segundo a matriz BCG adaptada:

```
volume >= mediana  E  margem >= mediana  -> ESTRELA
volume >= mediana  E  margem <  mediana  -> VACA LEITEIRA
volume <  mediana  E  margem >= mediana  -> OPORTUNIDADE
volume <  mediana  E  margem <  mediana  -> ABACAXI
```

### 3.3 Análise de atributos

`analise_atributos.py` cruza Tipo × Material × Revestimento, calcula a curva ABC e produz heatmaps e um resumo executivo. A classificação de cada combinação considera margem e volume relativos à mediana.

### 3.4 Mineração de regras

`mineracao_regras.py` aplica o algoritmo Apriori com suporte mínimo de 5% e confiança mínima de 30%. As regras descrevem a coocorrência de atributos nos registros; a base não possui identificador de pedido, portanto não representam compras agrupadas.

### 3.5 Framework AHP + DEMATEL + WSM

O pipeline em `src/framework/` segue quatro etapas:

1. **AHP:** 13 comparações par a par, média geométrica e autovetor principal para os nove critérios.
2. **DEMATEL positivo:** relações de coocorrência medidas pelo lift das regras de associação.
3. **DEMATEL negativo:** canibalização medida por Jaccard × diferença relativa de preço.
4. **WSM:** `F_i = Σ_j (e_ij × w_j)`, com os critérios de custo invertidos antes da soma.

A unidade de análise do ranking é a coorte de 83 famílias da Classe A (`src/framework/familias_qualificadas.json`); a caracterização geral usa as 193 famílias da base. O cenário principal é S0, comparado aos cenários de sensibilidade S1–S8.

---

## 4. Resultados

### 4.1 Resumo geral

| Métrica | Valor |
|---|---:|
| Registros | 200 |
| Unidades vendidas | 822 |
| Faturamento | R$ 270.088,32 |
| Margem total | R$ 33.196,72 (12,3%) |
| Famílias distintas | 193 |
| Período | Jul 2025 – Jul 2026 |

### 4.2 Por tipo de lente

| Tipo | Quantidade | Faturamento | Margem |
|---|---:|---:|---:|
| PROGRESSIVA | 224 | R$ 113.963,19 | 8,4% |
| BIFOCAL | 258 | R$ 82.970,44 | 17,4% |
| OCUPACIONAL | 191 | R$ 41.428,56 | 11,8% |
| MONOFOCAL | 149 | R$ 31.726,13 | 13,8% |

### 4.3 Por material

| Material | Quantidade | Faturamento | Margem |
|---|---:|---:|---:|
| High-Index | 208 | R$ 86.121,64 | 5,6% |
| ULTRAVEX | 224 | R$ 77.153,05 | 25,7% |
| POLI | 144 | R$ 48.979,22 | 6,5% |
| Trivex | 176 | R$ 41.018,94 | 8,1% |
| CR-39 | 70 | R$ 16.815,47 | 12,2% |

### 4.4 Por revestimento

| Revestimento | Quantidade | Faturamento | Margem |
|---|---:|---:|---:|
| Blue Care | 222 | R$ 73.093,84 | 5,1% |
| Fotossensivel | 162 | R$ 56.770,16 | 8,7% |
| AR | 174 | R$ 54.429,71 | 20,8% |
| PhotoMax | 158 | R$ 51.566,30 | 19,6% |
| Incolor | 106 | R$ 34.228,31 | 9,1% |

### 4.5 Framework de decisão

| Indicador | Resultado |
|---|---:|
| Famílias analisadas no ranking | 83 |
| Regras de associação | 21 |
| Spearman WSM × ABC | 0,0931 |
| Famílias em comum no top 10 | 3 |
| Spearman S0 × configuração anterior (S5) | 0,9926 |

O detalhamento dos pesos AHP, das matrizes DEMATEL, dos cenários e das figuras está em `docs/RELATORIO_TECNICO_AHP_DEMATEL_WSM.md` e em `resultados/framework/`.

---

## 5. Estrutura do repositório

```
jana/
├── data/                  # base consolidada e coorte Classe A
├── src/                   # códigos de análise
│   └── framework/         # AHP + DEMATEL + WSM
├── resultados/            # gráficos, tabelas e JSON de resultados
├── docs/                  # relatórios e documentação de apoio
├── requirements.txt
└── README.md
```

---

## 6. Reprodução

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt

python3 src/analise_vendas.py
python3 src/analise_atributos.py
python3 src/visualizacao_graficos.py
python3 src/painel_decisao.py

python3 src/framework/gerar_entrega.py
python3 src/framework/gerar_planilhas.py
python3 src/framework/gerar_documentos.py
```

Os arquivos de entrada do framework (julgamentos AHP, notas e coorte) já estão em `src/framework/`.

---

## 7. Validação e limitações

- A identidade `Margem = (Preço unitário − Custo unitário) × Quantidade` foi conferida nos 200 registros.
- A base é um recorte: cerca de 342 registros do material bruto não foram incorporados e a lista dos excluídos não foi preservada. A cobertura mensal é irregular, com julho de 2026 parcial, e não há registro de meses integralmente descartados.
- A linha sem classificação de família do relatório original foi excluída; as famílias com margem negativa foram mantidas e precisam de validação.
- `Preco_Unitario` é o preço unitário médio de venda apurado por linha, não uma tabela de preços nem o preço de uma transação individual identificada. A base não registra descontos nem condições comerciais.
- A base não contém identificador de pedido; as regras de associação medem coocorrência de atributos no registro.
- A matriz DEMATEL positiva é simétrica: não separa a direção antecedente → consequente na entrada.
- O ranking é uma prioridade relativa condicionada aos dados e aos julgamentos AHP; não é previsão de venda nem substitui avaliação gerencial.

O detalhamento está em [`LIMITACOES_DADOS_E_PRECO.md`](LIMITACOES_DADOS_E_PRECO.md).

---

## 8. Referências metodológicas

1. Boston Consulting Group (1970) — matriz de portfólio.
2. Pareto, V. (1896) — princípio 80/20 e curva ABC.
3. Saaty, T. L. — Analytic Hierarchy Process.
4. Gabus, A. e Fontela, E. — DEMATEL.
5. Agrawal, R. e Srikant, R. — regras de associação e Apriori.
