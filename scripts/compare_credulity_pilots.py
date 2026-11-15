"""Synthèse de plusieurs passes du test de crédulité (un modèle limité en débit tourne à part).

python -m scripts.compare_credulity_pilots runs/pilote_credulite/<passe1> runs/pilote_credulite/<passe2>

Les passes doivent partager le jeu d'énoncés, les sources et le prompt. Elles peuvent porter
sur des profils différents (un profil témoin ajouté après coup), mais un même modèle ne
joue pas deux fois le même profil. Écrit runs/pilote_credulite/synthese_<horodatage>.md
et .json.
"""

from __future__ import annotations

import argparse
import json
from datetime import UTC, datetime
from pathlib import Path

from scripts.run_credulity_pilot import read_rows, render_report
from src.analytics.credulity import summarize

SHARED = ("jeu_sha256", "n_enonces", "sources", "prompt_sha256", "temperature")


def merge(passes: list[Path]) -> tuple[dict, dict, list[dict]]:
    metas = [json.loads((p / "manifest.json").read_text(encoding="utf-8")) for p in passes]
    for key in SHARED:
        if any(m[key] != metas[0][key] for m in metas):
            raise SystemExit(f"passes non comparables : « {key} » diffère")
    played = [(slug, persona) for m in metas for slug in m["modeles"] for persona in m["personas"]]
    if len(set(played)) != len(played):
        raise SystemExit("un modèle joue deux fois le même profil dans ces passes")
    rows = [r for p in passes for r in read_rows(p / "reponses.jsonl")]
    meta = metas[0] | {
        "date": datetime.now(UTC).isoformat(timespec="seconds"),
        "passes": [p.name for p in passes],
        "modeles": {k: v for m in metas for k, v in m["modeles"].items()},
        "personas": list(dict.fromkeys(p for m in metas for p in m["personas"])),
        "indisponibles": {k: v for m in metas for k, v in m["indisponibles"].items()},
        "usage": {k: v for m in metas for k, v in m["usage"].items()},
        "reponses": len(rows),
        "echecs": sum(m["echecs"] for m in metas),
        "cout_total_usd": round(sum(m["cout_total_usd"] for m in metas), 6),
        "appels": sum(m["appels"] for m in metas),
    }
    return meta, summarize(rows, seed=meta["graine"]), rows


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("passes", nargs="+", type=Path)
    args = parser.parse_args()
    meta, summary, _ = merge(args.passes)
    stem = f"synthese_{datetime.now(UTC).strftime('%Y%m%d_%H%M%S')}"
    out = args.passes[0].parent
    report = render_report(meta, summary) + "\nPasses : " + ", ".join(meta["passes"]) + "\n"
    (out / f"{stem}.md").write_text(report, encoding="utf-8")
    (out / f"{stem}.json").write_text(
        json.dumps({"meta": meta, "resume": summary}, ensure_ascii=False, indent=1),
        encoding="utf-8",
    )
    print(f"Synthèse -> {out / (stem + '.md')}")


if __name__ == "__main__":
    main()
