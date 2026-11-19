"""Baromètre d'opinion de la DREES : microdonnées et dictionnaire des variables.

Enquête annuelle en face à face auprès d'au moins 3 000 personnes représentatives de la
France métropolitaine (méthode des quotas), diffusée en Licence Ouverte 2.0 sur le
portail open data de la DREES. Sert de référence humaine individuelle pour l'audit de
validité des citoyens simulés (BILAN_ET_ORIENTATIONS.md, orientation A).

Les dictionnaires sont des .xlsx, lus ici sans dépendance (archive zip + XML). Codes de
non-réponse : ``999999999`` (NSP) ; d'autres codes hors échelle sont décrits dans les
modalités (par exemple SDPOL 13 : « ne se classe pas sur cette échelle »).
"""

from __future__ import annotations

import csv
import re
import zipfile
from pathlib import Path
from xml.etree import ElementTree as ET

NSP = "999999999"
_NS = "{http://schemas.openxmlformats.org/spreadsheetml/2006/main}"


def _column(ref: str) -> int:
    n = 0
    for ch in re.match(r"[A-Z]+", ref).group():
        n = n * 26 + ord(ch) - 64
    return n - 1


def xlsx_rows(path: Path) -> list[list[str]]:
    """Lignes de la première feuille d'un .xlsx, en texte (cellules vides comprises)."""
    with zipfile.ZipFile(path) as z:
        shared: list[str] = []
        if "xl/sharedStrings.xml" in z.namelist():
            for si in ET.fromstring(z.read("xl/sharedStrings.xml")).iter(f"{_NS}si"):
                shared.append("".join(t.text or "" for t in si.iter(f"{_NS}t")))
        sheet = ET.fromstring(z.read("xl/worksheets/sheet1.xml"))
    rows = []
    for row in sheet.iter(f"{_NS}row"):
        cells: dict[int, str] = {}
        for c in row.iter(f"{_NS}c"):
            kind, value = c.get("t"), c.find(f"{_NS}v")
            if kind == "inlineStr":
                text = "".join(t.text or "" for t in c.iter(f"{_NS}t"))
            elif value is None:
                text = ""
            else:
                text = shared[int(value.text)] if kind == "s" else value.text or ""
            cells[_column(c.get("r"))] = text.strip()
        if cells:
            rows.append([cells.get(i, "") for i in range(max(cells) + 1)])
    return rows


def build_codebook(variables_xlsx: Path, labels_xlsx: Path) -> dict[str, dict]:
    """``{variable: {"libelle", "diffusee", "modalites": {code: libellé}}}``.

    Variables en minuscules, comme dans le fichier de réponses. Une variable « Non
    Diffusée » figure au dictionnaire mais pas dans les réponses.
    """
    book: dict[str, dict] = {}
    for row in xlsx_rows(variables_xlsx)[1:]:
        if not row or not row[0]:
            continue
        diffusion = row[2] if len(row) > 2 else ""
        book[row[0].lower()] = {
            "libelle": row[1] if len(row) > 1 else "",
            "diffusee": diffusion.lower() != "non diffusée",
            "modalites": {},
        }
    for row in xlsx_rows(labels_xlsx)[1:]:
        if len(row) < 3 or not row[0]:
            continue
        var = row[0].lower()
        code = row[1][:-2] if row[1].endswith(".0") else row[1]
        book.setdefault(var, {"libelle": "", "diffusee": True, "modalites": {}})
        book[var]["modalites"][code] = row[2]
    return book


def read_respondents(csv_path: Path) -> list[dict[str, str]]:
    """Réponses individuelles (séparateur ``;``, en-tête en minuscules)."""
    with csv_path.open(encoding="utf-8-sig", newline="") as f:
        return [{k.strip().lower(): (v or "").strip() for k, v in r.items()}
                for r in csv.DictReader(f, delimiter=";")]  # fmt: skip
