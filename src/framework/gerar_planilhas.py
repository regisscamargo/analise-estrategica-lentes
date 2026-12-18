"""Exporta as planilhas de resultados a partir de `tabelas_payload.json`.

Executar depois de `gerar_entrega.py`, que produz o payload com os valores
recalculados. As planilhas contêm valores estáticos, sem fórmulas.
"""
from __future__ import annotations

import json
from pathlib import Path

from openpyxl import Workbook
from openpyxl.styles import Alignment, Font
from openpyxl.utils import get_column_letter

SCRIPT_DIR = Path(__file__).resolve().parent
ROOT = SCRIPT_DIR.parents[1]
OUTPUT_DIR = ROOT / "resultados" / "framework"


def write_matrix(ws, start_row, headers, rows, formats=None, row_formats=None):
    """Escreve uma matriz e devolve a primeira linha livre depois dela."""
    formats = formats or {}
    row_formats = row_formats or {}
    matrix = [headers] + [list(row) for row in rows]
    ncol = max(len(headers), *(len(row) for row in rows)) if rows else len(headers)

    for r, row in enumerate(matrix, start=start_row + 1):
        for c in range(ncol):
            cell = ws.cell(row=r, column=c + 1, value=row[c] if c < len(row) else None)
            cell.alignment = Alignment(wrap_text=True, vertical="center")
            if r == start_row + 1:
                cell.font = Font(bold=True)
            if r > start_row + 1 and str(c) in formats:
                cell.number_format = formats[str(c)]
            if r > start_row + 1:
                row_fmt = row_formats.get(str(r - start_row - 2), {})
                if str(c) in row_fmt:
                    cell.number_format = row_fmt[str(c)]

    for col in range(ncol):
        letter = get_column_letter(col + 1)
        samples = [str(row[col]) if col < len(row) else "" for row in matrix[:81]]
        width = min(58, max(12, *(min(len(value) + 2, 56) for value in samples)))
        ws.column_dimensions[letter].width = width

    if start_row == 0:
        ws.freeze_panes = "A2"
    return start_row + len(matrix) + 1


def write_note(ws, row, text, italic=True):
    cell = ws.cell(row=row + 1, column=1, value=text or "")
    cell.font = Font(italic=italic, size=10)
    cell.alignment = Alignment(wrap_text=not italic)
    return row + 2


def build_sheet(wb, spec):
    ws = wb.create_sheet(spec["name"])
    ws.sheet_view.showGridLines = False
    next_row = write_matrix(
        ws, 0, spec["headers"], spec["rows"],
        spec.get("formats", {}), spec.get("rowFormats", {}),
    )
    next_row = write_note(ws, next_row, spec.get("note", ""))
    for section in spec.get("sections", []):
        title_cell = ws.cell(row=next_row + 1, column=1, value=section["title"])
        title_cell.font = Font(bold=True)
        next_row += 1
        next_row = write_matrix(
            ws, next_row, section["headers"], section["rows"],
            section.get("formats", {}), section.get("rowFormats", {}),
        )
        if section.get("note"):
            next_row = write_note(ws, next_row, section["note"], italic=False)
            next_row += 1


def main():
    payload = json.loads((SCRIPT_DIR / "tabelas_payload.json").read_text(encoding="utf-8"))
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    for book_spec in payload["workbooks"]:
        wb = Workbook()
        wb.remove(wb.active)
        for spec in book_spec["sheets"]:
            build_sheet(wb, spec)
        path = OUTPUT_DIR / book_spec["filename"]
        wb.save(path)
        print(f"{path.name}: {len(book_spec['sheets'])} abas exportadas.")


if __name__ == "__main__":
    main()
