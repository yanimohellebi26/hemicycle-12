"""Bulle d'opinion, tour par tour, dans les passes du pilote « société ».

Pour chaque run et chaque tour :
- part de « pour » parmi les exprimés ;
- accord avec les personnes lues (même vote, paires où les deux ont répondu) ;
- écart de « pour » entre groupes de citoyens, pour trois découpages : logement
  (propriétaire / autre), âge (18-34 ans / 60 ans et plus), diplôme (supérieur / autres).
Une bulle se lit dans un réseau ``semblables`` comme un accord et des écarts entre groupes
qui montent plus que dans le témoin ``inconnus`` parti du même tour 0.

    python -m scripts.bubble_by_round runs/pilote_societe/20261119_133633 ...
"""

from __future__ import annotations

import argparse
import csv
import json
from collections import defaultdict
from pathlib import Path

SPLITS = {
    "logement": ("statut_logement", "propriétaire", None),
    "âge": ("tranche_age", "60 ans et plus", "18-34 ans"),
    "diplôme": ("diplome", "supérieur", None),
}


def _share(votes: list[str]) -> float | None:
    expressed = [v for v in votes if v in ("pour", "contre")]
    return 100 * sum(v == "pour" for v in expressed) / len(expressed) if expressed else None


def bubble(pass_dir: Path) -> dict[str, list[dict]]:
    """{run_id: [{tour, pour, accord_lus, ecarts: {découpage: points}}]}."""
    cit = {c["agent_id"]: c for c in json.loads((pass_dir / "citoyens.json").read_text())}
    nets = json.loads((pass_dir / "reseaux.json").read_text())["reseaux"]
    votes: dict[str, dict[int, dict[int, str]]] = defaultdict(lambda: defaultdict(dict))
    with (pass_dir / "reponses.csv").open(newline="") as f:
        for r in csv.DictReader(f):
            if r["statut"] == "ok":
                votes[r["run_id"]][int(r["agent_id"])][int(r["tour"])] = r["vote"]
    out: dict[str, list[dict]] = {}
    for run, vs in sorted(votes.items()):
        net = nets[run.split("__")[1]]
        rounds = []
        for t in range(max(t for v in vs.values() for t in v) + 1):
            same = total = 0
            for a, info in net.items():
                for b in info["lus"]:
                    va, vb = vs.get(int(a), {}).get(t), vs.get(b, {}).get(t)
                    if va and vb:
                        total += 1
                        same += va == vb
            gaps = {}
            for name, (field, group_a, group_b) in SPLITS.items():
                a_votes = [vs[i].get(t) for i, c in cit.items() if c[field] == group_a]
                b_votes = [
                    vs[i].get(t) for i, c in cit.items()
                    if (c[field] == group_b if group_b else c[field] != group_a)
                ]  # fmt: skip
                sa, sb = _share(a_votes), _share(b_votes)
                gaps[name] = None if sa is None or sb is None else round(sa - sb, 1)
            rounds.append({
                "tour": t, "pour": _share([v.get(t) for v in vs.values()]),
                "accord_lus": round(100 * same / total, 1) if total else None, "ecarts": gaps,
            })  # fmt: skip
        out[run] = rounds
    return out


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("passes", nargs="+", type=Path)
    args = ap.parse_args()
    for p in args.passes:
        for run, rounds in bubble(p).items():
            print(f"== {p.name} {run}")
            for r in rounds:
                gaps = "  ".join(
                    f"{k} {v:+.0f}" if v is not None else f"{k} —" for k, v in r["ecarts"].items()
                )
                print(f"  T{r['tour']} : pour {r['pour']:.0f} %, accord avec les lus "
                      f"{r['accord_lus']:.0f} % | écarts (points) : {gaps}")  # fmt: skip


if __name__ == "__main__":
    main()
