# Anexo ao briefing técnico: resultados do instrumento de ponderação

**Para:** Regis  
**De:** Jana  
**Versão 3**, de 23 de setembro de 2026. Complementa a versão 2, de 19 de setembro, sem substituí-la.

Este documento traz os valores que faltavam para rodar o framework: os pesos do AHP, as notas de painel e as duas decisões que estavam pendentes. Tudo o que não aparece aqui permanece exatamente como na versão 2.

## 1. O que este anexo fecha

| Pendência da versão 2 | Situação |
|---|---|
| Aplicação das 13 comparações par a par | Concluída |
| Notas de painel por categoria de atributo | Concluídas |
| Sentido do critério “exigência técnica da surfaçagem” | Decidido: benefício |
| Lista de valores distintos de cada atributo | Recebida em 22/09 |

Com isso não resta nenhuma decisão aberta. A implementação pode começar.

## 2. Como o instrumento foi aplicado

Respondente único: um dos proprietários da empresa, responsável pela área de produção.

O instrumento foi aplicado em três rodadas. A primeira coletou as 13 comparações e as notas de painel. A matriz da dimensão de maximização de valor não atendeu ao limite de consistência (CR = 0,254) e foi reaplicada duas vezes, até fechar em CR = 0,056. As três rodadas precisam constar da planilha de saída, e não apenas a versão válida, porque elas viram material de apêndice da dissertação.

A causa da inconsistência foi saturação da escala, e não contradição do respondente. Ele atribuiu o grau máximo a dois degraus sucessivos da mesma ordem, o que implicaria por transitividade uma razão acima do limite de nove pontos da escala. A ordem declarada (margem bruta, depois faturamento, depois volume) foi preservada em todas as rodadas.

## 3. Matrizes de julgamento finais

Todas na convenção `a[i][j]` = quanto o elemento da linha `i` supera o da coluna `j`.

### 3.1 Dimensões

Ordem: maximização de valor (MV), balanceamento (BAL), aderência estratégica (AE), resiliência (RES).

```text
        MV      BAL     AE      RES
MV      1       3       1       5
BAL     1/3     1       1/3     5
AE      1       3       1       3
RES     1/5     1/5     1/3     1
```

λmax = 4,2640 · CI = 0,0880 · **CR = 0,0978** · prioridades locais: 0,3884 · 0,1853 · 0,3549 · 0,0714

### 3.2 Maximização de valor (rodada válida)

Ordem: faturamento no período (FAT), margem bruta (MARG), volume vendido (VOL).

```text
        FAT     MARG    VOL
FAT     1       1/5     3
MARG    5       1       7
VOL     1/3     1/7     1
```

λmax = 3,0649 · CI = 0,0324 · **CR = 0,0559** · prioridades locais: 0,1884 · 0,7306 · 0,0810

Rodadas descartadas, a registrar na planilha: `a(MARG,FAT)=5, a(FAT,VOL)=5, a(MARG,VOL)=5` com CR = 0,2541, e `a(MARG,FAT)=5, a(FAT,VOL)=5, a(MARG,VOL)=9` com CR recalculado = 0,1009 (informado: 0,1010).

### 3.3 Aderência estratégica

Ordem: interdependências positivas (POS), interdependências negativas (NEG).

```text
        POS     NEG
POS     1       9
NEG     1/9     1
```

CR = 0 por construção (matriz 2x2) · prioridades locais: 0,9000 · 0,1000

### 3.4 Resiliência

Ordem: dependência de fornecedor (FORN), grau de personalização (PERS), exigência técnica (EXIG).

```text
        FORN    PERS    EXIG
FORN    1       1/5     1
PERS    5       1       5
EXIG    1       1/5     1
```

λmax = 3,0000 · CI = 0,0000 · **CR = 0,0000** · prioridades locais: 0,1429 · 0,7143 · 0,1429

### 3.5 Balanceamento

Critério único (disponibilidade de recursos produtivos). Prioridade local = 1,0000. Não há matriz.

## 4. Pesos globais

| # | Critério | Dimensão | Peso global | Sentido |
|---|---|---|---:|---|
| 1 | Interdependências positivas | Aderência estratégica | 31,9424% | benefício |
| 2 | Margem bruta | Maximização de valor | 28,3785% | benefício |
| 3 | Disponibilidade de recursos produtivos | Balanceamento | 18,5282% | benefício |
| 4 | Faturamento no período | Maximização de valor | 7,3173% | benefício |
| 5 | Grau de personalização do produto | Resiliência | 5,0998% | benefício |
| 6 | Interdependências negativas | Aderência estratégica | 3,5492% | custo |
| 7 | Volume vendido | Maximização de valor | 3,1446% | benefício |
| 8 | Dependência de fornecedor do bloco oftálmico | Resiliência | 1,0200% | custo |
| 9 | Exigência técnica da surfaçagem | Resiliência | 1,0200% | benefício |

Soma = 100,0000%.

Os pesos acima devem ser recalculados pelo código a partir das matrizes da seção 3, e não digitados. Eles são valores de conferência.

## 5. Notas de painel, por categoria de atributo

### 5.1 Dependência de fornecedor do bloco oftálmico, por material (custo)

| CR-39 | POLI | ULTRAVEX | Trivex | High-Index |
|---:|---:|---:|---:|---:|
| 1 | 4 | 4 | 9 | 4 |

### 5.2 Grau de personalização do produto, por tipo de lente (benefício)

| Monofocal | Bifocal | Progressiva | Ocupacional |
|---:|---:|---:|---:|
| 1 | 9 | 9 | 9 |

### 5.3 Exigência técnica da surfaçagem, por tipo de lente (benefício)

| Monofocal | Bifocal | Progressiva | Ocupacional |
|---:|---:|---:|---:|
| 1 | 5 | 5 | 5 |

Este critério estava previsto para tipo de lente combinado à faixa de índice de refração. O formulário coletou apenas por tipo de lente; propagar por tipo, sem cruzamento com índice. Sentido: benefício. Não inverter.

### 5.4 Disponibilidade de recursos produtivos, por tipo de lente (benefício)

| Monofocal | Bifocal | Progressiva | Ocupacional |
|---:|---:|---:|---:|
| 9 | 9 | 9 | 9 |

Manter o critério e reportar o comportamento. A nota é constante nos quatro tipos e soma o mesmo valor a todos os produtos; não altera nenhuma posição do ranking, apesar de carregar 18,53% do peso. Não retirar, não renormalizar e não substituir por proxy. Reportar a coluna constante e comparar o ranking com e sem o critério.

## 6. Regras de aplicação

1. Inverter os critérios de custo antes da normalização. São interdependências negativas e dependência de fornecedor. Para notas na escala de 1 a 9, usar `10 - nota`. Para interdependências negativas, inverter depois da conversão linear de R+C para 1 a 9.
2. Propagar notas por categoria. Produto sem valor de atributo registrado precisa ser reportado, não descartado em silêncio.
3. Manter a média geométrica no código, mesmo com um único respondente, para eventual crescimento do painel.
4. Calcular pesos pelo autovetor principal e CI/CR por matriz, usando o índice de consistência tabelado de Saaty (1980). Não usar os percentuais desta seção como entrada.
5. Exportar todas as matrizes intermediárias em planilha, incluindo as três rodadas do bloco de maximização de valor. Nenhum número final deve ser digitado à mão.

## 7. Estrutura de dados

Os arquivos `entradas_julgamentos_ahp.json` e `entradas_notas_painel.json`, em `data/entradas/`, contêm os dados estruturados prontos para execução. As notas de exigência técnica são propagadas por tipo de lente, sem cruzamento com índice.

## 8. Saídas esperadas

Permanecem as oito saídas da versão 2, com os seguintes acréscimos:

9. Confirmar que a coluna de disponibilidade de recursos produtivos é constante e comparar o ranking com e sem esse critério, reportando Spearman.
10. Registrar as três rodadas do bloco de maximização de valor, com CR de cada uma.
11. Rodar cenário alternativo de sensibilidade em que volume fica à frente de faturamento e margem, com as mesmas intensidades. Comparar rankings por Spearman e sobreposição do top 10 e top 20.

Também devem constar os números de cobertura, produtos indistinguíveis e produtos desconectados.

## 9. Checklist

- Os pesos calculados reproduzem a tabela da seção 4.
- CR menor ou igual a 0,10 em todas as matrizes.
- Somente os critérios de custo são invertidos, antes da normalização.
- `T = X(I-X)^-1` converge nas duas matrizes DEMATEL.
- WSM é repetido com ao menos dois conjuntos de cortes do lift, com comparação do topo.
- A planilha contém as matrizes intermediárias e as três rodadas descartadas/válidas.
- Nenhum valor final é digitado manualmente.

## 10. Escopo preservado

Escopo de 83 produtos da Classe A, formulação das duas matrizes de interdependência, mapeamento do lift para a escala de 0 a 4, fórmula da canibalização, procedimento DEMATEL, integração no WSM e comparação final com o baseline ABC, conforme a versão 2 do briefing.
