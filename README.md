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
| Margem acumulada | R$ 33.196,72 (12,29%) |
| Período observado | 2025-07-08 a 2026-07-08 |
| SHA-256 da base | `9851abec0506e870082a5479a6bdef7463360909b1c18e4738c0caed94108c0b` |

A base publicada é o **insumo oficial** da pesquisa. O repositório não inclui rotina de construção da base: contém apenas os códigos efetivamente utilizados para obter os resultados, acompanhados das entradas necessárias (julgamentos AHP, notas do painel e coorte de famílias).

> O recorte sofrido no tratamento original, a cobertura mensal irregular e a natureza do campo de preço estão documentados na [seção 8](#8-recorte-da-base-meses-produtos-e-preço) e em [`docs/LIMITACOES_DADOS_E_PRECO.md`](docs/LIMITACOES_DADOS_E_PRECO.md).

---

## 3. Decisões adotadas

### 3.1 Decisões de curadoria e publicação

| Decisão | O que foi feito | Motivo e efeito |
|---|---|---|
| **Base única de entrada** | Todos os comandos leem `data/dados_vendas.json`; um caminho alternativo pode ser passado por `DADOS_VENDAS` | Elimina divergência entre cópias e torna a reprodução determinística |
| **Somente código usado na pesquisa** | Publicados os módulos de análise, o framework e seus arquivos de entrada; sem rotinas de construção da base | O repositório reflete exatamente o que produziu os resultados |
| **Anonimização** | Identificadores de clientes e unidades comerciais removidos; apenas atributos de produto permanecem | Permite publicação sem exposição de dados sensíveis |
| **Separação de responsabilidades** | `data/` (insumo), `src/lentes/` (código), `tests/` (testes), `resultados/` (saídas), `docs/` (relatórios) | Facilita auditoria e reexecução sem misturar artefatos |
| **Planilhas reproduzíveis** | Exportação em Python com `openpyxl`, sem dependência de ferramenta proprietária | Qualquer pessoa com `pip install -e .` refaz as três planilhas |
| **Valores estáticos nas planilhas** | Sem fórmulas: cada célula contém o valor calculado | Evita resultados divergentes por reconfiguração de planilha eletrônica |
| **Relatórios em Markdown** | Documentos versionados em `docs/`; PDFs mantidos apenas para as figuras G1–G9 | Texto revisável via Git; figuras prontas para publicação |
| **Versionamento de dependências** | `requirements.txt` e `pyproject.toml` com versões fixadas das quatro bibliotecas usadas | Ambiente reproduzível |

### 3.2 Decisões metodológicas

| Etapa | Decisão | Parâmetros e efeito |
|---|---|---|
| **Universo da caracterização** | ABC, BCG e estatística descritiva usam as 193 famílias e os 200 registros | Retrata o portfólio completo |
| **Coorte do ranking** | DEMATEL e WSM usam as 83 famílias da Classe A listadas em `data/entradas/familias_qualificadas.json` | Mantém a unidade de análise do framework comparável à qualificação original |
| **Curva ABC** | Cortes em 80% e 95% de faturamento acumulado | A: 83 famílias (79,95%); B: 60 (15,04%); C: 50 (5,01%) |
| **Matriz BCG adaptada** | Medianas da coorte: volume = 3 unidades e margem bruta = 10,88%; "alto" = maior ou igual à mediana | Cada família cai em um dos quatro quadrantes |
| **Regras de associação** | Apriori com suporte mínimo 5% e confiança mínima 30% | 21 regras; medem **coocorrência de atributos no registro**, não compras agrupadas |
| **AHP** | Nove critérios, 13 comparações par a par, média geométrica e autovetor principal | Três rodadas de valor: duas descartadas por CR recalculado 0,2541 e 0,1009 (informado 0,1010); válida com CR 0,0559. Matriz de dimensões com CR 0,0978 |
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
├── CHANGELOG.md              # histórico de mudanças
├── CITATION.cff              # metadados de citação
├── LICENSE · NOTICE          # licença, copyright e proveniência
├── pyproject.toml            # pacote instalável e comando `lentes`
├── requirements.txt          # dependências com versões fixadas
├── data/                     # insumo anonimizado
│   ├── dados_vendas.json     # base completa (200 registros)
│   ├── dados_vendas.csv      # base completa em formato tabular
│   ├── classe_a_familias.csv # 83 famílias agregadas
│   ├── classe_a_registros.csv# 88 registros detalhados da Classe A
│   └── entradas/             # julgamentos AHP, notas do painel e coorte
├── src/lentes/               # pacote Python
│   ├── __main__.py           # linha de comando
│   ├── comum/                # caminhos, leitura da base e formatação
│   ├── analises/             # descritiva, avançada, atributos, regras,
│   │                         # gráficos, painel e resumo
│   └── framework/            # AHP + DEMATEL + WSM
│       ├── entrega.py          # pipeline principal
│       ├── cenarios.py         # cenários S0–S8 e sensibilidade
│       ├── parametros.py       # decisões metodológicas
│       ├── ahp.py              # pesos e consistência
│       ├── apriori.py          # regras de associação
│       ├── dematel.py          # redes de interdependência
│       ├── wsm.py              # nota final
│       ├── produtos.py         # agregação por família
│       ├── resultado.py        # JSON de resultados
│       ├── tabelas.py          # tabelas e apêndices
│       ├── textos.py           # textos da rodada
│       ├── figuras.py          # figuras G1–G9
│       ├── planilhas.py        # exportação XLSX
│       └── relatorios.py       # relatórios Markdown
├── tests/                    # testes automatizados
├── resultados/
│   ├── relatorio_vendas.md
│   ├── graficos/             # 10 figuras executivas
│   │   └── analise_vendas/   # 6 figuras descritivas
│   ├── graficos_decisao/     # 9 figuras de decisão
│   ├── analise_atributos/    # 10 cruzamentos e heatmaps
│   └── framework/
│       ├── resultado_framework.json
│       ├── tabelas_payload.json
│       ├── numeros_da_rodada.md
│       ├── legendas_figuras.md
│       ├── figuras/          # G1–G9 em PNG e PDF
│       └── *.xlsx            # 3 planilhas rastreáveis
└── docs/                     # relatórios e apoio metodológico (índice em docs/README.md)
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
pip install -e .
```

A instalação traz as versões fixadas (as mesmas de `requirements.txt`) e o comando `lentes`, equivalente a `python -m lentes`.

```bash
lentes -h             # ou: python -m lentes -h (lista os comandos)
lentes tudo           # executa todos, na ordem da tabela
```

| Comando | O que faz |
|---|---|
| `descritiva` | Resumo descritivo, relatório e gráficos |
| `avancada` | Relatório executivo, sazonalidade e BCG |
| `atributos` | Cruzamentos de atributos e curva ABC |
| `regras` | Regras de associação (Apriori) |
| `graficos` | Gráficos executivos |
| `painel` | Painel de decisão por família |
| `resumo` | Inspeção da base tabular |
| `framework` | AHP + DEMATEL + WSM: recalcula S0 e S1–S8, tabelas e figuras |
| `planilhas` | Três planilhas XLSX (executar após `framework`) |
| `relatorios` | Dois relatórios Markdown em `docs/` (executar após `framework`) |

| Variável de ambiente | Efeito | Padrão |
|---|---|---|
| `DADOS_VENDAS` | Base de vendas alternativa (JSON) | `data/dados_vendas.json` |
| `LENTES_SAIDA` | Pasta que recebe `resultados/` e `docs/` | raiz do repositório |

```bash
DADOS_VENDAS=/caminho/para/outra_base.json LENTES_SAIDA=/tmp/saida lentes descritiva
```

Os julgamentos AHP, as notas do painel e a coorte de 83 famílias estão em `data/entradas/`.

### Testes

```bash
python -m unittest discover -s tests
```

---

## 7. Resultados principais

Os totais do portfólio estão na [seção 2](#2-proveniência-dos-dados).

### 7.1 Curva ABC

| Classe | Famílias | Faturamento | Participação |
|---|---:|---:|---:|
| A | 83 | R$ 215.929,23 | 79,95% |
| B | 60 | R$ 40.616,37 | 15,04% |
| C | 50 | R$ 13.542,72 | 5,01% |

### 7.2 Pesos AHP do cenário S0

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

### 7.3 Ranking e sensibilidade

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
| Como citar na dissertação | "Preço unitário médio de venda por registro, conforme fornecido/consolidado a partir dos relatórios da empresa." |
| Dá para separar preço de lista, desconto e preço efetivo? | **Não.** A base não registra descontos, promoções, condições comerciais nem vigência de tabela. |

### Outras limitações

- **Pendente de confirmação com a empresa:** as colunas `Tipo`, `Indice` e `Material` não concordam com os nomes das famílias além do esperado por acaso. Isso afeta as regras de associação, as redes DEMATEL e o ranking ([detalhes](docs/LIMITACOES_DADOS_E_PRECO.md#divergência-entre-atributos-e-nome-da-família)).

- A base não contém identificador de pedido; as regras de associação medem coocorrência de atributos no registro, não compras agrupadas.
- A matriz DEMATEL positiva é simétrica e não distingue a direção antecedente → consequente na entrada.
- Julgamentos AHP vieram de um único respondente; os pesos descrevem suas escolhas e não são universais.
- O ranking é uma prioridade relativa condicionada aos dados e aos julgamentos; não é previsão de vendas nem substitui a avaliação gerencial.

---

## 9. Documentação complementar

O índice completo está em [`docs/README.md`](docs/README.md). Pontos de entrada: o [relatório técnico](docs/RELATORIO_TECNICO_AHP_DEMATEL_WSM.md), o [guia não técnico](docs/GUIA_NAO_TECNICO_DO_PROCESSO.md) e as [limitações dos dados e do preço](docs/LIMITACOES_DADOS_E_PRECO.md). O histórico de mudanças está em [`CHANGELOG.md`](CHANGELOG.md).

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
