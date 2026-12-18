"""Recalcula S0-S8 e grava JSON, payload das tabelas, textos e figuras da entrega."""
import json

from lentes.comum.console import secao, titulo
from lentes.comum.formatacao import br
from lentes.framework import figuras, tabelas, textos
from lentes.framework.parametros import PASTA_SAIDA
from lentes.framework.resultado import Analise, calcular, para_json, serializar


def _gravar_json(nome: str, conteudo: dict) -> None:
    texto = json.dumps(conteudo, ensure_ascii=False, indent=2)
    (PASTA_SAIDA / nome).write_text(texto, encoding="utf-8")


def _resumir(a: Analise) -> None:
    """Resumo da rodada no terminal."""
    titulo("FRAMEWORK AHP + DEMATEL + WSM — PORTFÓLIO DE LENTES")
    secao("Rodada S0")
    linhas = (
        ("Registros", len(a.registros)),
        ("Famílias analisadas (Classe A)", len(a.familias)),
        ("Regras de associação", len(a.regras)),
        ("Cobertura da rede positiva", f"{br(100 * a.s0.positiva.pares / a.total_pares)}%"),
        ("Cobertura da rede negativa", f"{br(100 * a.s0.negativa.pares / a.total_pares)}%"),
        ("Spearman S0 × configuração anterior", br(a.comparacoes["S5"].spearman, 4)),
    )
    for rotulo, valor in linhas:
        print(f"  {rotulo:<40}{valor}")
    secao("Top 10 WSM")
    posicoes = sorted(a.abc_wsm.posicoes_wsm.items(), key=lambda par: par[1])[:10]
    for familia, posicao in posicoes:
        nota = a.s0.wsm.final[a.familias.index(familia)]
        print(f"  {posicao:>2}. {familia:<60} F = {br(nota, 3)}")


def main() -> None:
    analise = calcular()
    PASTA_SAIDA.mkdir(parents=True, exist_ok=True)
    _gravar_json("resultado_framework.json", para_json(analise))
    _gravar_json("tabelas_payload.json", serializar({"livros": tabelas.montar_livros(analise)}))
    textos.gravar(analise)
    figuras.gerar(analise)
    _resumir(analise)
    print(f"\nResultados gravados em {PASTA_SAIDA}")
