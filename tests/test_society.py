"""Offline tests: households, reading networks, branching debates and the society analysis."""

from __future__ import annotations

import json

import pytest
from scripts.pilot_population import OfflineRouter
from scripts.run_society_pilot import parse_args, run_pilot
from src.analytics.society import (
    attention,
    concordance_gap,
    influence_weights,
    pair_concordance,
    rallying,
    summarize_condition,
    vote_flows,
)
from src.models.agent_response import AgentResponse
from src.models.debate import DebateConfig, DebateState, RoundState, SystemConfig
from src.orchestrator import DebateOrchestrator
from src.population.network import (
    household_pairs,
    link_label,
    select_households,
    social_network,
)
from src.population.profiles import Citizen, FamilyLink


def person(household: int, rank: int, *, female: bool = False, links=(), voter=True) -> Citizen:
    return Citizen(
        citizen_id=f"M{household:05d}-{rank:02d}",
        menage_id=f"M{household:05d}",
        age=40,
        electeur=voter,
        poids=1.0,
        attributs={},
        codes={"SEXE": "2" if female else "1", "DIPL": "16"},
        liens_familiaux=tuple(links),
    )


def couple(household: int) -> list[Citizen]:
    a, b = f"M{household:05d}-01", f"M{household:05d}-02"
    return [
        person(household, 1, links=[FamilyLink(cible=b, relation="conjoint", libelle="conjointe")]),
        person(
            household, 2, female=True,
            links=[FamilyLink(cible=a, relation="conjoint", libelle="conjoint")],
        ),
    ]  # fmt: skip


def test_select_households_takes_whole_households():
    pop = [p for h in range(1, 21) for p in couple(h)]
    pop += [person(h, 1) for h in range(100, 110)]  # personnes seules : écartées
    pop += [person(1, 3, voter=False)]
    chosen = select_households(pop, 12, seed=4)
    assert len(chosen) == 12 and all(c.electeur for c in chosen)
    assert len({c.menage_id for c in chosen}) == 6
    assert [c.citizen_id for c in chosen] == [
        c.citizen_id for c in select_households(pop, 12, seed=4)
    ]
    assert len({c.menage_id for c in select_households(pop, 6, seed=4, min_voters=1)}) >= 3


def test_select_households_fills_an_odd_total_with_a_larger_household():
    trio = [*couple(50), person(50, 3)]
    chosen = select_households([p for h in range(1, 6) for p in couple(h)] + trio, 7, seed=1)
    assert len(chosen) == 7 and sum(c.menage_id == "M00050" for c in chosen) == 3
    with pytest.raises(ValueError):
        select_households([p for h in range(1, 6) for p in couple(h)], 7, seed=1)


def test_link_label_uses_the_gendered_relation():
    man, woman = couple(1)
    assert link_label(man, woman) == "ta conjointe"
    assert link_label(woman, man) == "ton conjoint"
    assert link_label(man, person(1, 3)) == "une personne de ton foyer"


def test_networks_differ_only_by_household_members():
    citizens = [p for h in range(1, 11) for p in couple(h)]
    strangers, no_labels = social_network(citizens, 5, seed=2, mode="inconnus")
    hidden, hidden_labels = social_network(citizens, 5, seed=2, mode="foyer_anonyme")
    home, labels = social_network(citizens, 5, seed=2, mode="foyer")
    assert not no_labels and not hidden_labels and hidden == home
    for i, c in enumerate(citizens, start=1):
        mate = next(j for j, o in enumerate(citizens, 1) if o.menage_id == c.menage_id and j != i)
        assert len(strangers[i]) == len(home[i]) == 5
        assert mate not in strangers[i] and mate in home[i] and i not in home[i]
        # Les inconnus gardés sont les mêmes : le proche en remplace un seul.
        assert len(home[i] - strangers[i]) == 1 and len(strangers[i] - home[i]) == 1
        assert labels[i] == {mate: link_label(c, citizens[mate - 1])}
    assert len(household_pairs(citizens)) == 10
    with pytest.raises(ValueError):
        social_network(citizens, 5, seed=2, mode="amis")


def answer(agent: int, tour: int, vote: str, conviction: int = 5, targets=()) -> AgentResponse:
    return AgentResponse(
        agent_id=agent, round=tour, position="avis", conviction_score=conviction,
        vote=vote, target_agents=list(targets),
    )  # fmt: skip


def debate(first: dict[int, AgentResponse], last: dict[int, AgentResponse]) -> DebateState:
    config = DebateConfig(topic_id="L3", question="Q ?", frame="panel_citoyen")
    return DebateState(
        debate_id="t",
        config=config,
        rounds=(
            RoundState(round_num=0, responses=tuple(first.values())),
            RoundState(round_num=1, responses=tuple(last.values())),
        ),
    )


def test_pair_concordance_and_rallying():
    household = {1: "A", 2: "A", 3: "B", 4: "B"}
    state = debate(
        {1: answer(1, 0, "pour"), 2: answer(2, 0, "contre"), 3: answer(3, 0, "pour"),
         4: answer(4, 0, "pour")},
        {1: answer(1, 1, "contre"), 2: answer(2, 1, "contre"), 3: answer(3, 1, "pour"),
         4: answer(4, 1, "contre")},
    )  # fmt: skip
    c = pair_concordance(state, household)
    assert c["foyer"]["tour0"] == {"paires": 2, "meme_vote": 0.5}
    assert c["foyer"]["final"] == {"paires": 2, "meme_vote": 0.5}
    assert c["inconnus"]["tour0"]["paires"] == 4
    r = rallying(state, {"foyer": [(1, 2), (2, 1), (3, 4), (4, 3)]})
    # 1 rejoint le vote initial de 2 ; 2 ne rejoint pas celui de 1 ; 3 et 4 étaient d'accord.
    assert r["foyer"] == {"desaccords": 2, "rallies": 1, "taux": 0.5}


def test_influence_weights_recover_a_known_rule():
    # 30 couples ; score final = 0,6 x soi + 0,4 x conjoint, les inconnus ne pèsent rien.
    household, mates, strangers, first, last = {}, {}, {}, {}, {}
    scale = [("pour", 9), ("pour", 3), ("contre", 4), ("contre", 8), ("pour", 6)]
    for h in range(30):
        a, b = 2 * h + 1, 2 * h + 2
        household[a] = household[b] = f"H{h}"
        mates[a], mates[b] = [b], [a]
        for x, k in ((a, h), (b, 3 * h + 1)):
            first[x] = answer(x, 0, *scale[k % 5])
    ids = sorted(household)
    for x in ids:
        strangers[x] = [y for y in ids if household[y] != household[x]][x % 7 : x % 7 + 4]

    def score(r: AgentResponse) -> float:
        return (1 if r.vote.value == "pour" else -1) * r.conviction_score

    for x in ids:
        target = 0.6 * score(first[x]) + 0.4 * score(first[mates[x][0]])
        last[x] = answer(x, 1, "pour" if target > 0 else "contre", max(1, round(abs(target))))
    w = influence_weights(debate(first, last), household, mates, strangers, n_boot=200)
    assert w["reponses"] == 60 and w["foyers"] == 30
    assert w["poids"]["soi"] == pytest.approx(0.6, abs=0.1)
    assert w["poids"]["foyer"] == pytest.approx(0.4, abs=0.1)
    assert abs(w["poids"]["inconnus"]) < 0.25
    assert w["ic95"]["foyer"][0] > 0
    # Votes unanimes : rien à estimer.
    same = {x: answer(x, 0, "pour") for x in ids}
    assert influence_weights(debate(same, same), household, mates, strangers) is None


def test_attention_compares_reactions_to_the_share_of_household_members_read():
    neighbors = {1: {1, 2, 3, 4, 5}, 2: {1, 2, 3}}
    first = {i: answer(i, 0, "pour") for i in (1, 2)}
    last = {1: answer(1, 1, "pour", targets=[2, 3]), 2: answer(2, 1, "pour", targets=[9])}
    a = attention(debate(first, last), {1: [2], 2: [1]}, neighbors)
    # Agent 1 : 2 réactions dont 1 vers son foyer, qui pèse 1 lu sur 4. La cible 9 n'est pas lue.
    assert a == {"reactions": 2, "vers_le_foyer": 0.5, "attendu": 0.25}


class RecordingRouter(OfflineRouter):
    def __init__(self) -> None:
        super().__init__(seed=1, max_calls=1000)
        self.prompts: dict[tuple[int, int], str] = {}

    async def complete(self, agent, prompt, **kwargs):
        result = await super().complete(agent, prompt, **kwargs)
        self.prompts[(agent.agent_id, json.loads(result.content)["round"])] = prompt
        return result


async def test_orchestrator_follows_an_imposed_network_and_branches_from_round_zero():
    agents = [
        SystemConfig(agent_id=i, archetype="x", provider="offline", model="m", system_prompt="p")
        for i in range(1, 5)
    ]
    config = DebateConfig(
        topic_id="L3", question="Q ?", frame="panel_citoyen", max_rounds=3,
        convergence_threshold=4, stop_on_convergence=False,
    )  # fmt: skip
    start = await DebateOrchestrator(
        OfflineRouter(1, 100), agents, config.model_copy(update={"max_rounds": 1})
    ).run()
    router = RecordingRouter()
    state = await DebateOrchestrator(
        router, agents, config,
        neighbors={1: {2}, 2: {1}, 3: {4}, 4: {3}},
        peer_labels={1: {2: "ta conjointe"}},
    ).run(initial_rounds=start.rounds)  # fmt: skip
    assert state.current_round == 3 and state.rounds[0] == start.rounds[0]
    assert (1, 0) not in router.prompts  # le tour 0 n'est pas rejoué
    seen = router.prompts[(1, 1)]
    assert "Participant 2 (ta conjointe)" in seen and "vivent avec toi" in seen
    assert "Participant 3" not in seen and "Participant 4" not in seen
    assert "vivent avec toi" not in router.prompts[(2, 1)]
    with pytest.raises(ValueError):
        DebateOrchestrator(router, agents, config, neighbors={1: {2}})


async def test_society_pilot_offline(tmp_path):
    pop_dir = tmp_path / "pop"
    pop_dir.mkdir()
    citizens = [p for h in range(1, 13) for p in couple(h)]
    (pop_dir / "citoyens.jsonl").write_text(
        "\n".join(c.model_dump_json() for c in citizens), encoding="utf-8"
    )
    args = parse_args([
        "--hors-ligne", "--citoyens", "16", "--voisins", "4", "--population", str(pop_dir),
        "--modeles", "qwen3-235b", "--sortie", str(tmp_path / "runs"),
    ])  # fmt: skip
    out = await run_pilot(args)
    summary = json.loads((out / "resume.json").read_text(encoding="utf-8"))
    (by_net,) = summary.values()
    assert set(by_net) == {"inconnus", "foyer_anonyme", "foyer"}
    # Tour 0 commun : mêmes votes de départ dans les trois réseaux.
    assert len({json.dumps(s["votes_tour0"]) for s in by_net.values()}) == 1
    assert by_net["inconnus"]["foyer_lu"] is False and by_net["foyer"]["foyer_lu"] is True
    assert by_net["foyer"]["concordance"]["foyer"]["tour0"]["paires"] == 8
    networks = json.loads((out / "reseaux.json").read_text(encoding="utf-8"))
    assert all(len(v["liens"]) == 1 for v in networks["reseaux"]["foyer"].values())
    assert "Qui rallie qui" in (out / "rapport.md").read_text(encoding="utf-8")
    assert summarize_condition  # API publique de l'analyse


async def test_society_passes_merge_into_one_synthesis(tmp_path):
    from scripts.compare_society_pilots import merge

    pop_dir = tmp_path / "pop"
    pop_dir.mkdir()
    citizens = [p for h in range(1, 13) for p in couple(h)]
    (pop_dir / "citoyens.jsonl").write_text(
        "\n".join(c.model_dump_json() for c in citizens), encoding="utf-8"
    )
    passes = []
    for model in ("qwen3-235b", "gpt-oss-120b"):
        args = parse_args([
            "--hors-ligne", "--citoyens", "16", "--voisins", "4", "--population", str(pop_dir),
            "--modeles", model, "--sortie", str(tmp_path / model),
        ])  # fmt: skip
        passes.append(await run_pilot(args))
    meta, summaries = merge(passes)
    assert len(summaries) == 2 and meta["appels"] == 2 * (16 + 3 * 2 * 16)
    with pytest.raises(SystemExit):
        merge([passes[0], passes[0]])


async def test_levers_branch_from_an_earlier_pass(tmp_path):
    """Vote public depuis le tour 0 d'une passe, et suite de cette passe à 5 tours."""
    from scripts.compare_society_pilots import levers, render_levers

    pop_dir = tmp_path / "pop"
    pop_dir.mkdir()
    citizens = [p for h in range(1, 13) for p in couple(h)]
    (pop_dir / "citoyens.jsonl").write_text(
        "\n".join(c.model_dump_json() for c in citizens), encoding="utf-8"
    )
    base = [
        "--hors-ligne", "--citoyens", "16", "--voisins", "4", "--population", str(pop_dir),
        "--modeles", "qwen3-235b", "--reseaux", "inconnus", "foyer",
    ]  # fmt: skip
    first = await run_pilot(parse_args([*base, "--sortie", str(tmp_path / "a")]))
    public = await run_pilot(parse_args([
        *base, "--sortie", str(tmp_path / "b"), "--depuis", str(first),
        "--mode-vote", "public", "--tours", "5",
    ]))  # fmt: skip
    longer = await run_pilot(parse_args([
        *base, "--sortie", str(tmp_path / "c"), "--depuis", str(first), "--prolonger",
        "--tours", "5",
    ]))  # fmt: skip

    def rounds(folder, net):
        path = folder / f"qwen3-235b__{net}.rounds.jsonl"
        return path.read_text(encoding="utf-8").splitlines()

    # Le tour 0 n'est pas rejoué ; la suite reprend aussi les tours 1 et 2 tels quels.
    assert rounds(public, "foyer")[0] == rounds(first, "foyer")[0]
    assert rounds(longer, "foyer")[:3] == rounds(first, "foyer")
    assert len(rounds(public, "foyer")) == len(rounds(longer, "foyer")) == 5
    calls = lambda folder: json.loads((folder / "manifest.json").read_text())["appels"]  # noqa: E731
    assert calls(public) == 2 * 4 * 16 and calls(longer) == 2 * 2 * 16
    summary = json.loads((longer / "resume.json").read_text(encoding="utf-8"))
    (by_net,) = summary.values()
    assert set(by_net["foyer"]["par_tour"]) == {"1", "2", "3", "4"}

    meta, rows = levers([first, public, longer], [3, 5])
    assert {(r["vote"], r["tours"]) for r in rows} == {
        ("secret", 3), ("secret", 5), ("public", 3), ("public", 5),
    }  # fmt: skip
    assert len(rows) == 8 and "vote public" in render_levers(meta, rows)
    by_net = {r["reseau"]: r for r in rows if (r["vote"], r["tours"]) == ("public", 5)}
    assert by_net["inconnus"]["ecart_au_temoin"] is None
    assert by_net["foyer"]["ecart_au_temoin"]["paires"] == 8
    assert (
        sum(by_net["foyer"]["sens_des_changements"].values())
        == (by_net["foyer"]["changements_de_vote"])
    )
    # Une suite ne change pas de mode de vote en route.
    with pytest.raises(SystemExit):
        await run_pilot(parse_args([
            *base, "--sortie", str(tmp_path / "d"), "--depuis", str(first), "--prolonger",
            "--mode-vote", "public", "--tours", "5",
        ]))  # fmt: skip


def test_public_vote_is_announced_to_citizens():
    from src.agents.prompt_builder import build_user_prompt
    from src.models.debate import VoteMode

    def prompt(mode: VoteMode, round_num: int) -> str:
        config = DebateConfig(
            topic_id="T", question="Q ?", max_rounds=3, frame="panel_citoyen", vote_mode=mode
        )
        agent = SystemConfig(agent_id=1, archetype="a", provider="p", model="m", system_prompt="s")
        return build_user_prompt(agent, "Q ?", DebateState(debate_id="d", config=config), round_num)

    assert "votes sont publics" in prompt(VoteMode.PUBLIC, 1)
    assert "votes sont publics" not in prompt(VoteMode.SECRET, 1)
    # Le tour 0 est le même dans les deux modes : il sert de point de départ commun.
    assert prompt(VoteMode.PUBLIC, 0) == prompt(VoteMode.SECRET, 0)


def test_concordance_gap_compares_the_same_pairs_in_two_networks():
    citizens = [p for h in range(1, 5) for p in couple(h)]
    household_of = {i: c.menage_id for i, c in enumerate(citizens, start=1)}
    start = {i: answer(i, 0, "pour" if i % 2 else "contre") for i in household_of}
    agree = {i: answer(i, 1, "pour") for i in household_of}
    apart = {i: answer(i, 1, "pour" if i % 2 else "contre") for i in household_of}
    treated = debate(start, agree)  # tous les couples finissent d'accord
    control = debate(start, apart)  # aucun couple d'accord
    gap = concordance_gap(treated, control, household_of, n_boot=200)
    assert gap == {"paires": 4, "ecart": 1.0, "ic95": [1.0, 1.0]}
    assert vote_flows(treated) == {"vers_pour": 4, "vers_contre": 0, "vers_abstention": 0}


def test_similar_network_reads_the_most_similar_strangers_never_household():
    def who(h: int, age: int, stocd: str) -> Citizen:
        return Citizen(
            citizen_id=f"M{h:05d}-01", menage_id=f"M{h:05d}", age=age, electeur=True, poids=1.0,
            attributs={}, codes={"SEXE": "1", "DIPL": "16", "STOCD": stocd, "TACT": "11"},
        )  # fmt: skip

    mate = who(1, 30, "10").model_copy(update={"citizen_id": "M00001-02"})
    citizens = [who(1, 30, "10"), mate, who(2, 30, "10"), who(3, 70, "22"), who(4, 31, "10")]
    near, labels = social_network(citizens, 2, seed=1, mode="semblables")
    assert near[1] == {3, 5} and not labels  # deux inconnus jeunes propriétaires, pas le conjoint
    assert 2 not in near[1] and 4 not in near[1]
