"""Offline tests: citizens -> agents, citizen prompt frame, and the multi-model pilot."""

from __future__ import annotations

import json

import pytest
from scripts.pilot_population import OfflineRouter
from scripts.run_citizen_pilot import TrackingRouter, parse_args, run_pilot
from src.agents.prompt_builder import build_user_prompt
from src.models.debate import DebateConfig, DebateState
from src.population.agents import (
    PanelModel,
    balanced_assignment,
    citizen_agents,
    select_voters,
)
from src.population.profiles import Citizen

PANEL = [
    PanelModel(model="openai/gpt-5-mini", provider="openai", origine="US", max_tokens=2500),
    PanelModel(model="mistral/mistral-large-latest", provider="mistral", origine="FR"),
]


def citizen(
    i: int, *, age: int = 40, voter: bool = True, household: str | None = None, dipl: str = "16"
) -> Citizen:
    return Citizen(
        citizen_id=f"M{i:05d}-01",
        menage_id=household or f"M{i:05d}",
        age=age,
        electeur=voter,
        poids=1.0,
        attributs={"territoire": {"Département du lieu de résidence": "Nord (59)"}},
        codes={"SEXE": "2" if i % 2 else "1", "AGEREV": f"{age:03d}", "INATC": "1",
               "TACT": "11", "DIPL": dipl, "STOCD": "10"},
    )  # fmt: skip


def test_select_voters_respects_quotas():
    pop = [citizen(i, dipl="16") for i in range(1, 9)]  # 25 % de diplômés du supérieur
    pop += [citizen(i, dipl="13") for i in range(9, 33)]  # 75 % CAP, BEP ou bac
    chosen = select_voters(pop, 8, seed=11)
    assert sorted(c.codes["DIPL"] for c in chosen) == ["13"] * 6 + ["16"] * 2


def test_select_voters_one_per_household_and_reproducible():
    pop = [citizen(i) for i in range(1, 11)] + [citizen(99, household="M00001", age=30)]
    pop.append(citizen(50, voter=False))
    first = select_voters(pop, 5, seed=3)
    assert [c.citizen_id for c in first] == [c.citizen_id for c in select_voters(pop, 5, seed=3)]
    assert len({c.menage_id for c in first}) == 5 and all(c.electeur for c in first)
    with pytest.raises(ValueError):
        select_voters(pop, 50, seed=3)


def test_citizen_agents_carry_profile_and_no_fallback():
    pop = [citizen(i) for i in range(1, 5)]
    by_id = {c.citizen_id: c for c in pop}
    agents = citizen_agents(pop, by_id, balanced_assignment(4, PANEL, seed=1))
    assert [a.agent_id for a in agents] == [1, 2, 3, 4]
    assert all(a.fallback_model is None for a in agents)
    assert {a.model for a in agents} == {p.model for p in PANEL}
    assert "Tu incarnes la personne" in agents[0].system_prompt
    assert "J'ai 40 ans" in agents[0].system_prompt
    assert agents[0].archetype.endswith("40 ans, Nord")
    with pytest.raises(ValueError):
        citizen_agents(pop, by_id, PANEL[:1])


def test_citizen_frame_prompt():
    pop = [citizen(1)]
    agent = citizen_agents(pop, {c.citizen_id: c for c in pop}, [PANEL[1]])[0]
    config = DebateConfig(topic_id="L1", question="Retraite a 60 ans ?", frame="panel_citoyen")
    prompt = build_user_prompt(agent, config.question, DebateState(debate_id="t", config=config), 0)
    assert "SOUMISE A REFERENDUM" in prompt and "participant #1" in prompt
    assert "commissaire" not in prompt.lower()
    default = DebateConfig(topic_id="L1", question="Retraite a 60 ans ?")
    legacy = build_user_prompt(
        agent, default.question, DebateState(debate_id="t", config=default), 0
    )
    assert "Commission Speciale" in legacy


async def test_offline_pilot_end_to_end(tmp_path):
    pop_dir = tmp_path / "pop"
    pop_dir.mkdir()
    pop = [citizen(i, age=20 + 3 * i) for i in range(1, 13)]
    (pop_dir / "citoyens.jsonl").write_text(
        "\n".join(c.model_dump_json() for c in pop) + "\n", encoding="utf-8"
    )
    (pop_dir / "manifest.json").write_text("{}", encoding="utf-8")
    args = parse_args([
        "--population", str(pop_dir), "--citoyens", "6", "--tours", "2",
        "--hors-ligne", "--sortie", str(tmp_path / "out"),
    ])  # fmt: skip
    router = TrackingRouter(OfflineRouter(seed=1, max_calls=10_000))
    out = await run_pilot(args, router=router)
    for name in ("manifest.json", "citoyens.json", "reponses.csv", "resume.json", "rapport.md"):
        assert (out / name).exists(), name
    resume = json.loads((out / "resume.json").read_text(encoding="utf-8"))
    assert "mixte" in resume["runs"]
    assert all(s["citoyens"] == 6 for s in resume["runs"].values())
    assert resume["accord"]["citoyens_observes_partout"] == 6
    assert "Pilote : mêmes citoyens, plusieurs modèles" in (out / "rapport.md").read_text(
        encoding="utf-8"
    )
