# Guia do processo para leitura não técnica

**Rodada:** S0, recalculada conforme o briefing final  
**Base:** 200 registros, de 2025-07-08 a 2026-07-08  
**Coorte do ranking:** 83 famílias da Classe A qualificadas

## Para que serve

O estudo organiza informações de vendas e julgamentos numéricos do respondente em uma priorização de famílias de lentes. O ranking combina nove critérios e mostra como a posição muda quando as decisões metodológicas são alteradas.

## Quais dados entram

- Os 200 registros da base dão origem às regras de associação e aos agregados do portfólio.
- O portfólio completo contém 193 famílias distintas. A curva ABC e a caracterização geral usam esse universo, conforme o briefing.
- O DEMATEL e o WSM classificam as mesmas 83 famílias da Classe A qualificadas, registradas em `data/entradas/familias_qualificadas.json`.
- A base não contém identificador de pedido. Portanto, não permite contar pedidos nem distinguir pedidos com vários produtos. As regras representam coocorrência de atributos em um registro, não compras agrupadas por pedido.

## Como o ranking é calculado

### AHP: importância dos critérios

O respondente comparou os critérios em três rodadas no bloco de valor. A terceira rodada foi usada no ranking; as duas anteriores estão preservadas no apêndice E. Os pesos globais calculados são:

| Critério | Peso global | Sentido |
|---|---:|---|
| Interdependências positivas | 31,94% | benefício |
| Margem bruta | 28,38% | benefício |
| Disponibilidade de recursos produtivos | 18,53% | benefício |
| Faturamento no período | 7,32% | benefício |
| Grau de personalização do produto | 5,10% | benefício |
| Interdependências negativas | 3,55% | custo |
| Volume vendido | 3,14% | benefício |
| Dependência de fornecedor | 1,02% | custo |
| Exigência técnica da surfaçagem | 1,02% | benefício |

| Matriz | CR |
|---|---:|
| Dimensões | 0,0978 |
| Valor (3ª rodada) | 0,0559 |
| Aderência estratégica | 0,0000 |
| Resiliência | 0,0000 |

Disponibilidade tem nota constante 9 e peso global de 18,53%. Ela contribui igualmente para todas as famílias e não altera suas posições. O critério permanece no modelo; S7 registra a comparação sem ele.

### DEMATEL positivo: associações

O Apriori usa suporte mínimo de 5% e confiança mínima de 30%. Foram encontradas 21 regras. O lift recebe níveis de 0 a 4 com os cortes fixos:

| Nível | Faixa |
|---:|---|
| 0 | lift < 1,00 |
| 1 | 1,00 ≤ lift < 1,20 |
| 2 | 1,20 ≤ lift < 1,50 |
| 3 | 1,50 ≤ lift < 2,00 |
| 4 | lift ≥ 2,00 |

O cenário S2 substitui os cortes fixos pelos quartis observados (1,1646, 1,2605 e 1,4170). A matriz positiva é simétrica, uma limitação porque as regras podem ter direção.

### DEMATEL negativo: canibalização

No cenário principal, a canibalização é a semelhança Jaccard multiplicada pela diferença relativa de preço: `|preço_i - preço_j| / max(preço_i, preço_j)`. Os valores são discretizados pelos quartis 0,25, 0,50 e 0,75. A rede negativa é tratada como custo antes da soma ponderada. S0 não usa ponderação por volume.

### WSM: nota final

O WSM soma, para cada família, o peso global multiplicado pela nota de cada critério. Os critérios de custo são invertidos antes da soma. A exigência técnica é benefício em S0; S8 testa o sentido como custo.

## Resultado principal

| Posição WSM | Família | Nota F | Posição ABC |
|---:|---|---:|---:|
| 1 | MF PRECISION DIGITAL 1.67 ULTRAVEX CZ (PERTO) | 7,825 | 8 |
| 2 | LT PRECISION 1.59 Trivex MA (PERTO) | 7,767 | 1 |
| 3 | MF PRECISION EASY 1.67 CR-39 (LONGE) | 7,654 | 16 |
| 4 | MF PRECISION DIGITAL 1.50 POLI (INT) | 7,271 | 12 |
| 5 | BVS PRECISION DIG 1.50 Trivex MA (INT) | 6,574 | 2 |
| 6 | MF PRECISION DUO HD 1.60 ULTRAVEX ROXO (LONGE) | 6,526 | 66 |
| 7 | MF PRECISION PLUS 1.59 High-Index (LONGE) | 6,426 | 30 |
| 8 | BVS PRECISION EASY 1.74 POLI MA (PERTO) | 6,401 | 72 |
| 9 | LT PRECISION BLUE 1.56 Trivex VERDE (INT) | 6,337 | 18 |
| 10 | BVS PRECISION EASY 1.59 CR-39 (INT) | 6,335 | 24 |

Na comparação das 83 famílias, o Spearman WSM × ABC é 0,0931. Há 3 famílias em comum no top 10 e 9 no top 20; 39 subiram, 44 desceram e 0 mantiveram a posição.

## Sensibilidade

Cada cenário é comparado a S0. As sobreposições do top 10 e top 20 são percentuais.

| Cenário | Alteração | Spearman | Sobreposição top 10 (%) | Sobreposição top 20 (%) |
|---|---|---:|---:|---:|
| S1 | Pesos ±20% (18 rodadas) | 0,9940 a 1,0000 | 90 a 100 | 90 a 100 |
| S2 | Cortes do lift por quartis | 0,9643 | 90 | 95 |
| S3 | Cortes da matriz negativa (0,20; 0,40; 0,60) | 0,9996 | 100 | 100 |
| S4 | Canibalização por proximidade de preço | 0,9922 | 100 | 95 |
| S5 | S4 com ponderação por volume | 0,9926 | 100 | 95 |
| S6 | Ordem alternativa no bloco de valor | 0,8695 | 70 | 70 |
| S7 | Sem disponibilidade; renormalização dos pesos restantes | 1,0000 | 100 | 100 |
| S8 | Exigência técnica como custo | 0,9992 | 100 | 100 |

S1 resume o mínimo e o máximo das 18 perturbações. S6 é a maior mudança: Spearman 0,8695, abaixo da referência de 0,90, com 70% de sobreposição no top 10 e 70% no top 20. S0 contra a configuração anterior, reproduzida como S5, tem Spearman 0,9926, acima do limite de 0,95 definido no briefing.

## Limitações para a interpretação

- O ranking é uma prioridade relativa condicionada aos dados e julgamentos usados; não representa previsão de venda ou lucro.
- Sem identificador de pedido, não se inferem compras casadas nem pedidos com múltiplos itens.
- A matriz positiva simétrica não separa influência exercida e recebida na entrada; R e C são calculados no DEMATEL e definidos corretamente nos relatórios.
- A base aponta 32 famílias da Classe A com margem acumulada negativa. Os registros não permitem decidir se custos maiores que preços refletem condições válidas ou erro de lançamento.
- A base é um recorte: cerca de 342 registros não entraram na análise e a lista dos excluídos não foi preservada; a cobertura mensal é irregular e julho de 2026 é parcial.
- O preço unitário registrado é um preço médio por linha, não um preço de tabela nem o preço de uma transação individual.

## Arquivos de apoio

Os gráficos G1–G9 e as tabelas T1–T10 acompanham este repositório em `resultados/framework/`. O arquivo `docs/RESPOSTAS_BRIEFING.md` registra as respostas às perguntas metodológicas, incluindo a conferência de margem e o inventário dos gráficos. A caracterização dos registros excluídos, da cobertura mensal e da natureza do preço está em `docs/LIMITACOES_DADOS_E_PRECO.md`.
