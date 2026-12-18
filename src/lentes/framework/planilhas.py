"""Exporta as planilhas XLSX a partir de ``tabelas_payload.json``.

Executar depois de ``python -m lentes framework``, que grava o payload com os valores
recalculados. As planilhas contêm valores estáticos, sem fórmulas.
"""
from openpyxl import Workbook
from openpyxl.styles import Alignment, Font
from openpyxl.utils import get_column_letter
from openpyxl.worksheet.worksheet import Worksheet

from lentes.comum.console import secao
from lentes.comum.dados import ler_json
from lentes.framework.parametros import PASTA_SAIDA


def _formatar_celulas(celula, linha: int, coluna: int, bloco: dict) -> None:
    """Negrito no cabeçalho; formatos por coluna, sobrepostos pelos formatos por linha."""
    celula.alignment = Alignment(wrap_text=True, vertical="center")
    if linha == 0:
        celula.font = Font(bold=True)
        return
    formato = bloco.get("formatos_linha", {}).get(str(linha - 1), {}).get(str(coluna))
    formato = formato or bloco.get("formatos", {}).get(str(coluna))
    if formato:
        celula.number_format = formato


def escrever_bloco(ws: Worksheet, inicio: int, bloco: dict) -> int:
    """Escreve cabeçalho e linhas a partir de ``inicio``; devolve a próxima linha livre."""
    matriz = [bloco["cabecalhos"], *bloco["linhas"]]
    colunas = max(len(linha) for linha in matriz)
    for r, linha in enumerate(matriz):
        for c in range(colunas):
            celula = ws.cell(row=inicio + r + 1, column=c + 1,
                             value=linha[c] if c < len(linha) else None)
            _formatar_celulas(celula, r, c, bloco)

    for c in range(colunas):
        amostras = [str(linha[c]) if c < len(linha) else "" for linha in matriz[:81]]
        largura = min(58, max(12, *(min(len(a) + 2, 56) for a in amostras)))
        ws.column_dimensions[get_column_letter(c + 1)].width = largura

    if inicio == 0:
        ws.freeze_panes = "A2"
    return inicio + len(matriz) + 1


def escrever_nota(ws: Worksheet, linha: int, texto: str, italico: bool = True) -> int:
    celula = ws.cell(row=linha + 1, column=1, value=texto or "")
    celula.font = Font(italic=italico, size=10)
    celula.alignment = Alignment(wrap_text=not italico)
    return linha + 2


def criar_aba(wb: Workbook, aba: dict) -> None:
    ws = wb.create_sheet(aba["nome"])
    ws.sheet_view.showGridLines = False
    linha = escrever_nota(ws, escrever_bloco(ws, 0, aba), aba["nota"])
    for adicional in aba["secoes"]:
        ws.cell(row=linha + 1, column=1, value=adicional["titulo"]).font = Font(bold=True)
        linha = escrever_bloco(ws, linha + 1, adicional)
        if adicional["nota"]:
            linha = escrever_nota(ws, linha, adicional["nota"], italico=False) + 1


def main() -> None:
    payload = PASTA_SAIDA / "tabelas_payload.json"
    if not payload.exists():
        raise SystemExit(f"{payload} não existe. Execute antes: python -m lentes framework")
    secao("Planilhas XLSX")
    for livro in ler_json(payload)["livros"]:
        wb = Workbook()
        wb.remove(wb.active)
        for aba in livro["abas"]:
            criar_aba(wb, aba)
        wb.save(PASTA_SAIDA / livro["arquivo"])
        print(f"  {livro['arquivo']}: {len(livro['abas'])} abas exportadas.")
