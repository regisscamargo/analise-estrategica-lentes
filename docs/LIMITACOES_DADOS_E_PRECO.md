# Limitações da base: recorte temporal, registros excluídos e natureza do preço

Este documento responde a três perguntas que precisam ficar explícitas na dissertação: **quais registros não entraram na análise**, **o que aconteceu com os meses e com produtos específicos** e **o que representa o campo de preço unitário da base publicada**.

---

## Respostas objetivas (resumo)

### A) Registros descartados, meses e produtos específicos — como limitação

A base publicada é um **recorte de 200 registros**, obtido de um material bruto de aproximadamente 542 linhas; cerca de 342 não foram incorporados. Os motivos registrados foram: arquivo `.xls` de leitura difícil, campos obrigatórios vazios ou inconsistentes, planilha classificada com apenas 49 linhas e valores considerados inválidos. **A lista linha a linha dos excluídos não foi preservada**, de modo que a seleção não pode ser auditada e os resultados não devem ser apresentados como censo das vendas da empresa.

Quanto aos meses, **não há registro de meses inteiros descartados**. A cobertura vai de julho de 2025 a julho de 2026, com densidade irregular: 22 registros em outubro, novembro e dezembro de 2025, 10 em março de 2026 e 5 em julho de 2026 (mês parcial). Os documentos de apoio divergem entre nov/2025 e dez/2025–mar/2026, sem resolução.

Como produto específico, a linha **sem classificação de família** (`0.SEM FAMILIA`, 1 unidade, R$ 244,11) foi excluída por não permitir a análise de portfólio; linhas com identificação de clientes foram removidas na anonimização. As 83 famílias da Classe A são **corte analítico** da curva ABC, não descarte. Persistem ainda 77 registros com margem negativa (−R$ 13.644,49), que exigem validação.

**Limitação:** qualquer conclusão sobre sazonalidade, tendência ou representatividade é condicionada a esse recorte; a base não é um censo e não cobre doze meses completos e contínuos.

### B) Preço de venda: preço efetivo ou tabela de preços

`Preco_Unitario` é o **preço unitário médio de venda apurado por linha** no período, conforme a coluna "Preço médio" do relatório fornecido pela empresa. **Não é o preço efetivo de uma transação individual** — a base não contém identificador de pedido — e **não é uma tabela de preços**: existem 200 preços distintos em 200 registros, e a mesma família aparece com valores diferentes (ex.: `LT PRECISION 1.59 Trivex MA (PERTO)`: R$ 423,32 / R$ 248,19 / R$ 368,90). Não há registro de descontos, promoções, condições comerciais ou vigência de tabela.

**Limitação:** os cálculos de faturamento e margem são coerentes com o preço informado, mas comparações de preço entre famílias não autorizam afirmar que uma possui preço de tabela maior ou menor que outra. Redação recomendada: **"Preço unitário médio de venda por registro, conforme fornecido/consolidado a partir dos relatórios da empresa."**

---

## 1. Registros descartados

A base publicada em `data/dados_vendas.json` contém **200 registros**. A documentação de apoio da empresa registra que o material bruto reunia **mais de 500 linhas** (aproximadamente 542) e que, após o tratamento, **cerca de 342 registros não foram incorporados** à análise.

Os motivos documentados para o descarte são:

| Motivo registrado | Efeito sobre a base final |
|---|---|
| Formato do arquivo original incompatível com a leitura disponível (`.xls`) | Parte das linhas não pôde ser recuperada integralmente |
| Campos obrigatórios vazios ou inconsistentes | Registros incompletos não foram mantidos |
| Planilha classificada continha apenas um subconjunto filtrado (49 linhas) | Não cobre o universo bruto |
| Valores considerados negativos ou inconsistentes | Registros apontados como inválidos foram retirados |

**Limitação:** o material publicado não preserva a lista linha a linha dos registros excluídos nem o critério exato aplicado a cada um. Não é possível auditar a seleção nem reconstruir a base bruta a partir deste repositório. Consequentemente, os resultados descrevem o recorte de 200 registros e **não podem ser apresentados como censo das vendas da empresa**.

**Ressalva importante:** embora um dos motivos registrados seja a remoção de valores negativos, a base analisada conserva **77 registros com margem acumulada negativa** (custo unitário acima do preço unitário), somando **−R$ 13.644,49**. O critério, portanto, não foi aplicado de forma uniforme. Esses casos devem ser tratados como **itens a confirmar com a empresa** — podem refletir condição comercial combinada ou erro de lançamento — e não como evidência de prejuízo.

---

## 2. Meses descartados e cobertura temporal

Não há registro documental identificando **quais meses foram integralmente descartados**. O que se pode caracterizar com segurança é a cobertura irregular do material publicado:

| Mês | Registros | Períodos observados |
|---|---:|---|
| 2025-07 | 17 | 08/07 a 31/07 |
| 2025-08 | 14 | 01/08 a 29/08 |
| 2025-09 | 13 | 01/09 a 25/09 |
| 2025-10 | 22 | 02/10 a 31/10 |
| 2025-11 | 22 | 02/11 a 30/11 |
| 2025-12 | 22 | 01/12 a 31/12 |
| 2026-01 | 15 | 04/01 a 31/01 |
| 2026-02 | 15 | 03/02 a 28/02 |
| 2026-03 | 10 | 01/03 a 29/03 |
| 2026-04 | 13 | 02/04 a 30/04 |
| 2026-05 | 19 | 01/05 a 31/05 |
| 2026-06 | 13 | 01/06 a 30/06 |
| 2026-07 | 5 | 01/07 a 08/07 (mês parcial) |

A base cobre **13 meses, de julho de 2025 a julho de 2026**, mas com densidade desigual: outubro a dezembro de 2025 concentram 22 registros cada, enquanto março de 2026 tem 10 e julho de 2026 apenas 5 (mês incompleto).

Há ainda divergência de período entre os documentos de apoio: o relatório original de vendas por cliente é filtrado para **novembro de 2025**, enquanto documentos antigos citam **dezembro de 2025 a março de 2026**. Essa inconsistência não foi resolvida na documentação recebida.

**Limitação:** qualquer leitura de sazonalidade, tendência ou comparação mês a mês é indicativa. Diferenças observadas podem refletir cobertura desigual — e não apenas comportamento de vendas. Não se deve afirmar que a base representa doze meses completos e contínuos.

---

## 3. Produtos específicos excluídos

O relatório original de vendas por família continha uma linha **sem classificação de família** (`0.SEM FAMILIA`), com uma unidade e valor de R$ 244,11. Essa linha **não aparece na base publicada** — ela foi excluída por não possuir família identificado, critério necessário para a análise de portfólio. Trata-se do único produto específico cuja exclusão pode ser documentada a partir do material disponível.

Também foram retiradas na anonimização as linhas que identificavam clientes e unidades comerciais. Permaneceram apenas os atributos de produto, quantidades, valores e datas.

A coorte de **83 famílias da Classe A** usada no framework AHP/DEMATEL/WSM **não é um descarte**: é um corte analítico da curva ABC. As demais famílias continuam presentes na caracterização geral do portfólio (193 famílias).

**Limitação:** não há registro de exclusão de outras famílias específicas por decisão metodológica. Famílias com margem negativa foram mantidas e precisam de validação antes de qualquer decisão comercial (ver item 1).

---

## 4. O que é o preço de venda: preço efetivo ou tabela de preços?

### 4.1 O que diz a fonte

No relatório fornecido pela empresa, a coluna se chama **"Preço médio"** e vem acompanhada de "Quantidade" e "Valor" por família. Ou seja, o valor já era um **preço unitário médio apurado no período do relatório**, e não um preço unitário de uma transação individual. A base publicada manteve essa grandeza no campo `Preco_Unitario`.

### 4.2 O que mostra a base publicada

- `Valor_Total = Preco_Unitario × Quantidade` em todos os 200 registros.
- `Margem = (Preco_Unitario − Custo_Unitario) × Quantidade` em todos os 200 registros.
- Existem **200 valores distintos de `Preco_Unitario` em 200 registros**.
- Famílias que aparecem mais de uma vez apresentam **preços diferentes entre si**. Exemplo: `LT PRECISION 1.59 Trivex MA (PERTO)` aparece com R$ 423,32; R$ 248,19 e R$ 368,90.

Uma tabela de preços fixaria um mesmo valor para um mesmo produto. Como isso não ocorre, o campo **não é uma tabela de preços**.

### 4.3 Resposta objetiva

| Pergunta | Resposta |
|---|---|
| O campo é o preço de venda efetivo de cada transação? | **Não.** É o preço unitário médio registrado por linha no período; a base não tem identificador de pedido que permita falar em transação específica. |
| É um preço de tabela? | **Não.** Não há valor fixo por produto; 200 registros têm 200 preços distintos. |
| Como deve ser descrito na dissertação? | **Preço unitário médio de venda por registro, conforme fornecido/consolidado a partir dos relatórios da empresa.** |
| É possível separar preço de lista, desconto e preço efetivo? | **Não.** A base não registra descontos, promoções, condições comerciais nem vigência de tabela. |

### 4.4 Implicação para os resultados

Faturamento e margem são internamente coerentes com o preço informado, portanto os cálculos da pesquisa são válidos sobre a base recebida. Porém, comparações de preço entre famílias refletem o valor apurado em cada linha e **não autorizam afirmar** que determinada família tem preço de tabela maior ou menor que outra.

---

## 5. Como citar este documento

Ao descrever a base na dissertação, usar a redação:

> A base analisada é um recorte de 200 registros consolidados a partir de relatórios de vendas fornecidos pela empresa, com cobertura temporal irregular entre julho de 2025 e julho de 2026. Registros sem classificação de família e campos inconsistentes foram excluídos no tratamento original; a lista dos excluídos não foi preservada. O campo de preço unitário corresponde ao preço médio de venda apurado por linha no período, e não a um preço de tabela ou a uma transação individual identificada.

---

## Divergência entre atributos e nome da família

**Situação:** pendente de confirmação com a empresa. Os dados não foram alterados.

O nome de cada família cita um material e um índice de refração. Eles foram comparados com as colunas `Material` e `Indice` dos 200 registros:

| Verificação | Resultado |
|---|---|
| `Material` igual ao material do nome | 45 de 200 (22,5%); esperado por acaso: 19,7% |
| `Indice` igual ao índice do nome | 38 de 200 (19,0%); esperado por acaso: 16,7% |
| Famílias com mais de um registro e atributos idênticos entre eles | 0 de 6 |
| Famílias de prefixo `BF` registradas como `BIFOCAL` (supondo que `BF` signifique bifocal) | 6 de 19 |

A concordância próxima do acaso indica que essas colunas podem não descrever o produto citado no nome. O nome não permite verificar `Revestimento`.

**Efeito medido:** em uma simulação, `Material` e `Indice` foram substituídos pelos valores do nome, sem alterar a base publicada. Em relação ao cenário S0, a primeira colocada muda, apenas 5 famílias permanecem no top 10 (10 no top 20) e 82 das 83 mudam de posição (média de 22,6; máximo de 59). As regras de associação passam de 21 para 23.

**Consequência:** até que a empresa confirme os atributos, as regras de associação, as redes DEMATEL, o ranking WSM e as análises por tipo, material e índice devem ser tratados como provisórios. Faturamento, margem, volume e curva ABC por família não dependem dessas colunas.

