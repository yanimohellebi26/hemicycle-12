"""Construit une population de citoyens à partir de ménages réels du recensement INSEE 2022.

Run: python -m scripts.build_population --menages 2000 --graine 42
     python -m scripts.build_population --menages 500 --departement 59 --departement 62

Prérequis : RP2022_indcvi.zip et varmod_indcvi_2022.csv dans data/insee/rp2022/
(https://www.insee.fr/fr/statistiques/8647104).
Sorties dans data/population/<nom>/ :
- citoyens.jsonl : profils ;
- menages.jsonl : ménages ;
- exemples.md : quelques profils mis en texte ;
- manifest.json : traçabilité et comparaison avec le recensement.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import subprocess
import time
from datetime import UTC, datetime
from pathlib import Path

from src.population.census import (
    CENSUS_URL,
    CENSUS_ZIP,
    CODEBOOK,
    MARGINAL_VARS,
    ROOT,
    load_codebook,
    sample_households,
)
from src.population.profiles import A_APPARIER, build_citizens, compare_marginals
from src.population.render import render_fiche, render_recit


def _sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as fh:
        for block in iter(lambda: fh.read(1 << 20), b""):
            digest.update(block)
    return digest.hexdigest()


def _git_commit() -> str | None:
    try:
        out = subprocess.run(
            ["git", "rev-parse", "HEAD"], cwd=ROOT, capture_output=True, text=True, check=True
        )
    except (OSError, subprocess.CalledProcessError):
        return None
    return out.stdout.strip()


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--menages", type=int, default=2000, help="nombre de ménages à tirer")
    parser.add_argument("--graine", type=int, default=42)
    parser.add_argument(
        "--departement", action="append", default=[], help="code DEPT (ex. 59) ; répétable"
    )
    parser.add_argument("--nom", default=None, help="nom du dossier de sortie")
    parser.add_argument("--zip", type=Path, default=CENSUS_ZIP)
    parser.add_argument("--codebook", type=Path, default=CODEBOOK)
    args = parser.parse_args()

    started = time.monotonic()
    deps = frozenset(args.departement) or None
    sample = sample_households(args.menages, seed=args.graine, zip_path=args.zip, departements=deps)
    var_labels, modalities = load_codebook(args.codebook)
    citizens = build_citizens(sample.households, modalities, var_labels)
    by_id = {c.citizen_id: c for c in citizens}

    zone = "-".join(sorted(args.departement)) if args.departement else "france"
    out = ROOT / "data" / "population" / (args.nom or f"{zone}_{args.menages}m_g{args.graine}")
    out.mkdir(parents=True, exist_ok=True)
    with (out / "citoyens.jsonl").open("w", encoding="utf-8") as fh:
        for c in citizens:
            fh.write(c.model_dump_json() + "\n")
    by_household: dict[str, list] = {}
    for c in citizens:
        by_household.setdefault(c.menage_id, []).append(c)
    with (out / "menages.jsonl").open("w", encoding="utf-8") as fh:
        for h, members in enumerate(sample.households, start=1):
            mid = f"M{h:05d}"  # même numérotation que build_citizens
            people = by_household[mid]
            record = {
                "menage_id": mid,
                "canton_ou_ville": modalities["CANTVILLE"].get(members[0]["CANTVILLE"]),
                "departement": modalities["DEPT"].get(members[0]["DEPT"]),
                "region": modalities["REGION"].get(members[0]["REGION"]),
                "membres": [c.citizen_id for c in people],
                "electeurs": sum(c.electeur for c in people),
                "poids": float(members[0]["IPONDI"]),
            }
            fh.write(json.dumps(record, ensure_ascii=False) + "\n")

    examples = ["# Exemples de profils (mise en texte sans LLM)\n"]
    for members_id in sorted(by_household)[:5]:
        examples.append(f"\n## Ménage {members_id}\n")
        for c in (c for c in by_household[members_id] if c.electeur):
            examples.append(f"\n### {c.citizen_id} — fiche\n\n```\n{render_fiche(c, by_id)}\n```\n")
            examples.append(f"\n### {c.citizen_id} — récit\n\n> {render_recit(c, by_id)}\n")
    (out / "exemples.md").write_text("".join(examples), encoding="utf-8")

    voters = [c for c in citizens if c.electeur]
    manifest = {
        "genere_le": datetime.now(UTC).isoformat(timespec="seconds"),
        "source": {
            "fichier": str(args.zip.relative_to(ROOT))
            if args.zip.is_relative_to(ROOT)
            else str(args.zip),
            "sha256": _sha256(args.zip),
            "page": CENSUS_URL,
            "description": "INSEE, recensement 2022, individus localisés au canton-ou-ville",
        },
        "code_commit": _git_commit(),
        "parametres": {
            "menages": args.menages,
            "graine": args.graine,
            "departements": sorted(args.departement),
        },
        "champ": "personnes vivant en logement ordinaire (hors maisons de retraite, foyers, prisons...)",
        "effectifs": {
            "menages": len(sample.households),
            "personnes": len(citizens),
            "electeurs_potentiels": len(voters),
            "menages_du_champ_dans_le_recensement": sample.households_in_scope,
            "personnes_du_champ_dans_le_recensement": sample.persons_in_scope,
            "population_ponderee": round(sample.weighted_population),
            "electeurs_potentiels_ponderes": round(sample.weighted_voters),
        },
        "ecart_au_recensement_variation_totale": compare_marginals(citizens, sample),
        "variables_comparees": list(MARGINAL_VARS),
        "a_apparier": list(A_APPARIER),
        "duree_secondes": round(time.monotonic() - started, 1),
    }
    (out / "manifest.json").write_text(
        json.dumps(manifest, ensure_ascii=False, indent=1), encoding="utf-8"
    )
    print(
        f"{len(sample.households)} ménages, {len(citizens)} personnes, {len(voters)} électeurs -> {out}"
    )
    worst = max(
        manifest["ecart_au_recensement_variation_totale"].items(), key=lambda kv: kv[1]["electeurs"]
    )
    print(f"écart maximal au recensement (électeurs) : {worst[0]} = {worst[1]['electeurs']}")


if __name__ == "__main__":
    main()
