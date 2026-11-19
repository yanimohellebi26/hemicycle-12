"""Exporte les votes du pilote « société » pour l'onglet Résultats du tableau de bord.

Le dossier ``runs/`` n'est pas versionné : ce script écrit dans
``frontend/resultats_societe.json`` la partie utile à la figure des foyers (vote de
chaque citoyen à chaque tour, foyers, paires), pour que la page fonctionne sans les
passes. Seules les passes faites sur les mêmes citoyens (même graine) sont réunies ; un
deuxième tirage du même run est rangé sous « <run>#2 ».

    python -m scripts.export_results_page runs/pilote_societe/20261114_180122 ...
"""

from __future__ import annotations

import argparse
import csv
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "frontend" / "resultats_societe.json"
DEFAULT_PASSES = (
    "20261114_180122", "20261114_180139", "20261117_185159", "20261117_185203",
    "20261118_121511", "20261118_125523", "20261118_130958",
    "20261118_161508", "20261118_161334",  # deuxièmes tirages : Gemini 3.1 Pro, mistral-large
    "20261118_220206",  # gemini-3.5-flash en effort « low »
    "20261119_130604",  # gemini-3.5-flash en effort « medium »
    "20261119_130843",  # Gemini 3.1 Pro, réseau « semblables »
    "20261119_133633",  # Gemini 3.1 Pro, « semblables », deuxième tirage sur 5 tours
)  # fmt: skip
VOTE_CODE = {"pour": "P", "contre": "C", "abstention": "A"}


def export(passes: list[Path]) -> dict:
    citizens: list[dict] | None = None
    pairs: list[dict] | None = None
    runs: dict[str, dict] = {}
    for p in passes:
        cit = json.loads((p / "citoyens.json").read_text())
        ids = [c["citoyen_id"] for c in cit]
        if citizens is None:
            citizens = [
                {"id": c["agent_id"], "foyer": c["menage_id"], "repere": c["repere"],
                 "age": c["tranche_age"], "logement": c["statut_logement"]}
                for c in cit
            ]  # fmt: skip
            pairs = json.loads((p / "reseaux.json").read_text())["paires_foyer"]
            ref_ids = ids
        elif ids != ref_ids:
            raise SystemExit(f"{p} : citoyens différents des autres passes")
        manifest = json.loads((p / "manifest.json").read_text())
        n_tours = manifest["tours"]
        with (p / "reponses.csv").open(newline="") as f:
            rows = list(csv.DictReader(f))
        # Un deuxième tirage du même modèle et du même réseau devient « <run>#2 ».
        keys: dict[str, str] = {}
        for run_id in dict.fromkeys(r["run_id"] for r in rows):
            n = 1
            while (key := run_id if n == 1 else f"{run_id}#{n}") in runs:
                n += 1
            keys[run_id] = key
        for row in rows:
            run = runs.setdefault(keys[row["run_id"]], {
                "passe": p.name, "modele": row["modele"], "reseau": row["reseau"], "votes": {},
            })  # fmt: skip
            votes = run["votes"].setdefault(row["agent_id"], ["-"] * n_tours)
            if row["statut"] == "ok":
                votes[int(row["tour"])] = VOTE_CODE[row["vote"]]
    for run in runs.values():
        run["votes"] = {k: "".join(v) for k, v in run["votes"].items()}
    return {"citoyens": citizens, "paires": pairs, "runs": runs}


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("passes", nargs="*", type=Path)
    args = ap.parse_args()
    passes = args.passes or [ROOT / "runs" / "pilote_societe" / n for n in DEFAULT_PASSES]
    data = export(passes)
    OUT.write_text(json.dumps(data, ensure_ascii=False, separators=(",", ":")))
    print(f"{len(data['runs'])} runs, {len(data['citoyens'])} citoyens -> {OUT.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
