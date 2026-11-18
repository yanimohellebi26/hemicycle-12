"""Ralliement selon la ressemblance, dans les passes du pilote « société ».

Pour chaque citoyen et chaque personne qu'il lit, en désaccord avec lui au tour 0 : se
rallie-t-il au vote initial de l'autre au dernier tour ? On sépare trois cas :
- ``proche`` : même foyer ;
- ``inconnu semblable`` : autre foyer, même statut de logement, même tranche d'âge et même
  diplôme (le lecteur ne voit jamais ce profil, seulement le message) ;
- ``inconnu différent`` : tous les autres.

    python -m scripts.similarity_rallies runs/pilote_societe/20261118_121511 ...
"""

from __future__ import annotations

import argparse
import csv
import json
from collections import defaultdict
from pathlib import Path

KINDS = ("proche", "inconnu semblable", "inconnu différent")


def similar(a: dict, b: dict) -> bool:
    return all(a[k] == b[k] for k in ("statut_logement", "tranche_age", "diplome"))


def rallies(pass_dir: Path) -> dict[str, dict[str, tuple[int, int]]]:
    """{run_id: {cas: (ralliés, désaccords)}}."""
    cit = {c["agent_id"]: c for c in json.loads((pass_dir / "citoyens.json").read_text())}
    nets = json.loads((pass_dir / "reseaux.json").read_text())["reseaux"]
    votes: dict[str, dict[int, dict[int, str]]] = defaultdict(lambda: defaultdict(dict))
    with (pass_dir / "reponses.csv").open(newline="") as f:
        for r in csv.DictReader(f):
            if r["statut"] == "ok":
                votes[r["run_id"]][int(r["agent_id"])][int(r["tour"])] = r["vote"]
    out: dict[str, dict[str, tuple[int, int]]] = {}
    for run, vs in sorted(votes.items()):
        last = max(t for v in vs.values() for t in v)
        counts = {k: [0, 0] for k in KINDS}
        for a, info in nets[run.split("__")[1]].items():
            va = vs.get(int(a), {})
            if 0 not in va or last not in va:
                continue
            for b in info["lus"]:
                vb = vs.get(b, {})
                if 0 not in vb or vb[0] == va[0]:
                    continue
                ca, cb = cit[int(a)], cit[b]
                kind = (
                    "proche" if ca["menage_id"] == cb["menage_id"]
                    else "inconnu semblable" if similar(ca, cb) else "inconnu différent"
                )  # fmt: skip
                counts[kind][1] += 1
                counts[kind][0] += va[last] == vb[0]
        out[run] = {k: (n, d) for k, (n, d) in counts.items() if d}
    return out


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("passes", nargs="+", type=Path)
    args = ap.parse_args()
    for p in args.passes:
        for run, c in rallies(p).items():
            cells = "  ".join(f"{k} {n}/{d} = {100 * n / d:.0f} %" for k, (n, d) in c.items())
            print(f"{p.name} {run:34s} {cells}")


if __name__ == "__main__":
    main()
