"""Répétition d'une même séance : ce que la synthèse compte et ce qu'elle écarte."""

import json
from pathlib import Path

import pytest
from scripts.repeat_session import collect, compare

DOCS = Path(__file__).resolve().parents[1] / "docs"


def _session(votes: list[str | None], *, fallback: bool = False, config: str = "A") -> dict:
    """Une séance d'un tour ; ``None`` : réponse manquante."""
    responses = [
        {"agent_id": i, "vote": v, "conviction_score": 7,
         "served": {"model": "m", "cost_usd": 0.01, "used_fallback": fallback and i == 1}}
        for i, v in enumerate(votes, 1) if v
    ]  # fmt: skip
    failures = [{"agent_id": i} for i, v in enumerate(votes, 1) if not v]
    return {
        "configuration": config, "enregistre_le": "2026-12-25T00:00:00+00:00", "duree_s": 1.0,
        "messages": [
            {"type": "round", "round": {"round_num": 0, "responses": responses, "failures": failures}},
            {"type": "complete"},
        ],
    }  # fmt: skip


def _write(folder: Path, **sessions: dict) -> Path:
    folder.mkdir()
    for name, session in sessions.items():
        (folder / f"{name}.json").write_text(json.dumps(session))
    return folder


def test_same_total_can_hide_moving_votes(tmp_path):
    folder = _write(tmp_path / "essai", a=_session(["pour", "contre"]), b=_session(["contre", "pour"]))
    last = collect(folder)["configurations"]["A"]["dernier_tour"]
    assert last["scrutins"][0] == last["scrutins"][1] == {"pour": 1, "contre": 1, "abstention": 0}
    assert last["accord_moyen"] == 0.0
    assert last["commissaires_instables"] == ["1", "2"]


def test_missing_answer_is_neither_agreement_nor_change(tmp_path):
    folder = _write(tmp_path / "essai", a=_session(["pour", None]), b=_session(["pour", "contre"]))
    data = collect(folder)
    last = data["configurations"]["A"]["dernier_tour"]
    assert last["accord_par_paire"] == [[1, 1]]
    assert last["commissaires_instables"] == []
    assert data["seances"][0]["manquantes"] == [[0, 2]]


def test_session_with_fallback_is_reported_but_not_compared(tmp_path):
    folder = _write(tmp_path / "essai", a=_session(["pour"]), b=_session(["contre"], fallback=True))
    data = collect(folder)
    assert data["ecartees_pour_repli"] == ["b"]
    assert data["configurations"]["A"]["seances"] == 1
    assert data["configurations"]["A"]["dernier_tour"]["accord_moyen"] is None
    assert data["cout_total_usd"] == 0.02  # la dépense compte quand même


def test_empty_folder_is_refused(tmp_path):
    (tmp_path / "essai").mkdir()
    with pytest.raises(SystemExit, match="aucune séance"):
        collect(tmp_path / "essai")


def test_published_summary_matches_the_code():
    data = json.loads((DOCS / "variabilite_L1.json").read_text())
    for name, published in data["configurations"].items():
        kept = [s for s in data["seances"] if s["configuration"] == name and not s["replis"]]
        assert len(kept) == 3
        assert json.loads(json.dumps(compare(kept))) == published
