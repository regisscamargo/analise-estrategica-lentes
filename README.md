# Análise Estratégica de Portfólio de Lentes Oftálmicas

Repositório de **apoio técnico a uma pesquisa de mestrado (2026)**. Regis Camargo atuou como **colaborador técnico**, responsável pela implementação dos algoritmos, pela execução do pipeline de resultados e pela documentação; a dissertação é de autoria da pesquisadora responsável. O trabalho investiga como priorizar famílias de lentes em um portfólio com múltiplos atributos e critérios conflitantes, combinando análise descritiva, curva ABC, matriz BCG adaptada, regras de associação e um framework de decisão integrado por **AHP**, **DEMATEL** e **WSM**.

| | |
|---|---|
| **Base analisada** | 200 registros · 193 famílias · jul/2025 a jul/2026 |
| **Métodos** | Estatística descritiva · ABC · BCG adaptada · Apriori · AHP · DEMATEL · WSM |
| **Saídas** | Ranking S0 · 8 cenários de sensibilidade · 44 figuras · 3 planilhas · relatórios Markdown |
| **Linguagem** | Python 3.12+ |
| **Licença** | Apache License 2.0 — ver [`LICENSE`](LICENSE) e [`NOTICE`](NOTICE) |

---

## Sumário

1. [Contexto e objetivo](#1-contexto-e-objetivo)
2. [Proveniência dos dados](#2-proveniência-dos-dados)
3. [Decisões adotadas](#3-decisões-adotadas)
4. [Estrutura do repositório](#4-estrutura-do-repositório)
5. [Formato dos dados](#5-formato-dos-dados)
6. [Instalação e reprodução](#6-instalação-e-reprodução)
7. [Resultados principais](#7-resultados-principais)
8. [Recorte da base, meses, produtos e preço](#8-recorte-da-base-meses-produtos-e-preço)
9. [Documentação complementar](#9-documentação-complementar)
10. [Como citar](#10-como-citar)
11. [Licença e créditos](#11-licença-e-créditos)

---

## 1. Contexto e objetivo

A empresa parceira comercializa lentes oftálmicas organizadas em **famílias** que combinam tipo de lente, índice de refração, material e revestimento. Cada família disputa recursos produtivos e atende a exigências técnicas diferentes. A pergunta central da pesquisa é:

> **Como ordenar as famílias de lentes por prioridade estratégica quando faturamento, margem, volume, interdependências e critérios operacionais apontam em direções diferentes?**

Para responder, o estudo executa quatro camadas complementares:

| Camada | O que entrega |
|---|---|
| **Caracterização do portfólio** | Resumos por família, tipo, material e revestimento; curva ABC; matriz BCG adaptada |
| **Mineração de regras** | Padrões de coocorrência entre atributos e entre famílias |
| **Framework de decisão** | Pesos AHP, redes DEMATEL positiva e negativa e nota WSM por família |
| **Análise de sensibilidade** | Nove cenários (S0 a S8) para medir a estabilidade do ranking |

Os resultados são entregues como ranking, figuras, tabelas, planilhas e relatórios — todos reproduzíveis a partir dos códigos deste repositório.

---

## 2. Proveniência dos dados

Os registros analisados foram obtidos dos **arquivos CSV e das planilhas fornecidos pela empresa parceira** e consolidados em `data/dados_vendas.json` (com sua equivalente tabular em `data/dados_vendas.csv`). Trata-se de **dados reais de vendas**, não de dados simulados, sintéticos, fictícios ou criados para este repositório. Antes da inclusão neste repositório, **nomes de clientes e quaisquer identificadores sensíveis foram removidos**. Permanecem somente atributos de produto, quantidades, valores e datas, necessários à análise.

| Característica | Valor |
|---|---|
| Natureza dos dados | Registros reais de vendas da empresa parceira, anonimizados |
| Registros | 200 |
| Famílias distintas | 193 |
| Unidades vendidas | 822 |
| Faturamento | R$ 270.088,32 |
| Margem acumulada | R$ 33.196,72 (12,30%) |
| Período observado | 2025-07-08 a 2026-07-08 |
| SHA-256 da base | `9851abec0506e870082a5479a6bdef7463360909b1c18e4738c0caed94108c0b` |

A base publicada é o **insumo oficial** da pesquisa. O repositório não inclui rotina de construção da base: contém apenas os códigos efetivamente utilizados para obter os resultados, acompanhados das entradas necessárias (julgamentos AHP, notas do painel e coorte de famílias).

> O recorte sofrido no tratamento original, a cobertura mensal irregular e a natureza do campo de preço estão documentados na [seção 8](#8-recorte-da-base-meses-produtos-e-preço) e em [`docs/LIMITACOES_DADOS_E_PRECO.md`](docs/LIMITACOES_DADOS_E_PRECO.md).

---

## 3. Decisões adotadas

### 3.1 Decisões de curadoria e publicação

| Decisão | O que foi feito | Motivo e efeito |
|---|---|---|
| **Base única de entrada** | Todos os scripts leem `data/dados_vendas.json`; um caminho alternativo pode ser passado por `DADOS_VENDAS` | Elimina divergência entre cópias e torna a reprodução determinística |
| **Somente código usado na pesquisa** | Publicados os scripts de análise, o framework e seus arquivos de entrada; sem rotinas de construção da base | O repositório reflete exatamente o que produziu os resultados |
| **Anonimização** | Identificadores de clientes e unidades comerciais removidos; apenas atributos de produto permanecem | Permite publicação sem exposição de dados sensíveis |
| **Separação de responsabilidades** | `data/` (insumo), `src/` (código), `resultados/` (saídas), `docs/` (relatórios) | Facilita auditoria e reexecução sem misturar artefatos |
| **Planilhas reproduzíveis** | Exportação em Python com `openpyxl`, sem dependência de ferramenta proprietária | Qualquer pessoa com `requirements.txt` refaz as três planilhas |
| **Valores estáticos nas planilhas** | Sem fórmulas: cada célula contém o valor calculado | Evita resultados divergentes por reconfiguração de planilha eletrônica |
| **Relatórios em Markdown** | Documentos versionados em `docs/`; PDFs mantidos apenas para as figuras G1–G9 | Texto revisável via Git; figuras prontas para publicação |
| **Versionamento de dependências** | `requirements.txt` com versões fixadas das quatro bibliotecas usadas | Ambiente reproduzível |

### 3.2 Decisões metodológicas

| Etapa | Decisão | Parâmetros e efeito |
|---|---|---|
| **Universo da caracterização** | ABC, BCG e estatística descritiva usam as 193 famílias e os 200 registros | Retrata o portfólio completo |
| **Coorte do ranking** | DEMATEL e WSM usam as 83 famílias da Classe A listadas em `src/framework/familias_qualificadas.json` | Mantém a unidade de análise do framework comparável à qualificação original |
| **Curva ABC** | Cortes em 80% e 95% de faturamento acumulado | A: 83 famílias (79,95%); B: 60 (15,04%); C: 50 (5,01%) |
| **Matriz BCG adaptada** | Medianas da coorte: volume = 3 unidades e margem bruta = 10,88%; "alto" = maior ou igual à mediana | Cada família cai em um dos quatro quadrantes |
| **Regras de associação** | Apriori com suporte mínimo 5% e confiança mínima 30% | 21 regras; medem **coocorrência de atributos no registro**, não compras agrupadas |
| **AHP** | Nove critérios, 13 comparações par a par, média geométrica e autovetor principal | Três rodadas de valor: duas descartadas por CR 0,2541 e 0,1010; válida com CR 0,0559. Matriz de dimensões com CR 0,0978 |
| **respondente único** | Média geométrica mantida no código mesmo com um julgador | Permite ampliar o painel no futuro sem mudar o cálculo |
| **DEMATEL positivo** | Intensidade derivada do lift das regras, ponderada pela confiança; discretização por quartis | Matriz simétrica: não separa antecedente de consequente na entrada |
| **DEMATEL negativo** | Risco de canibalização = Jaccard × diferença relativa de preço | Tratado como critério de custo no WSM |
| **WSM** | `F_i = Σ (nota_ij × peso_j)`, com critérios de custo invertidos antes da soma | Produz a nota final por família |
| **Sensibilidade** | S0 como cenário principal; S1–S8 testam pesos, cortes, redes, critérios e sentidos | S5 reproduz a configuração anterior (ρ = 0,9926); S6 é o maior desvio (ρ = 0,8695) |
| **Validação de margem** | `Margem = (Preço unitário − Custo unitário) × Quantidade` conferida nos 200 registros | Garante coerência interna de valor total, margem e percentual |

---

## 4. Estrutura do repositório

```text
analise-estrategica-lentes/
├── README.md                 # visão geral, decisões e reprodução
├── LICENSE                   # Apache License 2.0
├── NOTICE                    # aviso de copyright e proveniência
├── requirements.txt          # dependências com versões fixadas
├── .gitignore
├── data/                     # insumo anonimizado
│   ├── dados_vendas.json     # base completa (200 registros)
│   ├── dados_vendas.csv      # base completa em formato tabular
│   ├── classe_a_familias.csv # 83 famílias agregadas
│   └── classe_a_registros.csv# 88 registros detalhados da Classe A
├── src/                      # códigos da pesquisa
│   ├── analise_vendas.py     # resumo descritivo e relatório
│   ├── analise_avancada.py   # filtros, sazonalidade e BCG
│   ├── analise_atributos.py  # cruzamentos e curva ABC
│   ├── mineracao_regras.py   # Apriori
│   ├── visualizacao_graficos.py
│   ├── painel_decisao.py     # ações estratégicas por família
│   ├── resumo_dados.py       # inspeção da base tabular
│   └── framework/
│       ├── framework_ahp_dematel_wsm.py  # núcleo dos cálculos
│       ├── gerar_entrega.py              # resultados, tabelas e figuras
│       ├── gerar_planilhas.py            # exportação XLSX
│       ├── gerar_documentos.py           # relatórios Markdown
│       ├── figuras_capitulo4.py          # figuras G1–G9
│       ├── entradas_julgamentos_ahp.json
│       ├── entradas_notas_painel.json
│       ├── familias_qualificadas.json
│       └── tabelas_payload.json
├── resultados/
│   ├── relatorio_vendas.md
│   ├── graficos/                 # 10 figuras executivas
│   ├── graficos/analise_vendas/  # 6 figuras descritivas
│   ├── graficos_decisao/         # 9 figuras de decisão
│   ├── analise_atributos/        # 10 cruzamentos e heatmaps
│   └── framework/
│       ├── resultado_framework.json
│       ├── numeros_da_rodada.md
│       ├── legendas_figuras.md
│       ├── figuras/              # G1–G9 em PNG e PDF
│       └── *.xlsx                # 3 planilhas rastreáveis
└── docs/                     # relatórios e apoio metodológico
    ├── RELATORIO_TECNICO_AHP_DEMATEL_WSM.md
    ├── GUIA_NAO_TECNICO_DO_PROCESSO.md
    ├── DOCUMENTO_ENTREGA_ALGORITMOS.md
    ├── MANUAL_ALGORITMOS_VENDAS.md
    ├── LIMITACOES_DADOS_E_PRECO.md
    ├── INFO_PARA_FORMS_AHP.md
    ├── METODOLOGIA_TECNICA.md
    ├── ATRIBUTOS_LENTES_OCULOS.md
    ├── PALAVRAS_CHAVE_BUSCA_BIBLIOGRAFICA.md
    ├── RESPOSTAS_BRIEFING.md
    └── ANEXO_BRIEFING_TECNICO_V3.md
```

---

## 5. Formato dos dados

Cada registro em `data/dados_vendas.json` contém:

| Campo | Tipo | Descrição |
|---|---|---|
| `Familia` | string | Família comercial do produto |
| `Tipo` | string | `BIFOCAL`, `MONOFOCAL`, `OCUPACIONAL` ou `PROGRESSIVA` |
| `Indice` | string | Índice de refração (1.50 a 1.74) |
| `Material` | string | `CR-39`, `POLI`, `ULTRAVEX`, `Trivex` ou `High-Index` |
| `Revestimento` | string | `AR`, `Blue Care`, `Fotossensivel`, `Incolor` ou `PhotoMax` |
| `Quantidade` | inteiro | Unidades vendidas no registro |
| `Preco_Unitario` | número | Preço unitário médio apurado por linha |
| `Custo_Unitario` | número | Custo unitário em reais |
| `Valor_Total` | número | `Quantidade × Preco_Unitario` |
| `Margem` | número | `(Preco_Unitario − Custo_Unitario) × Quantidade` |
| `Margem_Pct` | número | `Margem / Valor_Total × 100`, arredondado a duas casas |
| `Data_Venda` | string ISO | Data no formato `AAAA-MM-DD` |

Exemplo:

```json
{
  "Familia": "BVS PRECISION EASY 1.50 CR-39 (LONGE)",
  "Tipo": "MONOFOCAL",
  "Indice": "1.50",
  "Material": "High-Index",
  "Revestimento": "Fotossensivel",
  "Quantidade": 2,
  "Preco_Unitario": 233.83,
  "Custo_Unitario": 157.81,
  "Valor_Total": 467.66,
  "Margem": 152.04,
  "Margem_Pct": 32.51,
  "Data_Venda": "2025-10-23"
}
```

---

## 6. Instalação e reprodução

Requer **Python 3.12 ou superior**. Validado com Python 3.14.6, NumPy 2.5.4, pandas 3.1.0, Matplotlib 3.11.2 e openpyxl 3.1.5.

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

### Análises descritivas e gráficos

```bash
python3 src/analise_vendas.py
python3 src/analise_avancada.py
python3 src/analise_atributos.py
python3 src/mineracao_regras.py
python3 src/visualizacao_graficos.py
python3 src/painel_decisao.py
python3 src/resumo_dados.py
```

Para usar outra base, defina `DADOS_VENDAS`:

```bash
DADOS_VENDAS=/caminho/para/outra_base.json python3 src/analise_vendas.py
```

### Framework AHP + DEMATEL + WSM

Executar nesta ordem:

```bash
python3 src/framework/gerar_entrega.py     # resultados, tabelas e figuras
python3 src/framework/gerar_planilhas.py   # planilhas XLSX
python3 src/framework/gerar_documentos.py  # relatórios Markdown
```

`gerar_entrega.py` recalcula S0 e os cenários S1–S8 e reescreve `resultados/framework/`. `gerar_planilhas.py` consome `src/framework/tabelas_payload.json` e grava as três planilhas. `gerar_documentos.py` atualiza os dois relatórios em `docs/`. Os julgamentos AHP, as notas do painel e a coorte de 83 famílias já estão em `src/framework/`.

---

## 7. Resultados principais

### 7.1 Portfólio

| Métrica | Valor |
|---|---:|
| Registros | 200 |
| Famílias | 193 |
| Unidades | 822 |
| Faturamento | R$ 270.088,32 |
| Margem | R$ 33.196,72 (12,30%) |

### 7.2 Curva ABC

| Classe | Famílias | Faturamento | Participação |
|---|---:|---:|---:|
| A | 83 | R$ 215.929,23 | 79,95% |
| B | 60 | R$ 40.616,37 | 15,04% |
| C | 50 | R$ 13.542,72 | 5,01% |

### 7.3 Pesos AHP do cenário S0

| Critério | Peso | Sentido |
|---|---:|---|
| Interdependências positivas | 31,94% | benefício |
| Margem bruta | 28,38% | benefício |
| Disponibilidade de recursos produtivos | 18,53% | benefício |
| Faturamento no período | 7,32% | benefício |
| Grau de personalização | 5,10% | benefício |
| Interdependências negativas | 3,55% | custo |
| Volume vendido | 3,14% | benefício |
| Dependência de fornecedor | 1,02% | custo |
| Exigência técnica da surfaçagem | 1,02% | benefício |

### 7.4 Ranking e sensibilidade

| Indicador | Valor |
|---|---:|
| Primeira família no WSM | MF PRECISION DIGITAL 1.67 ULTRAVEX CZ (PERTO) |
| Spearman WSM × ABC | 0,0931 |
| Famílias em comum no top 10 | 3 |
| Spearman S0 × configuração anterior (S5) | 0,9926 |
| Spearman S0 × S6 (maior desvio) | 0,8695 |
| Regras de associação | 21 |
| Cobertura da rede positiva | 35,38% |
| Cobertura da rede negativa | 66,59% |

O detalhamento completo — matrizes, cenários, apêndices e limitações — está em [`docs/RELATORIO_TECNICO_AHP_DEMATEL_WSM.md`](docs/RELATORIO_TECNICO_AHP_DEMATEL_WSM.md).

---

## 8. Recorte da base, meses, produtos e preço

As duas respostas pedidas — **(1) registros descartados, meses e produtos específicos como limitação** e **(2) a natureza do preço de venda** — estão resumidas a seguir e detalhadas em [`docs/LIMITACOES_DADOS_E_PRECO.md`](docs/LIMITACOES_DADOS_E_PRECO.md).

| Item | Resposta |
|---|---|
| **Registros descartados** | O material bruto reunia ~542 linhas; **200** foram mantidas e **~342 excluídas**. Motivos documentados: formato `.xls` de leitura difícil, campos obrigatórios vazios ou inconsistentes, planilha classificada com apenas 49 linhas e valores considerados inválidos. A lista dos excluídos não foi preservada — a base é um **recorte**, não um censo. |
| **Meses descartados** | Não há registro documental de meses inteiros excluídos. A cobertura vai de **jul/2025 a jul/2026**, com densidade irregular: 22 registros em out/nov/dez de 2025, 10 em mar/2026 e **5 em jul/2026 (mês parcial)**. Documentos antigos citam nov/2025 e dez/2025–mar/2026; a divergência não foi resolvida. |
| **Produtos específicos** | A linha **sem classificação de família** do relatório original (1 unidade, R$ 244,11) não entra na base. Linhas com identificação de cliente foram removidas na anonimização. As 83 famílias da Classe A são **corte analítico** da curva ABC, não descarte: as demais permanecem na caracterização geral das 193 famílias. |
| **Ressalva** | Embora um critério registrado fosse remover valores negativos, **77 registros seguem com margem negativa** (−R$ 13.644,49). Devem ser validados com a empresa antes de qualquer decisão comercial. |

| Pergunta sobre o preço | Resposta |
|---|---|
| É o preço efetivo de cada transação? | **Não.** `Preco_Unitario` é o preço **médio por linha** apurado no período; não existe identificador de pedido. |
| É uma tabela de preços? | **Não.** Há 200 preços distintos em 200 registros, e a mesma família aparece com valores diferentes (ex.: `LT PRECISION 1.59 Trivex MA (PERTO)`: R$ 423,32 / 248,19 / 368,90). |
| Como citar na dissertação | "Preço unitário médio de venda por registro, conforme consolidado dos relatórios fornecidos pela empresa." |
| Dá para separar preço de lista, desconto e preço efetivo? | **Não.** A base não registra descontos, promoções, condições comerciais nem vigência de tabela. |

### Outras limitações

- A base não contém identificador de pedido; as regras de associação medem coocorrência de atributos no registro, não compras agrupadas.
- A matriz DEMATEL positiva é simétrica e não distingue a direção antecedente → consequente na entrada.
- Julgamentos AHP vieram de um único respondente; os pesos descrevem suas escolhas e não são universais.
- O ranking é uma prioridade relativa condicionada aos dados e aos julgamentos; não é previsão de vendas nem substitui a avaliação gerencial.

Detalhamento completo em [`docs/LIMITACOES_DADOS_E_PRECO.md`](docs/LIMITACOES_DADOS_E_PRECO.md).

---

## 9. Documentação complementar

| Documento | Conteúdo |
|---|---|
| [`docs/RELATORIO_TECNICO_AHP_DEMATEL_WSM.md`](docs/RELATORIO_TECNICO_AHP_DEMATEL_WSM.md) | Matrizes, pesos, cenários e verificações do framework |
| [`docs/GUIA_NAO_TECNICO_DO_PROCESSO.md`](docs/GUIA_NAO_TECNICO_DO_PROCESSO.md) | Explicação do método em linguagem acessível |
| [`docs/DOCUMENTO_ENTREGA_ALGORITMOS.md`](docs/DOCUMENTO_ENTREGA_ALGORITMOS.md) | Relatório metodológico completo da análise de portfólio |
| [`docs/MANUAL_ALGORITMOS_VENDAS.md`](docs/MANUAL_ALGORITMOS_VENDAS.md) | Guia prático e glossário |
| [`docs/LIMITACOES_DADOS_E_PRECO.md`](docs/LIMITACOES_DADOS_E_PRECO.md) | Descartes, cobertura mensal, produtos excluídos e natureza do preço |
| [`docs/METODOLOGIA_TECNICA.md`](docs/METODOLOGIA_TECNICA.md) | Fundamentação teórica da análise exploratória e do portfólio |
| [`docs/INFO_PARA_FORMS_AHP.md`](docs/INFO_PARA_FORMS_AHP.md) | Subsídios para o formulário de comparações par a par |
| [`docs/RESPOSTAS_BRIEFING.md`](docs/RESPOSTAS_BRIEFING.md) · [`docs/ANEXO_BRIEFING_TECNICO_V3.md`](docs/ANEXO_BRIEFING_TECNICO_V3.md) | Respostas e decisões do briefing metodológico |
| [`docs/ATRIBUTOS_LENTES_OCULOS.md`](docs/ATRIBUTOS_LENTES_OCULOS.md) · [`docs/PALAVRAS_CHAVE_BUSCA_BIBLIOGRAFICA.md`](docs/PALAVRAS_CHAVE_BUSCA_BIBLIOGRAFICA.md) | Apoio conceitual e busca bibliográfica |

---

## 10. Como citar

```text
CAMARGO, Regis (colaboração técnica). Análise estratégica de portfólio de lentes oftálmicas:
AHP, DEMATEL e WSM. Repositório de código e resultados, 2026.
URL: https://github.com/regisscamargo/analise-estrategica-lentes
```

A dissertação de mestrado é de autoria da pesquisadora responsável; este repositório registra apenas a contribuição técnica de Regis Camargo. Ao descrever a base, usar a redação recomendada na [seção 8](#8-recorte-da-base-meses-produtos-e-preço).

---

## 11. Licença e créditos

Distribuído sob a **Apache License, Version 2.0**. O texto integral está em [`LICENSE`](LICENSE) e o aviso de atribuição em [`NOTICE`](NOTICE). O corpo da licença foi mantido conforme a versão oficial; apenas o apêndice de aplicação foi preenchido com o copyright.

**Colaboração técnica:** Regis Camargo — implementação dos algoritmos, execução do pipeline de resultados e documentação deste repositório (2026). A dissertação de mestrado é de autoria da pesquisadora responsável.
