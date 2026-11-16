"""Synthèse de plusieurs passes du pilote « exposition » (un modèle limité en débit tourne à part).

python -m scripts.compare_exposure_pilots runs/pilote_exposition/<passe1> runs/pilote_exposition/<passe2>

Les passes doivent partager la mesure, les citoyens, les conditions et les articles. Écrit
runs/pilote_exposition/synthese_<horodatage>_<mesure>.md et .json.
"""

from __future__ import annotations

import argparse
import json
from datetime import UTC, datetime
from pathlib import Path

from scripts.run_exposure_pilot import render_report

SHARED = (
    "sujet", "n_citoyens", "n_foyers", "graine", "conditions", "articles", "ancrage",
    "temperature", "prompt_sha256",
)  # fmt: skip


def merge(passes: list[Path]) -> tuple[dict, dict]:
    metas = [json.loads((p / "manifest.json").read_text(encoding="utf-8")) for p in passes]
    for key in SHARED:
        if any(m[key] != metas[0][key] for m in metas):
            raise SystemExit(f"passes non comparables : « {key} » diffère")
    summaries: dict[str, dict] = {}
    for p in passes:
        for model, by_cond in json.loads((p / "resume.json").read_text(encoding="utf-8")).items():
            if model in summaries:
                raise SystemExit(f"modèle présent dans deux passes : {model}")
            summaries[model] = by_cond
    meta = metas[0] | {
        "date": datetime.now(UTC).isoformat(timespec="seconds"),
        "passes": [p.name for p in passes],
        "reference": sorted({r for m in metas for r in m["reference"]}),
        "indisponibles": {k: v for m in metas for k, v in m["indisponibles"].items()},
        "runs": {k: v for m in metas for k, v in m["runs"].items()},
        "cout_total_usd": round(sum(m["cout_total_usd"] for m in metas), 6),
        "appels": sum(m["appels"] for m in metas),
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
        json.dumps({"meta": meta, "resume": summaries}, ensure_ascii=False, indent=1),
        encoding="utf-8",
    )
    print(f"Synthèse -> {out / (stem + '.md')}")


if __name__ == "__main__":
    main()
