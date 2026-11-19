"""DREES barometer: dependency-free xlsx reading, codebook and respondents file."""

from __future__ import annotations

import zipfile

from src.population.drees import NSP, build_codebook, read_respondents, xlsx_rows

_MAIN = "http://schemas.openxmlformats.org/spreadsheetml/2006/main"


def write_xlsx(path, rows):
    """Minimal .xlsx: every cell stored as a shared string."""
    strings: list[str] = []
    sheet_rows = []
    for i, row in enumerate(rows, start=1):
        cells = []
        for j, value in enumerate(row):
            if value is None:
                continue
            strings.append(value)
            cells.append(f'<c r="{chr(65 + j)}{i}" t="s"><v>{len(strings) - 1}</v></c>')
        sheet_rows.append(f'<row r="{i}">{"".join(cells)}</row>')
    sst = "".join(f"<si><t>{s}</t></si>" for s in strings)
    with zipfile.ZipFile(path, "w") as z:
        z.writestr("xl/sharedStrings.xml", f'<sst xmlns="{_MAIN}">{sst}</sst>')
        z.writestr(
            "xl/worksheets/sheet1.xml",
            f'<worksheet xmlns="{_MAIN}"><sheetData>{"".join(sheet_rows)}</sheetData></worksheet>',
        )


def test_xlsx_rows_keep_empty_cells_in_place(tmp_path):
    write_xlsx(tmp_path / "a.xlsx", [["A", "B", "C"], ["x", None, "z"]])
    assert xlsx_rows(tmp_path / "a.xlsx") == [["A", "B", "C"], ["x", "", "z"]]


def test_codebook_joins_labels_diffusion_and_modalities(tmp_path):
    write_xlsx(tmp_path / "v.xlsx", [
        ["Variable", "Libellé", "Diffusion"],
        ["sdpol", "SDPOL. Échelle gauche-droite"],
        ["sdcp", "SDCP. Commune", "Non Diffusée"],
    ])  # fmt: skip
    write_xlsx(tmp_path / "l.xlsx", [
        ["Variable", "Code", "Libellé actuel"],
        ["SDPOL", "1", "0"], ["SDPOL", "6", "5 centre"], ["SDPOL", NSP, "(NSP)"],
    ])  # fmt: skip
    book = build_codebook(tmp_path / "v.xlsx", tmp_path / "l.xlsx")
    assert book["sdpol"]["diffusee"] and not book["sdcp"]["diffusee"]
    assert book["sdpol"]["modalites"] == {"1": "0", "6": "5 centre", NSP: "(NSP)"}


def test_respondents_read_semicolons_bom_and_lowercase_headers(tmp_path):
    (tmp_path / "r.csv").write_bytes("﻿IDENT;SDPOL;poids\r\n7;6;1,02\r\n".encode())
    assert read_respondents(tmp_path / "r.csv") == [{"ident": "7", "sdpol": "6", "poids": "1,02"}]
