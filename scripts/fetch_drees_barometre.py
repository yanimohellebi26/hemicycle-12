"""Télécharge une vague du Baromètre d'opinion de la DREES (microdonnées, licence ouverte).

Source : portail open data de la DREES, jeu « 431_le-barometre-d-opinion », Licence
Ouverte 2.0 (Etalab). Aucun compte n'est nécessaire. Écrit dans un dossier neuf
``data/externes/drees_barometre/<année>/`` (hors git) :
- les fichiers diffusés : réponses individuelles (.csv), dictionnaires (.xlsx),
  questionnaire et notice (.pdf) ;
- ``codebook.json`` : variables, libellés, diffusion et modalités ;
- ``manifest.json`` : source, licence, date, empreintes SHA-256, nombre de répondants.

    python -m scripts.fetch_drees_barometre --annee 2025
"""

from __future__ import annotations

import argparse
import hashlib
import json
import urllib.error
import urllib.request
from datetime import UTC, datetime
from pathlib import Path

from src.population.drees import build_codebook, read_respondents

ROOT = Path(__file__).resolve().parents[1]
DATASET = "431_le-barometre-d-opinion"
PORTAL = "https://data.drees.solidarites-sante.gouv.fr/api/v2/catalog/datasets"
LICENCE = "Licence Ouverte v2.0 (Etalab)"


def attachments(year: int) -> dict[str, str]:
    """Nom de fichier local -> identifiant de la pièce jointe sur le portail."""
    return {
        f"barometre{year}_reponses.csv": f"barometre{year}_diff_csv",
        f"dico_variable{year}.xlsx": f"dico_variable{year}_vf_xlsx",
        f"dico_libelle{year}.xlsx": f"dico_libelle{year}_vf_xlsx",
        f"questionnaire{year}.pdf": f"barometre{year}_questionnaire_vf_pdf",
        f"read_me{year}.pdf": f"read_me{year}_pdf",
    }


def fetch(year: int, out: Path) -> dict:
    out.mkdir(parents=True, exist_ok=False)
    files = {}
    optional = {f"note_methodologique{year}.pdf": f"{year}_barometre_drees_note_methodologique_pdf"}
    for name, attachment in (attachments(year) | optional).items():
        url = f"{PORTAL}/{DATASET}/attachments/{attachment}"
        try:
            with urllib.request.urlopen(url, timeout=120) as r:
                data = r.read()
        except urllib.error.HTTPError as e:
            if name in optional and e.code == 404:
                print(f"  {name} : absent du portail, ignoré")
                continue
            raise
        (out / name).write_bytes(data)
        files[name] = {"url": url, "octets": len(data), "sha256": hashlib.sha256(data).hexdigest()}
        print(f"  {name} : {len(data):,} octets".replace(",", " "))
    codebook = build_codebook(out / f"dico_variable{year}.xlsx", out / f"dico_libelle{year}.xlsx")
    (out / "codebook.json").write_text(json.dumps(codebook, ensure_ascii=False, indent=1), "utf-8")
    respondents = read_respondents(out / f"barometre{year}_reponses.csv")
    manifest = {
        "source": f"DREES, Baromètre d'opinion {year}", "jeu": DATASET, "licence": LICENCE,
        "telecharge_le": datetime.now(UTC).isoformat(timespec="seconds"),
        "repondants": len(respondents), "variables_diffusees": len(respondents[0]) if respondents else 0,
        "fichiers": files,
    }  # fmt: skip
    (out / "manifest.json").write_text(json.dumps(manifest, ensure_ascii=False, indent=1), "utf-8")
    return manifest


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--annee", type=int, default=2025)
    ap.add_argument("--sortie", type=Path, default=ROOT / "data" / "externes" / "drees_barometre")
    args = ap.parse_args()
    out = args.sortie / str(args.annee)
    if out.exists():
        raise SystemExit(f"{out} existe déjà : le supprimer pour retélécharger")
    m = fetch(args.annee, out)
    print(f"{m['repondants']} répondants, {m['variables_diffusees']} variables -> {out}")


if __name__ == "__main__":
    main()
