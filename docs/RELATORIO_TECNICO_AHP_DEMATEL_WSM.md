# Relatório técnico: AHP, DEMATEL e WSM

**Versão:** rodada final S0  
**Base:** `dados_vendas.json`  
**Registros:** 200  
**Unidade de análise do ranking:** 83 famílias da Classe A qualificadas
**Ambiente:** Python 3.14.6, NumPy 2.5.4, pandas 3.1.0, Matplotlib 3.11.2

## 1. Escopo e proveniência

A execução usa a base de vendas fornecida pela empresa, com 200 registros (2025-07-08 a 2026-07-08) e 193 famílias distintas. A caracterização geral ABC e a adaptação da matriz BCG usam o universo completo. O DEMATEL e o WSM usam somente as 83 famílias da Classe A qualificadas, registradas em `data/entradas/familias_qualificadas.json`.

- SHA-256 da base: `9851abec0506e870082a5479a6bdef7463360909b1c18e4738c0caed94108c0b`.
- Regra Apriori: suporte mínimo 5%; confiança mínima 30%; 21 regras nos 200 registros.
- O campo de pedido não existe. As regras medem coocorrência de atributos dentro dos registros, não pedidos com mais de um produto.
- `Preco_Unitario` é o preço unitário médio de venda apurado por linha, não um preço de tabela nem o preço de uma transação individual. A cobertura mensal é irregular e o recorte excluiu registros sem classificação e campos inconsistentes; detalhes em `docs/LIMITACOES_DADOS_E_PRECO.md`.

## 2. AHP

As matrizes foram montadas a partir dos julgamentos numéricos do respondente, com média geométrica e cálculo do autovetor principal. As três rodadas de maximização de valor estão na planilha: CR recalculados 0,2541, 0,1009 (o arquivo de entradas registra 0,1010 como valor informado) e 0,0559; somente a terceira compõe S0.

| Matriz | CR recalculado |
|---|---:|
| Dimensões | 0,0978 |
| Valor (3ª rodada) | 0,0559 |
| Aderência estratégica | 0,0000 |
| Resiliência | 0,0000 |

| Critério | Peso global (%) | Sentido em S0 |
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

O bloco 2×2 de aderência tem CR zero por construção; isso não é descrito como consistência perfeita do respondente. A disponibilidade permanece com nota 9 em todos os quatro tipos, peso de 18,53%, e contribuição constante para as 83 famílias.

## 3. DEMATEL positivo

As regras Apriori são obtidas dos 200 registros. Para cada par de famílias da coorte, aplicam-se as regras cujos antecedentes e consequentes ligam atributos distintos. O nível de lift é ponderado pela confiança. S0 usa os intervalos fixos:

| 0 | lift < 1,00 |
| 1 | 1,00 ≤ lift < 1,20 |
| 2 | 1,20 ≤ lift < 1,50 |
| 3 | 1,50 ≤ lift < 2,00 |
| 4 | lift ≥ 2,00 |

A matriz de entrada positiva é mantida simétrica. O cálculo não separa na matriz a direção entre antecedente e consequente; essa simetria é uma limitação metodológica declarada. A cobertura da rede positiva entre os pares das 83 famílias é 35,38%.

S2 usa limites observados por quartis: Q1 = 1,1646, Q2 = 1,2605 e Q3 = 1,4170.

## 4. DEMATEL negativo

Para cada par `i,j`:

`dpreco(i,j) = |preco_i - preco_j| / max(preco_i, preco_j)`  
`canib(i,j) = Jaccard(i,j) × dpreco(i,j)`

S0 discretiza os valores positivos por quartis 0,25, 0,50 e 0,75. Não aplica ponderação por volume e mantém o critério como custo, invertendo a nota antes da soma WSM. S4 testa proximidade de preço sem ponderação por volume; S5 adiciona essa ponderação, reproduzindo a configuração anterior.

A cobertura negativa é 66,59% dos pares avaliados nas 83 famílias.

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

S0 processa 200 registros, encontra 21 regras e classifica 83 famílias na unidade de análise. Cobertura positiva: 35,38%; cobertura negativa: 66,59%; famílias desconectadas nas duas redes: 0; grupos com vetor de atributos idêntico: 7.

Contra ABC, Spearman = 0,0931, top 10 em comum = 3, top 20 em comum = 9; subiram 39, desceram 44, mesma posição 0.

## 7. Sensibilidade S1–S8

| Cenário | Alteração | Spearman vs. S0 | Top 10 (%) | Top 20 (%) | Entram no top 10 | Saem do top 10 |
|---|---|---:|---:|---:|---|---|
| S1 | ±20% em cada um dos nove pesos (18 rodadas) | 0,9940 a 1,0000 | 90 a 100 | 90 a 100 | BVS PRECISION HD 1.74 Trivex VERDE (INT), MF PRECISION HD 1.67 Trivex ROXO (INT) | BVS PRECISION EASY 1.74 POLI MA (PERTO), LT PRECISION BLUE 1.56 Trivex VERDE (INT) |
| S2 | Cortes do lift por quartis | 0,9643 | 90 | 95 | BVS PRECISION EASY 1.59 Trivex VERDE (LONGE) | BVS PRECISION EASY 1.59 CR-39 (INT) |
| S3 | Cortes da matriz negativa (0,20; 0,40; 0,60) | 0,9996 | 100 | 100 | Nenhuma | Nenhuma |
| S4 | Canibalização por proximidade de preço | 0,9922 | 100 | 95 | Nenhuma | Nenhuma |
| S5 | S4 com ponderação por volume | 0,9926 | 100 | 95 | Nenhuma | Nenhuma |
| S6 | Ordem alternativa no bloco de valor | 0,8695 | 70 | 70 | MF PRECISION DIGITAL 1.67 POLI VERDE (LONGE), LT PRECISION 1.74 Trivex ROXO (PERTO), BF ULTEX 1.60 CR-39 CZ (INT) | MF PRECISION PLUS 1.59 High-Index (LONGE), BVS PRECISION EASY 1.74 POLI MA (PERTO), LT PRECISION BLUE 1.56 Trivex VERDE (INT) |
| S7 | Sem disponibilidade; renormalização dos pesos restantes | 1,0000 | 100 | 100 | Nenhuma | Nenhuma |
| S8 | Exigência técnica como custo | 0,9992 | 100 | 100 | Nenhuma | Nenhuma |

S1 resume a faixa das 18 rodadas; as listas de entrada e saída são a união das famílias que apareceram em qualquer uma delas. S6 apresenta Spearman 0,8695, abaixo da linha de referência 0,90. S0 comparado a S5 tem Spearman 0,9926, acima do corte de 0,95 estabelecido para a diferença frente à configuração de 07/10.

## 8. Outras verificações

- ABC: Classe A = 83 famílias e 79,95% do faturamento; Classe B = 60; Classe C = 50.
- BCG adaptada: 193 famílias, cortes pelas medianas de 3 unidades e margem bruta de 10,88%.
- Margens negativas: 32 famílias da Classe A; em 32 dos 33 registros associados, o custo unitário supera o preço. A base não contém auditoria que permita distinguir erro de registro de condição comercial válida.
- G1–G9 são a referência gráfica desta rodada.

## 9. Reprodutibilidade

Na raiz do repositório, com Python 3.12 ou superior:

```bash
pip install -e .
python -m lentes framework
python -m lentes planilhas
python -m lentes relatorios
```

A base consolidada em `data/dados_vendas.json` provém dos CSVs e dos dados fornecidos pela empresa. O pipeline usa os 200 registros para as regras e a caracterização do portfólio, e as 83 famílias qualificadas para as redes e o ranking. As planilhas exportadas contêm valores estáticos, sem fórmulas.

O ranking é condicionado à base observada, às matrizes AHP e às decisões metodológicas. Não constitui previsão de venda nem substitui a avaliação gerencial.
