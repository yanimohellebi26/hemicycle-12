"""Audit DREES : tirage, prompt, références, mesures et reprise d'une passe."""

import random

import numpy as np
from scripts.run_validity_audit import measure, parse, read_answers, report, run, tasks
from src.analytics import validity as v
from src.population.drees import NSP
from src.router.base import CompletionResult

BOOK = {
    "q": {
        "libelle": "Q. Il y a trop de X",
        "modalites": {"1": "Oui", "2": "Plutôt", "3": "Non", "4": "(Autre)", NSP: "(NSP)"},
    },
    "lo01_det": {"libelle": "LO. Logement", "modalites": {"1": "Propriétaire", "2": "HLM"}},
}
CFG = {
    "graine": 1,
    "tirages": 2,
    "temperature": 0.7,
    "strates": {
        "proprietaire": {"codes": ["1"], "effectif": 40},
        "hlm": {"codes": ["2"], "effectif": 40},
        "autre": {"codes": ["3"], "effectif": 40},
    },
    "questions": ["q"],
    "ecart_logement": {"question": "q", "accord": ["1", "2"]},
    "profil": {"sdage": "Âge", "lo01_det": "Logement"},
    "conditions": {"profil": {}, "politique": {"sdpol": "Position"}},
}


def _rows(n=600):
    """La réponse suit la position politique neuf fois sur dix ; le logement n'y est pour rien."""
    rng = random.Random(0)
    rows = []
    for i in range(n):
        side = rng.choice("123")
        rows.append({
            "ident": str(i), "poids": "1,0", "sdage": str(rng.randint(18, 90)), "sdpol": side,
            "lo01_det": str(i % 3 + 1), "q": side if rng.random() < 0.9 else rng.choice("123"),
        })  # fmt: skip
    return rows


def test_prompt_uses_exact_wording_and_hides_non_answers():
    assert list(v.options(BOOK, "q")) == ["1", "2", "3"]
    text = v.describe({"sdage": "40", "lo01_det": NSP}, BOOK, CFG["profil"])
    assert text == "- Âge : 40 ans"
    prompt = v.build_prompt(text, v.wording(BOOK, "q"), ["Oui", "Non"])
    assert "Il y a trop de X\n1. Oui\n2. Non" in prompt


def test_answer_number_is_mapped_back_when_the_order_is_reversed():
    assert parse('{"reponse": 1}', ["3", "2", "1"]) == "3"
    assert parse('<think>1 ou 3</think>{"reponse": 2}', ["1", "2"]) == "2"
    assert parse("je ne sais pas", ["1"]) is None
    assert parse("7", ["1"]) is None


def test_sample_weights_restore_the_population():
    rows = _rows()
    rows += [{**r, "ident": "b" + r["ident"]} for r in rows if r["lo01_det"] == "1"]
    sample, weights, strata = v.draw_sample(rows, CFG)
    assert len({r["ident"] for r in sample}) == 120
    assert np.isclose(weights.sum(), 800)
    assert np.isclose(weights[strata == 0].sum(), 400)


def test_scores_on_a_hand_computed_case():
    real = np.array([[1, 0], [0, 1], [0, 0]], dtype=float)  # le dernier n'a pas répondu
    share = np.array([[1, 0], [1, 0], [0, 1]], dtype=float)
    accuracy, distance = v.scores(v.Prediction(share, share), real, np.array([[3.0, 1.0, 9.0]]))
    assert np.isclose(accuracy[0], 0.75)
    assert np.isclose(distance[0], 0.25)


def test_a_model_is_scored_on_its_most_frequent_answer():
    sample = [{"ident": i} for i in "abcd"]
    draws = {"a": "112", "b": "12", "c": "1??", "d": "1?"}  # « ? » : tirage illisible
    pred = v.from_draws(
        [(i, None if c == "?" else c) for i, cs in draws.items() for c in cs], sample, ["1", "2"]
    )
    assert pred.answer.tolist() == [[1, 0], [0.5, 0.5], [0, 0], [0.5, 0]]
    assert np.isclose(pred.share[0], [2 / 3, 1 / 3]).all()


def _answers(sample, rule):
    return [
        {"modele": "m", "condition": c, "question": "q", "ident": r["ident"], "tirage": t, "code": rule(r)}
        for c in CFG["conditions"]
        for r in sample
        for t in range(2)
    ]


def test_logistic_beats_majority_only_when_the_profile_informs():
    res = measure(CFG, BOOK, _rows(), [], draws=200)
    assert res["conditions"]["politique"]["ensemble"]["logistique"]["moins_majoritaire"][1] > 20
    low, high = res["conditions"]["profil"]["ensemble"]["logistique"]["moins_majoritaire"][1:]
    assert low < 10 and high > -10
    assert "aucun modèle de langage" in report(res, 0, BOOK)


def test_housing_stereotype_and_missing_answers_are_detected():
    rows = _rows()
    sample, *_ = v.draw_sample(rows, CFG)
    cliche = _answers(sample, lambda r: "1" if r["lo01_det"] == "1" else "3")
    gap = measure(CFG, BOOK, rows, cliche, draws=200)["ecart_logement"]["profil"]["m"]
    assert gap["ecart"][0] == 100
    assert gap["ecart_moins_reel"][1] > 40

    res = measure(CFG, BOOK, rows, _answers(sample, lambda r: None), draws=50)
    assert res["conditions"]["profil"]["ensemble"]["m"]["exactitude"][0] == 0
    assert res["reponses"]["m"] == {"recues": 480, "illisibles": 480}
    assert "Passe incomplète" in report(res, 481, BOOK)


async def test_an_interrupted_pass_resumes_without_asking_twice(tmp_path):
    todo = tasks(CFG, BOOK, v.draw_sample(_rows(), CFG)[0])
    calls = []

    class Router:
        async def complete(self, agent, prompt, *, temperature, max_tokens, json_mode=True):
            calls.append(prompt)
            return CompletionResult(agent_id=1, model=agent.model, content='{"reponse": 1}')

    path = tmp_path / "r.jsonl"
    await run("f/m", todo[:30], CFG, path, Router(), width=4)
    await run("f/m", todo, CFG, path, Router(), width=4)
    assert len(calls) == len(read_answers(path)) == len(todo) == 480
