"""Synthèse de plusieurs passes du pilote « société » sur la même mesure.

python -m scripts.compare_society_pilots runs/pilote_societe/<passe1> runs/pilote_societe/<passe2>

Les passes doivent partager la mesure, les citoyens et les réseaux (un modèle limité en
débit tourne souvent à part). Écrit runs/pilote_societe/synthese_<horodatage>_<mesure>.md
et .json.
"""

from __future__ import annotations

import argparse
import json
from datetime import UTC, datetime
from pathlib import Path

from scripts.run_society_pilot import render_report

SHARED = ("sujet", "n_citoyens", "n_foyers", "voisins", "reseaux", "graine", "tours", "ancrage")


def merge(passes: list[Path]) -> tuple[dict, dict]:
    metas = [json.loads((p / "manifest.json").read_text(encoding="utf-8")) for p in passes]
    for key in SHARED:
        if any(m[key] != metas[0][key] for m in metas):
            raise SystemExit(f"passes non comparables : « {key} » diffère")
    summaries: dict[str, dict] = {}
    for p in passes:
        for model, by_net in json.loads((p / "resume.json").read_text(encoding="utf-8")).items():
            if model in summaries:
                raise SystemExit(f"modèle présent dans deux passes : {model}")
            summaries[model] = by_net
    meta = metas[0] | {
        "date": datetime.now(UTC).isoformat(timespec="seconds"),
        "passes": [p.name for p in passes],
        "cout_total_usd": round(sum(m["cout_total_usd"] for m in metas), 6),
        "appels": sum(m["appels"] for m in metas),
        "indisponibles": {k: v for m in metas for k, v in m["indisponibles"].items()},
        "runs": {k: v for m in metas for k, v in m["runs"].items()},
    }
    return meta, summaries


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("passes", nargs="+", type=Path)
    args = parser.parse_args()
    meta, summaries = merge(args.passes)
    stem = f"synthese_{datetime.now(UTC).strftime('%Y%m%d_%H%M%S')}_{meta['sujet']}"
    out = args.passes[0].parent
    report = render_report(meta, summaries) + "\nPasses : " + ", ".join(meta["passes"]) + "\n"
    (out / f"{stem}.md").write_text(report, encoding="utf-8")
    (out / f"{stem}.json").write_text(
        json.dumps({"meta": meta, "resume": summaries}, ensure_ascii=False, indent=1, default=str),
        encoding="utf-8",
    )
    print(f"Synthèse -> {out / (stem + '.md')}")


if __name__ == "__main__":
    main()
