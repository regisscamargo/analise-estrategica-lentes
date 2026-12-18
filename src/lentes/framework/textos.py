# ruff: noqa: E501, W291 -- linhas do Markdown gerado (dois espaços finais = quebra).
"""Textos em Markdown gerados pela rodada: números, respostas ao briefing e legendas."""
from lentes.comum.caminhos import DOCS, RAIZ
from lentes.comum.formatacao import br
from lentes.framework.cenarios import ordem_decrescente
from lentes.framework.parametros import PASTA_SAIDA
from lentes.framework.resultado import (
    Analise,
    maiores_deslocamentos,
    sha256_base,
    versoes_software,
)

# Gráficos anteriores citados no item 3.4.5 da dissertação.
GRAFICOS_ANTERIORES = (
    ("Painel executivo", "resultados/graficos/01_dashboard_executivo.png"),
    ("Adaptação da matriz BCG", "resultados/graficos/06_matriz_bcg.png"),
    ("Painel semáforo de decisão", "resultados/graficos_decisao/01_semaforo_decisao.png"),
    ("Ranking de margens", "resultados/graficos/03_top_familias_margem.png"),
)


def numeros_da_rodada(a: Analise) -> str:
    """Tabela que confronta a rodada de 07/10 (valores fixos) com o S0 atual."""
    s0, c, p = a.s0, a.abc_wsm, a.portfolio
    classes = p.totais_classes
    primeira = a.familias[ordem_decrescente(s0.wsm.final)[0]]
    rho_s5 = a.comparacoes["S5"].spearman
    datas = [r["Data_Venda"] for r in a.registros]
    total = a.total_pares
    linhas = [
        "# Números da rodada",
        "",
        "| Indicador | Rodada 07/10 | Rodada nova (S0) |",
        "|---|---:|---:|",
        f"| Registros processados | 200 | {len(a.registros)} |",
        f"| Famílias analisadas | 83 | {len(a.familias)} |",
        f"| Regras de associação | 21 | {len(a.regras)} |",
        f"| Cobertura da rede positiva (% dos pares) | 35,38% | "
        f"{br(100 * s0.positiva.pares / total)}% |",
        f"| Cobertura da rede negativa (% dos pares) | não informado | "
        f"{br(100 * s0.negativa.pares / total)}% |",
        f"| Famílias desconectadas | 0 | {a.desconectadas} |",
        f"| Grupos com vetor de atributos idêntico | 7 | {len(a.grupos_identicos)} |",
        f"| CR dimensões | 0,0978 | {br(a.ahp.matrizes['dimensoes'].cr, 4)} |",
        f"| CR valor (3ª rodada) | 0,0559 | {br(a.ahp.matrizes['valor'].cr, 4)} |",
        f"| Spearman WSM × ABC | 0,065 (calculado no briefing) | {br(c.spearman, 4)} |",
        f"| Famílias em comum no top 10 WSM e ABC | 3 | {c.top10_common} |",
        f"| Famílias que subiram / desceram / mantiveram | 39 / 44 / 0 | "
        f"{c.subiram} / {c.desceram} / {c.mesma_posicao} |",
        f"| 1ª família do WSM | MF PRECISION DIGITAL 1.67 ULTRAVEX CZ (PERTO) | {primeira} |",
        f"| Spearman S0 × configuração anterior | não se aplica | {br(rho_s5, 4)} |",
        "",
        "A configuração anterior foi reproduzida como S5 (proximidade de preço e ponderação "
        f"por volume). O Spearman entre S0 e essa configuração é {br(rho_s5, 4)}.",
        "",
        f"**Limite de 0,95:** {br(rho_s5, 4)}; "
        + ("acima" if rho_s5 >= .95 else "abaixo") + " de 0,95.",
        "",
        f"**Base:** SHA-256 `{sha256_base()}`; {min(datas)} a {max(datas)}.",
        f"**Unidade de análise:** as {len(a.familias)} famílias qualificadas da Classe A. Os "
        f"{len(a.registros)} registros da base completa sustentam os agregados e as regras de "
        "associação; o ranking WSM e as redes DEMATEL usam somente essas 83 famílias.",
        f"**Classes ABC:** A = {classes['A'].families} famílias, "
        f"{br(classes['A'].revenue_pct)}% do faturamento; B = {classes['B'].families}, de 80% a "
        f"95%; C = {classes['C'].families}, acima de 95%.",
        "**Matriz positiva:** simétrica; o WSM usa R + C (proeminência). A simetria é uma "
        "limitação, pois as regras de associação podem ser direcionais.",
    ]
    return "\n".join(linhas) + "\n"


def _secao_margens_negativas(a: Analise) -> str:
    """Resposta 7: famílias da Classe A com margem acumulada negativa."""
    negativas = sorted((p.margem, f) for f, p in a.produtos.items() if p.margem < 0)
    familias = {f for _, f in negativas}
    registros = [r for r in a.registros if r["Familia"] in familias]
    custo_maior = [r for r in a.registros if r["Custo_Unitario"] > r["Preco_Unitario"]]
    custo_maior_negativas = [r for r in custo_maior if r["Familia"] in familias]
    com_custo_maior = len(familias & {r["Familia"] for r in custo_maior})
    identidade_confere = all(
        abs(r["Margem"] - (r["Preco_Unitario"] - r["Custo_Unitario"]) * r["Quantidade"]) < .011
        for r in a.registros)
    lista = "; ".join(
        f"{f} ({br(a.produtos[f].margem / a.produtos[f].faturamento * 100)}%; R$ {br(m)})"
        for m, f in negativas)
    conferencia = ("confere em todos os registros." if identidade_confere
                   else "há registros que não conferem.")
    return f"""## 7. Margens negativas na Classe A
{len(negativas)} famílias da Classe A têm margem acumulada negativa: {lista or 'nenhuma'}.

Em {len(custo_maior_negativas)} dos {len(registros)} registros associados a essas famílias, o custo unitário supera o preço; isso ocorre em {com_custo_maior} das {len(negativas)} famílias negativas. No total da base, são {len(custo_maior)} registros com custo maior que preço. A identidade registrada é Margem = (Preço unitário − Custo unitário) × Quantidade e {conferencia} A base não registra auditoria/ajuste para distinguir uma margem negativa válida de erro de lançamento; os dados mostram custos acima do preço nas famílias negativas, mas não confirmam se os lançamentos são válidos ou erros."""


def respostas_briefing(a: Analise) -> str:
    """Respostas às perguntas da seção 7 do briefing."""
    p = a.portfolio
    classes = p.totais_classes
    campos = list(a.registros[0])
    ids = [k for k in campos
           if "pedido" in k.lower() or k.lower() in ("id", "order_id", "numero_pedido")]
    pedido = (f"A base inclui os campos {', '.join(ids)}." if ids
              else "A base não contém identificador de pedido.")
    q25, q50, q75 = a.cenarios["S2"].opcoes.cortes_lift[1:]
    s2 = a.comparacoes["S2"]
    versoes = versoes_software()
    graficos = "\n".join(
        f"- {nome}: {'existe' if (RAIZ / caminho).exists() else 'não foi encontrado'} "
        f"no repositório em `{caminho}`."
        for nome, caminho in GRAFICOS_ANTERIORES)
    progressiva_ar = p.tipo_material_revestimento[("PROGRESSIVA", "ULTRAVEX", "AR")]
    progressiva_trivex = p.tipo_material[("PROGRESSIVA", "Trivex")]
    return f"""# Respostas às perguntas da seção 7

## 1. Identificador de pedido
{pedido} Os {len(a.registros)} registros contêm os campos: {', '.join(campos)}. Sem identificador de pedido, não é possível contar pedidos nem saber quantos continham mais de um produto. Para esta análise, cada linha é tratada como um registro de produto; a associação positiva representa coocorrência de atributos nessa linha. Na dissertação, descreva-a como coocorrência de atributos no registro; a base não identifica compras agrupadas por pedido.

## 2. Faixas fixas de lift (níveis 0 a 4)
| Nível | Faixa de lift |
|---:|---|
| 0 | abaixo de 1,00 |
| 1 | 1,00 até menos de 1,20 |
| 2 | 1,20 até menos de 1,50 |
| 3 | 1,50 até menos de 2,00 |
| 4 | a partir de 2,00 |

Para S2, os limites observados são Q1 = {br(q25, 4)}, Q2 = {br(q50, 4)} e Q3 = {br(q75, 4)}; o nível 0 permanece abaixo de 1,00. S2 contra S0: Spearman {br(s2.spearman, 4)}, sobreposição top 10 {br(s2.top10_overlap_pct, 0)}% e top 20 {br(s2.top20_overlap_pct, 0)}%.

## 3. Cortes da curva ABC
Classe A: até 80% acumulado, {classes['A'].families} famílias e {br(classes['A'].revenue_pct)}% do faturamento. Classe B: acima de 80% até 95%, {classes['B'].families} famílias e {br(classes['B'].revenue_pct)}%. Classe C: acima de 95%, {classes['C'].families} famílias e {br(classes['C'].revenue_pct)}%.

## 4. Cortes da adaptação da matriz BCG
G3 usa as 193 famílias. Os cortes são as medianas: volume = {br(p.mediana_volume, 0)} unidades e margem bruta agregada = {br(p.mediana_margem_pct)}%. Alto é igual ou acima da mediana. A margem por família é margem bruta dividida pelo faturamento da família.

## 5. Versões de software usadas nesta rodada
- Python {versoes['python']}
- NumPy {versoes['numpy']}
- pandas {versoes['pandas']}
- Matplotlib {versoes['matplotlib']}

## 6. Os quatro gráficos mencionados no item 3.4.5
{graficos}

G3 e G6 são os gráficos correspondentes à adaptação estratégica e à contribuição do ranking WSM; G1–G9 são a referência do capítulo 4.

{_secao_margens_negativas(a)}

## Conferência dos valores de margem citados no texto
Progressiva com ULTRAVEX e revestimento AR: {br(progressiva_ar.margin_pct, 1)}% (n = {progressiva_ar.n}); confere com 41,4%. Progressiva com Trivex, agregada sobre os revestimentos: {br(progressiva_trivex.margin_pct, 1)}% (n = {progressiva_trivex.n}); confere com −5,3%. T4 separa os revestimentos, então seus valores de combinação tripla podem diferir.
"""


def legendas_figuras(a: Analise) -> str:
    p = a.portfolio
    familias = f"n: {len(a.familias)} famílias."
    subidas, quedas = maiores_deslocamentos(a.movimento, 5)
    chave_g7 = "; ".join(
        f"{seta}{n} = {a.familias[i]}"
        for seta, indices in (("↑", subidas), ("↓", quedas))
        for n, i in enumerate(indices, 1))
    legendas = {
        "G1": "Faturamento por família, em ordem decrescente, com acumulado e classes ABC. "
              f"Fonte: aba ABC da planilha rastreável e T1. n: {len(p.produtos)} famílias.",
        "G2": "Suporte e confiança das regras; tom/tamanho codifica lift. Fonte: T2. "
              f"n: {len(a.regras)} regras.",
        "G3": "Volume e margem bruta por família; linhas nas medianas de "
              f"{br(p.mediana_volume, 0)} unidades e {br(p.mediana_margem_pct)}%. Fonte: T3 e "
              f"aba ABC. n: {len(p.produtos)} famílias.",
        "G4": "Margem média por tipo de lente e material; células com n menor que 3 estão "
              f"hachuradas. Fonte: aba Dados e notas. n: {len(a.registros)} registros.",
        "G5": "As 15 famílias de maior proeminência (R + C) em cada rede. Fonte: F2. "
              + familias,
        "G6": "As 20 maiores notas WSM, decompostas em peso global × nota por critério. "
              "Fonte: F1 e T6. " + familias,
        "G7": "Posição ABC contra posição WSM; a diagonal indica posições iguais. Spearman = "
              f"{br(a.abc_wsm.spearman, 4)}. Rótulos ↑ e ↓ apontam as cinco maiores subidas e "
              "quedas, identificadas na chave abaixo. Fonte: F1. " + familias,
        "G8": "As 10 famílias que mais subiram e as 10 que mais caíram entre ABC e WSM. "
              "Fonte: F1. " + familias,
        "G9": "Spearman de cada cenário contra S0; S1 mostra mínimo e máximo das 18 rodadas; "
              "linha de referência em 0,90. Fonte: T9. n: S0 e S1–S8.",
    }
    corpo = "\n\n".join(f"**{k}.** {v}" for k, v in legendas.items())
    return f"# Legendas dos gráficos\n\n{corpo}\n\n**Chave do G7:** {chave_g7}\n"


def gravar(a: Analise) -> None:
    DOCS.mkdir(parents=True, exist_ok=True)
    PASTA_SAIDA.mkdir(parents=True, exist_ok=True)
    for caminho, texto in (
        (PASTA_SAIDA / "numeros_da_rodada.md", numeros_da_rodada(a)),
        (DOCS / "RESPOSTAS_BRIEFING.md", respostas_briefing(a)),
        (PASTA_SAIDA / "legendas_figuras.md", legendas_figuras(a)),
    ):
        caminho.write_text(texto, encoding="utf-8")
