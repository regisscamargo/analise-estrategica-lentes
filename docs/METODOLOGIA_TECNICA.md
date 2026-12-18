# METODOLOGIA TÉCNICA E FUNDAMENTAÇÃO TEÓRICA
## Análise Estratégica de Portfólio de Produtos

---

## 1. INTRODUÇÃO E CONTEXTO

Este documento delineia a abordagem metodológica adotada para a análise exploratória e estratégica do portfólio de lentes, estruturada em técnicas de business analytics aplicadas ao problema de otimização de portfólio. A base analisada provém dos CSVs e dos dados fornecidos pela empresa, consolidados em `data/dados_vendas.json`.

---

## 2. FUNDAMENTOS TEÓRICOS

### 2.1 Análise Exploratória de Dados (EDA - Exploratory Data Analysis)

**Definição Formal:**
Conforme formulado por Tukey (1977), EDA compreende um conjunto de técnicas estatísticas descritivas cujo objetivo é descrever, resumir e visualizar características estruturais dos dados sem imposição de modelos paramétricos prévios.

**Aplicação ao Contexto:**
- Inspeção sistemática dos 200 registros de vendas de lentes
- Extração de dimensões críticas: Família, Tipo, Índice, Material, Revestimento, Quantidade, Preço unitário, Custo unitário, Valor total e Margem
- Identificação de anomalias, padrões de distribuição e correlações estruturais
- Tratamento robusto de valores ausentes (NA) e conversão de formato de dados heterogêneos

**Justificativa:**
A abordagem exploratória é essencial em domínios onde não há hipóteses a priori suficientemente validadas, permitindo a obtenção de insights a partir dos dados fornecidos pela empresa sem viés de confirmação.

---

## 3. FRAMEWORK ANALÍTICO: MATRIZ DE POSICIONAMENTO ESTRATÉGICO

### 3.1 Modelo Teórico Base: Matriz de Crescimento-Participação (BCG Matrix)

**Fundação Conceitual:**
O framework de análise utiliza uma adaptação da Boston Consulting Group Matrix (Henderson, 1970), que segmenta portfólios em quadrantes bidimensionais:

```
┌────────────────────────────────────────────┐
│  EIXO HORIZONTAL: Volume de Vendas (Qtd)  │
│  EIXO VERTICAL:   Margem Unitária (%)     │
└────────────────────────────────────────────┘
```

**Operacionalização:**
A matriz é calibrada através de métricas calculadas por família de produto:
- **X**: ∑Quantidade (agregação de todas as transações por família)
- **Y**: Margem percentual = (Preço unitário − Custo unitário) / Preço unitário × 100

**Limites Críticos:**
- Mediana de quantidade vendida: **M_Qtd** (threshold de "baixa" vs. "alta")
- Mediana de margem percentual: **M_Marg%** (threshold de "baixa" vs. "alta")

---

## 4. METODOLOGIA DE ANÁLISE ESTRUTURADA

### 4.1 Segmentação de Portfólio (6 Dimensões Analíticas)

#### **Análise 1: Desempenho em Volume (Top 5 Maiores Vendedores)**
- **Métrica Primária**: ∑Quantidade agrupada por Família
- **Ordenação**: Descendente (maior → menor)
- **Aplicação Estratégica**: Identificar produtos que sustentam o fluxo de caixa operacional
- **Insight Esperado**: Produtos que sustentam a operação principal

#### **Análise 2: Baixo Desempenho em Volume (Top 5 Menores Vendedores)**
- **Métrica Primária**: ∑Quantidade agrupada por Família
- **Ordenação**: Ascendente (menor → maior)
- **Aplicação Estratégica**: Candidatos a descontinuação ou revisão de estratégia comercial
- **Insight Esperado**: Produtos com baixa tração de mercado

#### **Análise 3: Eficiência de Margem (Top 5 Maiores Margens Unitárias)**
- **Métrica Primária**: E[Margem %] agrupada por Família
  - Fórmula: $\text{Margem\%} = \frac{\text{Preço unitário} - \text{Custo unitário}}{\text{Preço unitário}} \times 100$
- **Agregação**: Média aritmética simples (E[·])
- **Aplicação Estratégica**: Produtos de elevada rentabilidade, indicadores de pricing power
- **Insight Esperado**: Oportunidades de maximização de lucro

#### **Análise 4: Baixa Eficiência de Margem (Top 5 Menores Margens)**
- **Métrica Primária**: E[Margem %] agrupada por Família
- **Ordenação**: Ascendente
- **Aplicação Estratégica**: Produtos sob pressão competitiva ou desgaste de mercado
- **Insight Esperado**: Possíveis redefinições de posicionamento ou custo

#### **Análise 5: Matriz Oportunidades-Impacto (Low Volume × High Margin)**
- **Formalização**:
  $$S = \{p \in P \mid Q(p) < M_{\text{Qtd}} \wedge M\%(p) > M_{\text{Marg\%}}\}$$
  
  onde:
  - $P$ = conjunto de todas as famílias
  - $Q(p)$ = quantidade total vendida da família $p$
  - $M\%(p)$ = margem percentual média da família $p$
  - $M_{\text{Qtd}}, M_{\text{Marg\%}}$ = thresholds medianos

- **Interpretação Estratégica**: Produtos com elevada margem mas baixa adoção representam "oportunidades dormentes" passíveis de investimento em marketing, distribuição ou repositionamento
- **Recomendação**: Aumento de investimento em divulgação e força de venda para alavancar volume

#### **Análise 6: Produtos Críticos para Descontinuação (Low Volume × Low Margin)**
- **Formalização**:
  $$D = \{p \in P \mid Q(p) < M_{\text{Qtd}} \wedge M\%(p) < M_{\text{Marg\%}}\}$$

- **Interpretação Estratégica**: Produtos que não geram volume suficiente nem apresentam margens que justifiquem sua permanência no portfólio
- **Implicação Financeira**: Consumem recursos (SKU management, marketing, logística) sem retorno adequado
- **Recomendação**: Avaliar descontinuação ou consolidação em produtos similares

---

## 5. MODELAGEM DE DADOS

### 5.1 Estrutura de Dados Estendida

O modelo foi ampliado para incorporar dimensões adicionais necessárias para análise mais granular:

| Atributo | Tipo | Descrição Técnica |
|----------|------|-------------------|
| **Tipo** | Categorical | Classificação funcional do produto (ex: esférica, cilíndrica, multifocal) |
| **Marca** | Categorical | Proveniência do fabricante; permite análise de concentração de fornecedor |
| **Modelo** | Categorical | Identificação única do produto conforme especificação técnica |
| **Tipo de Produto** | Categorical | Categoria agregada para fins de segmentação (ex: oftálmico, óptico) |
| **Material** | Categorical | Composição de material; afeta margem de produção e diferenciação |
| **Registros** | Integer | Contagem de transações/movimentações por SKU; proxy para volatilidade operacional |
| **Qtd** | Float | Quantidade agregada em unidades de medida do produto |
| **Custo** | Float | Custo unitário de aquisição/produção; base para cálculo de margem |
| **V.Bruta** | Float | Receita nominal: $\text{V.Bruta} = \text{Qtd} \times \text{Preço Unitário}$ |
| **V.Líquida** | Float | Receita após ajustes (descontos, devoluções, impostos): $\text{V.Líquida} = \text{V.Bruta} - \text{Ajustes}$ |
| **%** | Float | Métrica percentual contextual (ex: Margem %, Participação %, Taxa de Devolução %) |

### 5.2 Pipeline de Transformação de Dados

**Etapa 1: Ingestão**
- Leitura da base consolidada em `data/dados_vendas.json`
- Conversão para a representação tabular em `data/dados_vendas.csv`

**Etapa 2: Limpeza**
- Conversão de números em formato brasileiro (separador decimal "," e milhares ".")
- Identificação e tratamento de valores ausentes (NA, vazio, "nan")
- Remoção de registros incompletos em dimensões críticas

**Etapa 3: Transformação**
- Cálculo de métricas derivadas:
  - $\text{Margem} = (\text{Preço unitário} - \text{Custo unitário}) \times \text{Quantidade}$
  - $\text{Margem\%} = \frac{\text{Preço unitário} - \text{Custo unitário}}{\text{Preço unitário}} \times 100$
- Agregação por família
- Normalização de unidades

**Etapa 4: Validação**
- Verificação de integridade (somas, ranges esperados)
- Detecção de outliers mediante estatísticas descritivas

---

## 6. TÉCNICAS ESTATÍSTICAS EMPREGADAS

### 6.1 Estatísticas Descritivas
- **Medidas de Tendência Central**: Média aritmética simples para margens
- **Medidas de Dispersão**: Mediana como threshold para segmentação (robusta a outliers)
- **Agregações**: Soma para volume, média para taxa unitária

### 6.2 Análise Comparativa
- **Ordenação por Ranking**: Identifica extremos (máximos e mínimos)
- **Comparação Intrafamiliar**: Heterogeneidade de preços e margens dentro da mesma família

### 6.3 Análise Multidimensional
- **Matriz Bidimensional**: Cruzamento de volume × margem em espaço 2D
- **Segmentação por Quadrante**: Classificação automática em 4 estratégias

---

## 7. VISUALIZAÇÃO E COMUNICAÇÃO DE RESULTADOS

### 7.1 Princípios de Design
- **Gráficos de Barras Horizontais**: Facilita leitura de nomes longos (famílias)
- **Anotações de Valores**: Quantificação explicita de métricas-chave
- **Codificação Cromática**: Diferenciação semântica (verde = positivo, vermelho = negativo)
- **Scatter Plot com Quadrantes**: Visualização simultânea de duas dimensões críticas

### 7.2 Elementos Visuais
- Linhas de referência (mediana) destacam decisões estratégicas
- Anotações posicionadas para evitar sobreposição
- Paleta de cores WCAG-2 compliant (acessível a daltônicos)

---

## 8. LIMITAÇÕES E CONSIDERAÇÕES METODOLÓGICAS

### 8.1 Premissas
1. **Independência de Observações**: Assume-se que cada transação é independente
2. **Estacionariedade**: Presume-se que padrões passados refletem condições presente/futuro
3. **Dados Completos em Dimensões Críticas**: Exclusão de registros com Qtd/Valor ausentes pode introduzir viés de seleção

### 8.2 Limitações
- Análise cross-sectional (snapshot) não captura dinâmica temporal
- Ausência de análise causal; correlações não implicam causalidade
- Segmentação por mediana pode não refletir dinâmica do negócio (considerar P75/P25)

### 8.3 Recomendações para Extensão
1. **Série Temporal**: Incorporar dimensão temporal para identificar trends
2. **Análise de Sensibilidade**: Teste de robustez com thresholds alternativos
3. **Modelagem Preditiva**: Regressão ou ML para prever demanda futura
4. **Elasticidade de Preço**: Estimar impacto de variações de preço em volume

---

## 9. CONCLUSÃO METODOLÓGICA

O framework apresentado articula técnicas consolidadas de business analytics (BCG Matrix, EDA) com rigor estatístico apropriado para um contexto acadêmico. A operacionalização via Python/Pandas garante reprodutibilidade e escalabilidade para análises futuras, enquanto a segmentação multidimensional permite decisões estratégicas fundamentadas em dados.

---

**Referências Principais:**
- Tukey, J. W. (1977). *Exploratory Data Analysis*. Addison-Wesley.
- Henderson, B. D. (1970). "The Product Portfolio". The Boston Consulting Group.
- Hastie, T., Tibshirani, R., & Friedman, J. (2009). *The Elements of Statistical Learning*.

---

**Data de Elaboração:** 26 de Fevereiro de 2026  
**Versão:** 1.0
