# Respostas às perguntas da seção 7

## 1. Identificador de pedido
A base não contém identificador de pedido. Os 200 registros contêm os campos: Familia, Tipo, Indice, Material, Revestimento, Quantidade, Preco_Unitario, Custo_Unitario, Valor_Total, Margem, Margem_Pct, Data_Venda. Sem identificador de pedido, não é possível contar pedidos nem saber quantos continham mais de um produto. Para esta análise, cada linha é tratada como um registro de produto; a associação positiva representa coocorrência de atributos nessa linha. Na dissertação, descreva-a como coocorrência de atributos no registro; a base não identifica compras agrupadas por pedido.

## 2. Faixas fixas de lift (níveis 0 a 4)
| Nível | Faixa de lift |
|---:|---|
| 0 | abaixo de 1,00 |
| 1 | 1,00 até menos de 1,20 |
| 2 | 1,20 até menos de 1,50 |
| 3 | 1,50 até menos de 2,00 |
| 4 | a partir de 2,00 |

Para S2, os limites observados são Q1 = 1,1646, Q2 = 1,2605 e Q3 = 1,4170; o nível 0 permanece abaixo de 1,00. S2 contra S0: Spearman 0,9643, sobreposição top 10 90% e top 20 95%.

## 3. Cortes da curva ABC
Classe A: até 80% acumulado, 83 famílias e 79,95% do faturamento. Classe B: acima de 80% até 95%, 60 famílias e 15,04%. Classe C: acima de 95%, 50 famílias e 5,01%.

## 4. Cortes da adaptação da matriz BCG
G3 usa as 193 famílias. Os cortes são as medianas: volume = 3 unidades e margem bruta agregada = 10,88%. Alto é igual ou acima da mediana. A margem por família é margem bruta dividida pelo faturamento da família.

## 5. Versões de software usadas nesta rodada
- Python 3.14.6
- NumPy 2.5.4
- pandas 3.1.0
- Matplotlib 3.11.2

## 6. Os quatro gráficos mencionados no item 3.4.5
- Painel executivo: existe no repositório em `resultados/graficos/01_dashboard_executivo.png`.
- Adaptação da matriz BCG: existe no repositório em `resultados/graficos/06_matriz_bcg.png`.
- Painel semáforo de decisão: existe no repositório em `resultados/graficos_decisao/01_semaforo_decisao.png`.
- Ranking de margens: existe no repositório em `resultados/graficos/03_top_familias_margem.png`.

G3 e G6 são os gráficos correspondentes à adaptação estratégica e à contribuição do ranking WSM; G1–G9 são a referência do capítulo 4.

## 7. Margens negativas na Classe A
32 famílias da Classe A têm margem acumulada negativa: LT PRECISION BLUE 1.50 CR-39 CZ (INT) (-20,34%; R$ -1.221,40); BVS PRECISION HD 1.60 Trivex ROXO (INT) (-15,05%; R$ -1.136,85); LT PRECISION 1.74 Trivex ROXO (PERTO) (-11,41%; R$ -859,60); BF ULTEX 1.60 CR-39 CZ (INT) (-11,16%; R$ -849,42); LT PRECISION BLUE 1.56 High-Index VERDE (LONGE) (-27,47%; R$ -753,48); MF PRECISION DIGITAL 1.50 High-Index (PERTO) (-11,80%; R$ -471,66); BF ULTEX 1.60 CR-39 ROXO (LONGE) (-14,66%; R$ -448,44); BF ULTEX 1.60 High-Index MA (PERTO) (-14,86%; R$ -441,24); MF PRECISION HD 1.50 High-Index ROXO (INT) (-27,24%; R$ -440,70); MF PRECISION DUO HD 1.74 ULTRAVEX CZ (PERTO) (-24,05%; R$ -385,85); MF PRECISION PLUS 1.59 CR-39 MA (INT) (-14,58%; R$ -381,85); MF PRECISION DUO EASY 1.67 ULTRAVEX (LONGE) (-25,22%; R$ -358,80); MF PRECISION HD 1.60 ULTRAVEX CZ (PERTO) (-28,27%; R$ -341,50); BVS PRECISION DIG 1.67 High-Index MA (LONGE) (-14,72%; R$ -293,28); BVS PRECISION HD 1.67 POLI VERDE (LONGE) (-11,02%; R$ -273,57); MF PRECISION DUO EASY 1.60 Trivex CZ (INT) (-23,40%; R$ -248,16); BVS PRECISION HD 1.50 ULTRAVEX (PERTO) (-17,19%; R$ -170,44); MF PRECISION DUO MAX 1.74 High-Index ROXO (PERTO) (-7,49%; R$ -160,85); BF ULTEX 1.50 High-Index MA (PERTO) (-5,19%; R$ -143,01); MF PRECISION DUO EASY 1.67 ULTRAVEX (PERTO) (-6,61%; R$ -110,46); BVS PRECISION EASY 1.50 POLI MA (LONGE) (-4,10%; R$ -85,44); BVS PRECISION EASY 1.74 Trivex CZ (PERTO) (-3,10%; R$ -83,44); MF PRECISION DUO EASY 1.74 CR-39 (INT) (-5,65%; R$ -81,56); LT PRECISION 1.56 POLI ROXO (PERTO) (-5,64%; R$ -80,64); LT PRECISION BLUE 1.50 ULTRAVEX ROXO (INT) (-8,00%; R$ -76,26); MF PRECISION DUO EASY 1.60 High-Index CZ (PERTO) (-1,18%; R$ -70,08); BVS PRECISION DIG 1.56 POLI ROXO (INT) (-2,23%; R$ -62,79); BF ULTEX 1.60 High-Index (PERTO) (-4,85%; R$ -46,27); BVS PRECISION HD 1.74 Trivex VERDE (INT) (-1,71%; R$ -43,04); LT PRECISION BLUE 1.60 Trivex (INT) (-3,46%; R$ -38,80); LT PRECISION 1.74 Trivex VERDE (INT) (-1,34%; R$ -31,95); MF PRECISION HD 1.50 CR-39 (INT) (-1,35%; R$ -17,68).

Em 32 dos 33 registros associados a essas famílias, o custo unitário supera o preço; isso ocorre em 32 das 32 famílias negativas. No total da base, são 77 registros com custo maior que preço. A identidade registrada é Margem = (Preço unitário − Custo unitário) × Quantidade e confere em todos os registros. A base não registra auditoria/ajuste para distinguir uma margem negativa válida de erro de lançamento; os dados mostram custos acima do preço nas famílias negativas, mas não confirmam se os lançamentos são válidos ou erros.

## Conferência dos valores de margem citados no texto
Progressiva com ULTRAVEX e revestimento AR: 41,4% (n = 3); confere com 41,4%. Progressiva com Trivex, agregada sobre os revestimentos: -5,3% (n = 10); confere com −5,3%. T4 separa os revestimentos, então seus valores de combinação tripla podem diferir.
