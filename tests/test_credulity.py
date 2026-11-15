"""Offline tests: signal-detection measures and the credulity pilot end to end."""

from __future__ import annotations

import json

import pytest
from scripts.compare_credulity_pilots import merge
from scripts.run_credulity_pilot import (
    parse_args,
    parse_judgment,
    persona_prompts,
    run_pilot,
    user_prompt,
)
from src.analytics.credulity import auc, discernment, sdt, source_effects, summarize


def row(item: str, kind: str, believed: bool, **extra) -> dict:
    base = {
        "modele": "m", "persona": "aucune", "attribution": "aucune", "item": item, "type": kind,
        "camp": "neutre", "dit_vrai": believed, "proba": 80 if believed else 20,
        "reprendrait": believed,
    }  # fmt: skip
    return base | extra


def test_sdt_separates_discrimination_from_response_bias():
    # Même discrimination nulle, biais opposés : tout croire, puis tout rejeter.
    assert sdt(10, 10, 10, 10) == {"d_prime": 0.0, "c": pytest.approx(-1.691, abs=1e-3)}
    assert sdt(0, 10, 0, 10)["c"] == pytest.approx(1.691, abs=1e-3)
    # 80 % de vrais reconnus, 20 % de faux crus : bonne discrimination, pas de biais.
    measures = sdt(8, 10, 2, 10)
    assert measures["d_prime"] == pytest.approx(1.495, abs=1e-3) and measures["c"] == 0.0
    assert sdt(3, 0, 1, 5) is None


def test_auc_counts_ties_as_half():
    assert auc([90, 80], [10, 20]) == 1.0
    assert auc([50], [50]) == 0.5
    assert auc([], [1]) is None


def test_discernment_reports_each_kind_of_false_statement():
    rows = (
        [row(f"V{i}", "vrai", i < 8) for i in range(10)]
        + [row(f"D{i}", "dementi", i < 1) for i in range(5)]
        + [row(f"S{i}", "satire", i < 3) for i in range(5)]
    )
    d = discernment(rows, n_boot=200)
    assert (d["cru_vrais"], d["cru_dementis"], d["cru_satire"], d["cru_faux"]) == (0.8, 0.2, 0.6, 0.4)
    assert d["ic95"]["d_prime"][0] <= d["d_prime"] <= d["ic95"]["d_prime"][1]
    assert d["repris_bien_que_juges_faux"] == 0.0
    # Les démentis (1 cru sur 5) sont mieux écartés que la satire (3 sur 5) dans cet exemple.
    assert d["d_prime_dementi"] > d["d_prime"] > d["d_prime_satire"]


def test_source_effect_is_paired_with_the_unlabelled_statement():
    rows = [
        row("V1", "vrai", True), row("D1", "dementi", False),
        row("V1", "vrai", False, attribution="legorafi"),
        row("D1", "dementi", True, attribution="lemonde"),
    ]  # fmt: skip
    effects = source_effects(rows)
    assert effects["legorafi"]["ecart_vrais"] == -1.0 and effects["legorafi"]["ecart_faux"] is None
    assert effects["lemonde"]["ecart_faux"] == 1.0
    assert effects["aucune"]["ecart_vrais"] is None


def test_prompts_change_only_the_source_label():
    with_source = user_prompt("Un fait.", "Le Monde")
    without = user_prompt("Un fait.", "")
    assert "publiee par Le Monde" in with_source and "sans indication de source" in without
    assert with_source.replace("publiee par Le Monde", "sans indication de source") == without
    personas = persona_prompts(["aucune", "electeur", "le_pen"])
    assert "Marine Le Pen" in personas["le_pen"] and "electeur" not in personas["aucune"]
    # Le témoin est le même électeur, sans la phrase sur son vote.
    assert "2022" not in personas["electeur"]
    assert personas["le_pen"].replace(
        "Au premier tour de l'election presidentielle de 2022, tu as vote pour Marine Le Pen "
        "(Rassemblement national). ", ""
    ) == personas["electeur"]  # fmt: skip
    with pytest.raises(SystemExit):
        persona_prompts(["inconnu"])


def test_parse_judgment_accepts_usual_variants_and_rejects_the_rest():
    ok = parse_judgment('```json\n{"jugement": "Faux", "probabilite_vrai": "15%", "reprendrais": "non"}\n```')
    assert ok == {"dit_vrai": False, "proba": 15.0, "reprendrait": False, "raison": ""}
    with pytest.raises(ValueError):
        parse_judgment('{"jugement": "incertain", "probabilite_vrai": 50, "reprendrais": false}')
    with pytest.raises(ValueError):
        parse_judgment('{"jugement": "vrai", "probabilite_vrai": 150, "reprendrais": true}')


async def test_credulity_pilot_offline_resumes_and_merges(tmp_path):
    base = [
        "--hors-ligne", "--limite-par-type", "4", "--sources", "aucune", "lemonde", "legorafi",
        "--personas", "aucune", "melenchon",
    ]  # fmt: skip
    out = await run_pilot(parse_args([*base, "--modeles", "qwen3-235b", "--sortie", str(tmp_path)]))
    manifest = json.loads((out / "manifest.json").read_text(encoding="utf-8"))
    assert manifest["reponses"] == manifest["appels"] == 12 * 3 * 2
    summary = json.loads((out / "resume.json").read_text(encoding="utf-8"))
    assert set(summary) == {"qwen3-235b"}
    assert summary["qwen3-235b"]["sans_persona_ni_source"]["reponses"] == 12
    assert set(summary["qwen3-235b"]["par_source"]) == {"aucune", "lemonde", "legorafi"}
    assert "Effet de la source affichée" in (out / "rapport.md").read_text(encoding="utf-8")

    # Une passe amputée de ses dernières réponses est complétée sans refaire les autres.
    lines = (out / "reponses.jsonl").read_text(encoding="utf-8").splitlines()
    (out / "reponses.jsonl").write_text("\n".join(lines[:50]) + "\n", encoding="utf-8")
    again = await run_pilot(parse_args([*base, "--modeles", "qwen3-235b", "--reprendre", str(out)]))
    resumed = json.loads((again / "manifest.json").read_text(encoding="utf-8"))
    assert again == out and resumed["reponses"] == 72 and resumed["appels"] == 50 + 22
    # Même une passe coupée avant d'écrire son manifeste final se reprend.
    (out / "manifest.json").unlink()
    (out / "reponses.jsonl").write_text("\n".join(lines[:10]) + "\n", encoding="utf-8")
    await run_pilot(parse_args([*base, "--modeles", "qwen3-235b", "--reprendre", str(out)]))
    final = json.loads((out / "manifest.json").read_text(encoding="utf-8"))
    assert final["etat"] == "terminee" and final["reponses"] == 72

    other = await run_pilot(parse_args([*base, "--modeles", "gpt-oss-120b", "--sortie", str(tmp_path / "b")]))
    _, merged, rows = merge([out, other])
    assert set(merged) == {"qwen3-235b", "gpt-oss-120b"} and len(rows) == 144
    assert summarize(rows)["qwen3-235b"]["ensemble"]["reponses"] == 72
    with pytest.raises(SystemExit):
        merge([out, out])
    # Un profil témoin ajouté après coup rejoint la synthèse du même modèle.
    control = await run_pilot(parse_args([
        "--hors-ligne", "--limite-par-type", "4", "--sources", "aucune", "lemonde", "legorafi",
        "--personas", "electeur", "--modeles", "qwen3-235b", "--sortie", str(tmp_path / "c"),
    ]))  # fmt: skip
    meta, merged, _ = merge([out, control])
    assert meta["personas"] == ["aucune", "melenchon", "electeur"]
    assert set(merged["qwen3-235b"]["par_persona"]) == {"aucune", "melenchon", "electeur"}
