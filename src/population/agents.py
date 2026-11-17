"""Transforme des citoyens du recensement en agents de l'orchestrateur.

Le profil (mis en texte sans LLM, voir ``render.py``) devient le prompt système de
l'agent. Aucun agent n'a de modèle de repli : si un modèle échoue, la réponse est
comptée comme manquante. Une substitution silencieuse par un autre modèle fausserait
les comparaisons entre modèles (QUESTIONS_DE_RECHERCHE.md, règle commune).
"""

from __future__ import annotations

import hashlib
import json
import random
from collections import Counter
from collections.abc import Sequence
from pathlib import Path

import yaml
from pydantic import BaseModel, ConfigDict

from src.models.debate import SystemConfig
from src.population.profiles import Citizen, profile_groups
from src.population.render import render_fiche, render_recit

PROMPT_VERSION = "citoyen-v1"
SYSTEM_TEMPLATE = (
    "Tu incarnes la personne decrite ci-dessous, qui vit en France. Tu n'es ni un expert, "
    "ni un elu, ni un assistant : tu reagis a partir de ta situation, de ton experience et "
    "de ce que tu entends autour de toi. Reste cette personne du debut a la fin.\n\n"
    "Qui tu es :\n{profil}"
)


class PanelModel(BaseModel):
    """One model of the multi-model panel (config/panels.yaml)."""

    model_config = ConfigDict(frozen=True)

    model: str  # identifiant LiteLLM, ex. "openai/gpt-5-mini"
    provider: str
    origine: str  # pays du concepteur du modèle
    max_tokens: int | None = None  # marge pour les modèles qui raisonnent
    json_mode: bool = True
    # Nom court, unique dans le panel : il nomme le run (homogene_<nom>). Par défaut, le fournisseur.
    nom: str | None = None
    # OpenRouter : hébergeurs autorisés, sans repli vers un autre (ex. ["deepinfra"]).
    hebergeurs: tuple[str, ...] = ()
    famille: str | None = None  # ex. "Llama 3", pour les séries de tailles
    parametres_b: float | None = None  # paramètres totaux, en milliards
    parametres_actifs_b: float | None = None  # mélange d'experts : paramètres actifs
    poids_ouverts: bool | None = None
    raisonnement: bool = False  # raisonnement caché avant la réponse
    # Budget de raisonnement caché (« minimal », « low »...) pour les modèles qui
    # raisonnent par défaut ; None = réglage du fournisseur.
    effort_raisonnement: str | None = None

    @property
    def slug(self) -> str:
        return self.nom or self.provider

    @property
    def identifiant(self) -> str:
        """Modèle et hébergeur : mêmes poids servis par deux hébergeurs = deux identifiants.

        Le mode JSON fait aussi partie de l'identité (diagnostic de l'effet hébergeur).
        """
        ident = f"{self.model}@{','.join(self.hebergeurs)}" if self.hebergeurs else self.model
        if self.effort_raisonnement:
            ident += f"#raisonnement-{self.effort_raisonnement}"
        return ident if self.json_mode else f"{ident}#sans-json"


def load_panel(path: Path, name: str) -> tuple[PanelModel, ...]:
    """Charge le panel ``name`` de config/panels.yaml ; refuse les noms de run en double."""
    data = yaml.safe_load(path.read_text(encoding="utf-8"))["panels"]
    if name not in data:
        raise KeyError(f"panel inconnu : {name} (disponibles : {', '.join(data)})")
    panel = tuple(PanelModel.model_validate(m) for m in data[name]["modeles"])
    slugs = [pm.slug for pm in panel]
    if len(set(slugs)) != len(slugs):
        raise ValueError(f"noms de run en double dans le panel {name} : {slugs}")
    return panel


def prompt_template_sha256() -> str:
    return hashlib.sha256(f"{PROMPT_VERSION}\n{SYSTEM_TEMPLATE}".encode()).hexdigest()


def load_population(directory: Path) -> list[Citizen]:
    with (directory / "citoyens.jsonl").open(encoding="utf-8") as fh:
        return [Citizen.model_validate(json.loads(line)) for line in fh]


def select_voters(
    citizens: Sequence[Citizen],
    k: int,
    seed: int,
    *,
    quotas: Sequence[str] = ("diplome", "tranche_age"),
) -> list[Citizen]:
    """Tire ``k`` électeurs potentiels, au plus un par ménage (des inconnus entre eux).

    Méthode des quotas, comme les instituts de sondage : la part de chaque case (par
    défaut diplôme x âge) est celle des électeurs de la population ; les ``k`` places
    sont réparties au plus fort reste, puis tirées au hasard dans chaque case.
    """
    rng = random.Random(seed)
    voters = [c for c in citizens if c.electeur]
    by_household: dict[str, list[Citizen]] = {}
    for c in voters:
        by_household.setdefault(c.menage_id, []).append(c)
    if k > len(by_household):
        raise ValueError(f"seulement {len(by_household)} ménages avec un électeur")
    candidates = [rng.choice(by_household[h]) for h in sorted(by_household)]
    if not quotas:
        return rng.sample(candidates, k)

    def cell(c: Citizen) -> tuple[str, ...]:
        groups = profile_groups(c)
        return tuple(groups[q] for q in quotas)

    share = Counter(cell(c) for c in voters)
    exact = {key: k * n / len(voters) for key, n in share.items()}
    alloc = {key: int(x) for key, x in exact.items()}
    by_remainder = sorted(exact, key=lambda key: (exact[key] - alloc[key], key), reverse=True)
    for key in by_remainder[: k - sum(alloc.values())]:
        alloc[key] += 1
    pools: dict[tuple[str, ...], list[Citizen]] = {}
    for c in candidates:
        pools.setdefault(cell(c), []).append(c)
    chosen: list[Citizen] = []
    for key in sorted(alloc):
        pool = pools.get(key, [])
        chosen += rng.sample(pool, min(alloc[key], len(pool)))
    if len(chosen) < k:  # case trop petite : on complète au hasard
        rest = [c for c in candidates if c not in chosen]
        chosen += rng.sample(rest, k - len(chosen))
    rng.shuffle(chosen)
    return chosen


def short_label(citizen: Citizen) -> str:
    """Repère court affiché aux autres participants : sexe, âge, département."""
    sexe = "femme" if citizen.codes.get("SEXE") == "2" else "homme"
    territoire = citizen.attributs.get("territoire", {})
    dept = next((v for k, v in territoire.items() if k.startswith("Département du lieu")), "")
    dept = dept.split(" (")[0]
    return f"{sexe}, {citizen.age} ans" + (f", {dept}" if dept else "")


def citizen_agents(
    citizens: Sequence[Citizen],
    population: dict[str, Citizen],
    assignment: Sequence[PanelModel],
    *,
    style: str = "recit",
    complements: dict[str, str] | None = None,
) -> list[SystemConfig]:
    """Un agent par citoyen ; ``assignment[i]`` est le modèle qui incarne ``citizens[i]``.

    ``complements`` : phrase ajoutée au profil, par citoyen (ex. ancrage politique).
    """
    complements = complements or {}
    if len(citizens) != len(assignment):
        raise ValueError("une affectation de modèle par citoyen est nécessaire")
    render = render_recit if style == "recit" else render_fiche
    return [
        SystemConfig(
            agent_id=i,
            archetype=short_label(citizen),
            provider=pm.provider,
            model=pm.model,
            fallback_model=None,
            json_mode=pm.json_mode,
            max_tokens=pm.max_tokens,
            provider_routing=pm.hebergeurs,
            reasoning_effort=pm.effort_raisonnement,
            system_prompt=SYSTEM_TEMPLATE.format(
                profil=" ".join(
                    x for x in (render(citizen, population), complements.get(citizen.citizen_id)) if x
                )
            ),
        )
        for i, (citizen, pm) in enumerate(zip(citizens, assignment, strict=True), start=1)
    ]


def balanced_assignment(n: int, panel: Sequence[PanelModel], seed: int) -> list[PanelModel]:
    """Affectation mixte : chaque modèle reçoit à peu près autant de citoyens, au hasard."""
    slots = [panel[i % len(panel)] for i in range(n)]
    random.Random(seed).shuffle(slots)
    return slots
