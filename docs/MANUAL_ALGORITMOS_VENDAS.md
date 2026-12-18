# Guia prático da análise de portfólio de lentes

Este guia explica, em linguagem não técnica, o que cada programa deste repositório faz e como usar os resultados.

---

## 1. De onde vêm os dados

A base analisada foi construída a partir dos arquivos CSV e das planilhas fornecidos pela empresa. Nomes de clientes e identificadores foram retirados antes da publicação. O arquivo consolidado é `data/dados_vendas.json`, com 200 registros de vendas de lentes entre julho de 2025 e julho de 2026.

Cada linha registra uma família de lente, seus atributos técnicos (tipo, índice, material e revestimento), a quantidade vendida, preço e custo unitários, valor total, margem e data da venda.

---

## 2. O que cada programa faz

| Comando | Em palavras simples |
|---|---|
| `lentes descritiva` | Resume as vendas: quais famílias venderam mais, quais tiveram maior margem e como cada tipo e material se comportou. |
| `lentes avancada` | Permite olhar só um período, tipo ou material, ver a sazonalidade e classificar as famílias na matriz BCG. |
| `lentes atributos` | Cruza tipo, material e revestimento para mostrar quais combinações são mais rentáveis. |
| `lentes regras` | Encontra atributos que aparecem juntos com frequência nos registros. |
| `lentes graficos` | Transforma os números em gráficos para apresentação. |
| `lentes painel` | Sugere ações: investir, vender mais, melhorar margem ou descontinuar. |
| `lentes framework` | Recalcula o ranking que combina nove critérios e gera tabelas e figuras. |
| `lentes planilhas` | Exporta as planilhas com os resultados. |
| `lentes relatorios` | Atualiza os relatórios em Markdown. |
| `lentes resumo` | Inspeciona a base tabular (estrutura, estatísticas e totais). |

---

## 3. Entendendo os gráficos

### 3.1 Matriz BCG

A matriz cruza volume e margem:

```
                        MARGEM ALTA
                             ▲
                             │
          OPORTUNIDADE        │      ESTRELA
          (crescer)           │      (investir)
                             │
      ────────────────────────┼───────────────────────► VOLUME ALTO
                             │
          ABACAXI             │      VACA LEITEIRA
          (rever)             │      (otimizar custos)
                             │
                        MARGEM BAIXA
```

- **Estrela:** vende bem e tem boa margem — manter o foco.
- **Vaca leiteira:** vende bem, mas com margem menor — acompanhar custos.
- **Oportunidade:** boa margem, volume menor — vale estimular.
- **Abacaxi:** volume e margem baixos — revisar.

### 3.2 Semáforo de decisão

`resultados/graficos_decisao/01_semaforo_decisao.png` agrupa as famílias em quatro ações:

- **Investir** — alta margem e alto volume.
- **Vender mais** — potencial de crescimento.
- **Melhorar** — margem a revisar.
- **Descontinuar** — desempenho abaixo da mediana.

### 3.3 Figuras do framework

As figuras G1 a G9 em `resultados/framework/figuras/` mostram a curva ABC, as regras de associação, a matriz BCG adaptada, o mapa de calor de margens, as redes DEMATEL, a contribuição das notas WSM e a comparação entre ABC e WSM, incluindo o teste de sensibilidade.

---

## 4. Como reproduzir

Na raiz do repositório:

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -e .

lentes descritiva
lentes atributos
lentes graficos
lentes painel

lentes framework
lentes planilhas
lentes relatorios
```

Os gráficos e tabelas são gravados em `resultados/`.

---

## 5. Glossário

| Termo | Significado |
|---|---|
| Família | Grupo de produtos similares |
| Margem | Preço de venda menos custo |
| Margem % | Margem dividida pelo preço de venda |
| Faturamento | Soma do valor das vendas |
| Ticket médio | Valor médio por venda |
| Curva ABC | Ordenação das famílias por faturamento acumulado |
| AHP | Método para definir a importância dos critérios |
| DEMATEL | Método para medir interdependências |
| WSM | Soma ponderada que produz a nota final de cada família |

---

## 6. Perguntas frequentes

**Preciso saber programar?** Não. Os gráficos e tabelas já estão em `resultados/` e podem ser abertos diretamente.

**Posso confiar nas recomendações?** Elas são calculadas a partir de métricas objetivas e dos julgamentos registrados. Devem ser usadas como apoio, junto com o contexto do negócio.

**Com que frequência atualizar?** Sempre que houver uma nova base fornecida pela empresa ou alteração nos julgamentos dos critérios.

**O que significa uma margem negativa?** Custo unitário acima do preço unitário. A base não registra se isso é uma condição comercial combinada ou um erro de lançamento; por isso, esses casos devem ser conferidos antes de qualquer decisão.
