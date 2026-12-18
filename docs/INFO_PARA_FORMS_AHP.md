# Informações para o formulário AHP — pesos dos critérios

**Data de apuração:** 22/09/2026
**Arquivos complementares:**
- `data/classe_a_familias.csv` — 83 famílias Classe A agregadas
- `data/classe_a_registros.csv` — 88 registros detalhados que compõem a Classe A

---

## 1. Lista completa de valores distintos dos atributos categóricos (200 registros)

Contagem = número de **registros** (linhas) em que o valor ocorre. Todas as colunas somam 200.

### 1.1 Tipo de lente (4 distintos)

| Tipo | Nº de registros |
|---|---|
| BIFOCAL | 52 |
| OCUPACIONAL | 53 |
| MONOFOCAL | 46 |
| PROGRESSIVA | 49 |

### 1.2 Material (5 distintos)

| Material | Nº de registros |
|---|---|
| ULTRAVEX | 56 |
| High-Index | 43 |
| Trivex | 41 |
| POLI | 37 |
| CR-39 | 23 |

### 1.3 Revestimento (5 distintos)

| Revestimento | Nº de registros |
|---|---|
| AR | 46 |
| Blue Care | 46 |
| PhotoMax | 41 |
| Fotossensivel | 38 |
| Incolor | 29 |

### 1.4 Índice de refração (6 distintos)

| Índice | Nº de registros |
|---|---|
| 1.50 | 34 |
| 1.56 | 38 |
| 1.59 | 42 |
| 1.60 | 25 |
| 1.67 | 34 |
| 1.74 | 27 |

**Base total:** 200 registros, 193 famílias distintas, faturamento total R$ 270.088,32.

---

## 2. Lista dos 83 produtos da Classe A (Curva ABC / Pareto)

**Metodologia:** Pareto por `Valor_Total` agrupado por `Familia`, ordenado decrescente.
As top 83 famílias acumulam ~79,9% do faturamento. O 84º item já ultrapassa 80%.

- Total de famílias distintas na base: 193
- Famílias Classe A: 83
- Registros que compõem a Classe A: **88** (4 famílias têm mais de um registro — ver observação abaixo)
- Corte: `BF ULTEX 1.56 High-Index MA (PERTO)` — R$ 906,44 (acumulado 79,9%)

### 2.1 Tabela agregada por família (83 linhas)

Colunas `Tipos / Índices / Materiais / Revestimentos` trazem o(s) valor(es) da(s) coluna(s) original(is).
Quando há `|` (ex.: `BIFOCAL|MONOFOCAL`), a família tem mais de um registro com atributos diferentes
— o detalhe linha a linha está no arquivo `data/classe_a_registros.csv`.

| # | Família | Tipos | Índices | Materiais | Revestimentos | Qtd_Total | Valor_Total (R$) | Margem_Total (R$) |
|---|---|---|---|---|---|---|---|---|
| 1 | LT PRECISION 1.59 Trivex MA (PERTO) | BIFOCAL\|MONOFOCAL | 1.50\|1.67 | High-Index\|ULTRAVEX | AR\|Blue Care | 27 | 10033.53 | 3243.76 |
| 2 | BVS PRECISION DIG 1.50 Trivex MA (INT) | BIFOCAL | 1.59 | Trivex | Blue Care | 36 | 7697.16 | 2027.16 |
| 3 | BF ULTEX 1.60 CR-39 CZ (INT) | PROGRESSIVA | 1.56 | High-Index | Incolor | 18 | 7614.18 | -849.42 |
| 4 | BVS PRECISION HD 1.60 Trivex ROXO (INT) | PROGRESSIVA | 1.50 | High-Index | Fotossensivel | 13 | 7552.22 | -1136.85 |
| 5 | LT PRECISION 1.74 Trivex ROXO (PERTO) | BIFOCAL | 1.50 | High-Index | Fotossensivel | 20 | 7533.80 | -859.60 |
| 6 | LT PRECISION BLUE 1.50 CR-39 CZ (INT) | PROGRESSIVA | 1.67 | POLI | Blue Care | 10 | 6004.20 | -1221.40 |
| 7 | MF PRECISION DUO EASY 1.60 High-Index CZ (PERTO) | PROGRESSIVA | 1.60 | High-Index | Blue Care | 8 | 5921.76 | -70.08 |
| 8 | MF PRECISION DIGITAL 1.67 ULTRAVEX CZ (PERTO) | PROGRESSIVA | 1.67 | ULTRAVEX | AR | 11 | 5745.96 | 2861.65 |
| 9 | MF PRECISION DUO HD 1.59 Trivex (PERTO) | PROGRESSIVA | 1.60 | ULTRAVEX | Blue Care | 11 | 5191.56 | 1823.03 |
| 10 | LT PRECISION 1.60 ULTRAVEX (INT) | PROGRESSIVA | 1.59 | ULTRAVEX | Incolor | 12 | 5137.68 | 453.72 |
| 11 | MF PRECISION DIGITAL 1.67 POLI VERDE (LONGE) | BIFOCAL | 1.59 | High-Index | PhotoMax | 13 | 5095.22 | 213.07 |
| 12 | MF PRECISION DIGITAL 1.50 POLI (INT) | PROGRESSIVA | 1.74 | ULTRAVEX | AR | 10 | 4752.90 | 1793.00 |
| 13 | BF ULTEX 1.50 ULTRAVEX VERDE (INT) | BIFOCAL\|OCUPACIONAL | 1.50\|1.59 | ULTRAVEX | Blue Care\|Fotossensivel | 13 | 4228.04 | 1664.84 |
| 14 | MF PRECISION DUO MAX 1.74 POLI (PERTO) | PROGRESSIVA | 1.56 | ULTRAVEX | PhotoMax | 8 | 4071.44 | 1544.48 |
| 15 | MF PRECISION DIGITAL 1.50 High-Index (PERTO) | PROGRESSIVA | 1.56 | High-Index | Blue Care | 6 | 3996.00 | -471.66 |
| 16 | MF PRECISION EASY 1.67 CR-39 (LONGE) | BIFOCAL | 1.60 | ULTRAVEX | AR | 11 | 3931.84 | 1913.45 |
| 17 | MF PRECISION HD 1.67 Trivex ROXO (INT) | PROGRESSIVA | 1.59 | POLI | Incolor | 9 | 3911.31 | 1666.35 |
| 18 | LT PRECISION BLUE 1.56 Trivex VERDE (INT) | BIFOCAL | 1.56 | ULTRAVEX | PhotoMax | 10 | 3696.90 | 1008.40 |
| 19 | MF PRECISION DUO EASY 1.60 POLI (PERTO) | PROGRESSIVA | 1.56 | High-Index | Fotossensivel | 4 | 3201.92 | 779.56 |
| 20 | BF ULTEX 1.60 CR-39 ROXO (LONGE) | BIFOCAL | 1.56 | Trivex | Fotossensivel | 12 | 3059.76 | -448.44 |
| 21 | BF ULTEX 1.60 High-Index MA (PERTO) | PROGRESSIVA | 1.50 | POLI | AR | 6 | 2969.46 | -441.24 |
| 22 | BVS PRECISION EASY 1.59 CR-39 MA (PERTO) | BIFOCAL | 1.60 | ULTRAVEX | PhotoMax | 7 | 2925.09 | 926.59 |
| 23 | MF PRECISION DUO HD 1.74 ULTRAVEX VERDE (LONGE) | PROGRESSIVA | 1.59 | POLI | PhotoMax | 5 | 2874.45 | 312.75 |
| 24 | BVS PRECISION EASY 1.59 CR-39 (INT) | BIFOCAL | 1.60 | CR-39 | Fotossensivel | 12 | 2834.76 | 661.08 |
| 25 | BVS PRECISION DIG 1.56 POLI ROXO (INT) | MONOFOCAL | 1.74 | POLI | Fotossensivel | 13 | 2811.64 | -62.79 |
| 26 | BF ULTEX 1.50 High-Index MA (PERTO) | OCUPACIONAL | 1.67 | High-Index | Blue Care | 9 | 2756.34 | -143.01 |
| 27 | LT PRECISION BLUE 1.56 High-Index VERDE (LONGE) | PROGRESSIVA | 1.50 | Trivex | AR | 7 | 2742.81 | -753.48 |
| 28 | BVS PRECISION EASY 1.74 Trivex CZ (PERTO) | MONOFOCAL\|PROGRESSIVA | 1.67 | High-Index\|Trivex | Blue Care\|Incolor | 8 | 2695.76 | -83.44 |
| 29 | MF PRECISION PLUS 1.59 CR-39 MA (INT) | PROGRESSIVA | 1.59 | High-Index | Incolor | 5 | 2619.40 | -381.85 |
| 30 | MF PRECISION PLUS 1.59 High-Index (LONGE) | OCUPACIONAL | 1.59 | High-Index | PhotoMax | 8 | 2594.96 | 1105.84 |
| 31 | BF ULTEX 1.74 ULTRAVEX ROXO (PERTO) | OCUPACIONAL | 1.74 | Trivex | PhotoMax | 13 | 2529.54 | 257.92 |
| 32 | BVS PRECISION HD 1.74 Trivex VERDE (INT) | PROGRESSIVA | 1.74 | POLI | Blue Care | 4 | 2521.92 | -43.04 |
| 33 | BVS PRECISION HD 1.67 POLI VERDE (LONGE) | MONOFOCAL | 1.60 | ULTRAVEX | Fotossensivel | 11 | 2482.81 | -273.57 |
| 34 | MF PRECISION DUO MAX 1.74 POLI (INT) | BIFOCAL | 1.50 | High-Index | Fotossensivel | 5 | 2462.70 | 1157.85 |
| 35 | BVS PRECISION EASY 1.50 Trivex (PERTO) | PROGRESSIVA | 1.59 | High-Index | AR | 4 | 2400.08 | 619.96 |
| 36 | LT PRECISION 1.74 Trivex VERDE (INT) | OCUPACIONAL | 1.56 | High-Index | Blue Care | 9 | 2375.64 | -31.95 |
| 37 | BVS PRECISION EASY 1.74 POLI (LONGE) | PROGRESSIVA | 1.59 | High-Index | Incolor | 5 | 2340.80 | 591.20 |
| 38 | MF PRECISION DUO MAX 1.74 High-Index ROXO (PERTO) | PROGRESSIVA | 1.56 | CR-39 | Blue Care | 5 | 2148.30 | -160.85 |
| 39 | MF PRECISION DUO MAX 1.74 CR-39 (PERTO) | OCUPACIONAL | 1.74 | Trivex | PhotoMax | 11 | 2109.14 | 154.99 |
| 40 | BVS PRECISION EASY 1.50 POLI MA (LONGE) | BIFOCAL | 1.56 | POLI | PhotoMax | 6 | 2084.34 | -85.44 |
| 41 | BVS PRECISION DIG 1.67 High-Index MA (LONGE) | BIFOCAL | 1.60 | POLI | Blue Care | 6 | 1992.00 | -293.28 |
| 42 | MF PRECISION DUO EASY 1.60 CR-39 ROXO (INT) | BIFOCAL | 1.74 | POLI | PhotoMax | 5 | 1970.50 | 886.60 |
| 43 | MF PRECISION DUO HD 1.50 ULTRAVEX VERDE (LONGE) | MONOFOCAL | 1.56 | High-Index | PhotoMax | 7 | 1962.87 | 669.06 |
| 44 | BVS PRECISION DIG 1.50 ULTRAVEX (PERTO) | PROGRESSIVA | 1.59 | CR-39 | Blue Care | 4 | 1764.00 | 382.88 |
| 45 | MF PRECISION DUO EASY 1.67 ULTRAVEX (PERTO) | OCUPACIONAL | 1.56 | High-Index | Blue Care | 7 | 1672.23 | -110.46 |
| 46 | MF PRECISION HD 1.50 High-Index ROXO (INT) | PROGRESSIVA | 1.50 | High-Index | AR | 3 | 1617.90 | -440.70 |
| 47 | MF PRECISION DUO HD 1.74 ULTRAVEX CZ (PERTO) | PROGRESSIVA | 1.67 | POLI | Incolor | 5 | 1604.55 | -385.85 |
| 48 | MF PRECISION PLUS 1.56 High-Index ROXO (LONGE) | OCUPACIONAL | 1.67 | ULTRAVEX | Blue Care | 6 | 1569.36 | 686.22 |
| 49 | BVS PRECISION HD 1.67 High-Index CZ (PERTO) | PROGRESSIVA | 1.67 | POLI | Fotossensivel | 3 | 1551.72 | 699.06 |
| 50 | BF ULTEX 1.50 Trivex CZ (PERTO) | BIFOCAL | 1.50 | POLI | Fotossensivel | 4 | 1483.16 | 17.48 |
| 51 | MF PRECISION DUO EASY 1.74 CR-39 (INT) | BIFOCAL | 1.56 | High-Index | Fotossensivel | 4 | 1444.36 | -81.56 |
| 52 | MF PRECISION DUO EASY 1.56 CR-39 (INT) | PROGRESSIVA | 1.67 | High-Index | PhotoMax | 2 | 1434.60 | 289.16 |
| 53 | LT PRECISION 1.56 POLI ROXO (PERTO) | OCUPACIONAL | 1.50 | POLI | AR | 8 | 1428.88 | -80.64 |
| 54 | MF PRECISION DUO EASY 1.67 ULTRAVEX (LONGE) | PROGRESSIVA | 1.50 | Trivex | PhotoMax | 3 | 1422.51 | -358.80 |
| 55 | MF PRECISION PLUS 1.56 High-Index CZ (LONGE) | BIFOCAL | 1.74 | POLI | Blue Care | 4 | 1417.88 | 22.52 |
| 56 | MF PRECISION MAX 1.56 CR-39 MA (PERTO) | PROGRESSIVA | 1.56 | High-Index | PhotoMax | 2 | 1416.58 | 301.16 |
| 57 | LT PRECISION BLUE 1.59 High-Index (LONGE) | PROGRESSIVA | 1.59 | Trivex | Fotossensivel | 3 | 1395.36 | 30.09 |
| 58 | LT PRECISION BLUE 1.67 POLI (INT) | BIFOCAL\|PROGRESSIVA | 1.56\|1.59 | Trivex\|ULTRAVEX | Fotossensivel | 3 | 1362.48 | 545.77 |
| 59 | BVS PRECISION HD 1.56 CR-39 CZ (INT) | PROGRESSIVA | 1.50 | Trivex | AR | 4 | 1362.16 | 277.68 |
| 60 | BF ULTEX 1.56 ULTRAVEX ROXO (LONGE) | BIFOCAL | 1.67 | Trivex | Blue Care | 6 | 1337.04 | 401.10 |
| 61 | MF PRECISION HD 1.50 CR-39 (INT) | MONOFOCAL | 1.67 | Trivex | AR | 8 | 1305.92 | -17.68 |
| 62 | LT PRECISION 1.60 ULTRAVEX ROXO (INT) | PROGRESSIVA | 1.60 | ULTRAVEX | PhotoMax | 2 | 1293.50 | 60.90 |
| 63 | MF PRECISION MAX 1.50 ULTRAVEX VERDE (PERTO) | MONOFOCAL | 1.59 | High-Index | PhotoMax | 4 | 1227.60 | 552.80 |
| 64 | BVS PRECISION EASY 1.59 Trivex VERDE (LONGE) | BIFOCAL | 1.74 | ULTRAVEX | Incolor | 4 | 1209.88 | 370.28 |
| 65 | MF PRECISION HD 1.60 ULTRAVEX CZ (PERTO) | OCUPACIONAL | 1.50 | ULTRAVEX | Blue Care | 5 | 1208.10 | -341.50 |
| 66 | MF PRECISION DUO HD 1.60 ULTRAVEX ROXO (LONGE) | PROGRESSIVA | 1.74 | POLI | AR | 3 | 1202.94 | 325.35 |
| 67 | BF ULTEX 1.67 Trivex VERDE (INT) | OCUPACIONAL | 1.56 | Trivex | AR | 8 | 1196.80 | 512.16 |
| 68 | BVS PRECISION HD 1.50 High-Index ROXO (INT) | PROGRESSIVA | 1.50 | CR-39 | Blue Care | 3 | 1178.79 | 41.94 |
| 69 | MF PRECISION PLUS 1.60 CR-39 MA (PERTO) | OCUPACIONAL | 1.60 | ULTRAVEX | Fotossensivel | 5 | 1158.25 | 194.70 |
| 70 | LT PRECISION BLUE 1.60 Trivex (INT) | OCUPACIONAL | 1.50 | ULTRAVEX | Blue Care | 5 | 1122.50 | -38.80 |
| 71 | BF ULTEX 1.59 CR-39 MA (PERTO) | OCUPACIONAL | 1.67 | Trivex | Blue Care | 6 | 1096.14 | 384.60 |
| 72 | BVS PRECISION EASY 1.74 POLI MA (PERTO) | BIFOCAL | 1.59 | POLI | AR | 4 | 1073.68 | 350.24 |
| 73 | LT PRECISION BLUE 1.67 High-Index VERDE (INT) | PROGRESSIVA | 1.56 | ULTRAVEX | PhotoMax | 2 | 1067.18 | 411.28 |
| 74 | MF PRECISION DUO EASY 1.60 Trivex CZ (INT) | BIFOCAL | 1.60 | POLI | Fotossensivel | 3 | 1060.62 | -248.16 |
| 75 | BVS PRECISION EASY 1.67 CR-39 VERDE (LONGE) | BIFOCAL | 1.59 | POLI | Fotossensivel | 3 | 1030.35 | 477.84 |
| 76 | LT PRECISION 1.59 High-Index (LONGE) | MONOFOCAL | 1.67 | High-Index | PhotoMax | 3 | 992.28 | 357.06 |
| 77 | BVS PRECISION HD 1.50 ULTRAVEX (PERTO) | OCUPACIONAL | 1.67 | High-Index | AR | 4 | 991.44 | -170.44 |
| 78 | BVS PRECISION DIG 1.60 POLI CZ (PERTO) | OCUPACIONAL | 1.60 | High-Index | PhotoMax | 3 | 979.62 | 152.10 |
| 79 | BF ULTEX 1.60 High-Index (PERTO) | OCUPACIONAL | 1.56 | Trivex | Blue Care | 7 | 953.68 | -46.27 |
| 80 | LT PRECISION BLUE 1.50 ULTRAVEX ROXO (INT) | PROGRESSIVA | 1.56 | Trivex | Blue Care | 2 | 953.14 | -76.26 |
| 81 | BVS PRECISION EASY 1.59 POLI (PERTO) | OCUPACIONAL | 1.74 | POLI | AR | 4 | 931.96 | 451.80 |
| 82 | MF PRECISION HD 1.74 Trivex (INT) | OCUPACIONAL | 1.67 | CR-39 | Fotossensivel | 4 | 920.96 | 280.16 |
| 83 | BF ULTEX 1.56 High-Index MA (PERTO) | BIFOCAL | 1.50 | CR-39 | AR | 4 | 906.44 | 407.68 |

### 2.2 Observações para o formulário AHP

1. **83 famílias = 88 registros.** Quatro famílias aparecem mais de uma vez com atributos diferentes:
   - `LT PRECISION 1.59 Trivex MA (PERTO)` — 3 registros
   - `BF ULTEX 1.50 ULTRAVEX VERDE (INT)` — 2 registros
   - `BVS PRECISION EASY 1.74 Trivex CZ (PERTO)` — 2 registros
   - `LT PRECISION BLUE 1.67 POLI (INT)` — 2 registros
   O detalhamento linha a linha (Tipo, Índice, Material, Revestimento, Quantidade, Preço/Custo, Valor, Margem, Data) está em `data/classe_a_registros.csv`. Para o AHP, recomenda-se usar **as colunas**, não o nome da família.
2. **O nome da família não reproduz integralmente as colunas.** O nome comercial identifica a linha do produto e o faixa de uso, enquanto as colunas registram os atributos técnicos de cada item vendido. Exemplo: a família `LT PRECISION 1.59 Trivex MA (PERTO)` tem registros com `Material=High-Index` e `Material=ULTRAVEX`.
3. Sugestão para o forms: pedir comparação par a par entre **Tipo, Material, Revestimento e Índice** usando as categorias do item 1, e usar a tabela acima apenas como contexto de quais produtos são Classe A.

---

## 3. ULTRAVEX é material ou nome comercial?

**Resposta: na base, ULTRAVEX é material — e tecnicamente isso está correto.**

1. **Na base consolidada dos 200 registros:** os valores distintos da coluna `Material` são
   `CR-39`, `POLI`, `ULTRAVEX`, `Trivex` e `High-Index`.
   Assim, ULTRAVEX aparece lado a lado com CR-39 e Trivex, com 56 ocorrências (o material mais frequente).
2. **Nos arquivos de origem fornecidos pela empresa:** aparece na posição de material no nome,
   ex.: `LT PRECISION BLUE CARE 1.60 ULTRAVEX AR (VERDE)` — mesmo padrão de
   `BVS PRECISION DIG 1.59 POLI INC (INT)`.
3. **Tecnicamente:** ULTRAVEX é nome comercial **de uma família de material** (resina hard de alto impacto, índice ~1,58, UV400), comparada em tabelas técnicas lado a lado com CR-39, policarbonato, mid-index e high-index (ex.: Universe Optical). Não é apenas um produto.
4. **Não confundir:** `BF ULTEX` é **família** de produto (linha bifocal), diferente de `ULTRAVEX` (material).

**Conclusão para o forms:** manter ULTRAVEX como opção de material, com as 5 opções: CR-39, POLI, ULTRAVEX, Trivex, High-Index.

---

*Compilado a partir de `data/dados_vendas.json` — apuração em `src/lentes/analises/atributos.py` (curva ABC/Pareto).*
