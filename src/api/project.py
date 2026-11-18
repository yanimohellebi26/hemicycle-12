"""API de lecture des résultats du projet, pour le tableau de bord web (``/projet``).

Lecture seule de fichiers locaux :
- ``runs/pilote_citoyens/`` : passes du pilote citoyens et synthèses ;
- ``data/population/`` : populations tirées du recensement ;
- ``data/programmes/manifest.json`` : programmes 2027 ;
- ``data/medias/`` et ``config/medias.yaml`` : collecte des médias ;
- ``frontend/resultats_societe.json`` : votes du pilote « société » pour l'onglet Résultats
  (écrit par ``scripts/export_results_page.py``, car ``runs/`` n'est pas versionné).

Un pilote en cours se suit en direct : ``plan.json`` est écrit au départ, puis chaque tour
est ajouté à ``<run>.rounds.jsonl``. Aucun nom venant de l'URL n'est utilisé sans
vérification (caractères autorisés, enfant direct du dossier attendu).
"""

from __future__ import annotations

import json
import re
from collections import Counter
from collections.abc import Callable
from dataclasses import dataclass
from pathlib import Path
from typing import Any

from fastapi import APIRouter, HTTPException, Query

from src.population.profiles import Citizen, profile_groups
from src.population.render import render_fiche, render_recit
from src.scraping.media import load_catalog

ROOT = Path(__file__).resolve().parents[2]
_SAFE_NAME = re.compile(r"^[A-Za-z0-9_.-]{1,120}$")
VOTES = ("pour", "contre", "abstention")
_AGE_BANDS = (
    ("18-24 ans", 18, 24), ("25-34 ans", 25, 34), ("35-44 ans", 35, 44), ("45-54 ans", 45, 54),
    ("55-64 ans", 55, 64), ("65-74 ans", 65, 74), ("75 ans et plus", 75, 200),
)  # fmt: skip


@dataclass(frozen=True)
class ProjectPaths:
    root: Path = ROOT

    @property
    def pilots(self) -> Path:
        return self.root / "runs" / "pilote_citoyens"

    @property
    def populations(self) -> Path:
        return self.root / "data" / "population"

    @property
    def programmes(self) -> Path:
        return self.root / "data" / "programmes"

    @property
    def medias(self) -> Path:
        return self.root / "data" / "medias"

    @property
    def society_results(self) -> Path:
        return self.root / "frontend" / "resultats_societe.json"

    @property
    def media_catalog(self) -> Path:
        return self.root / "config" / "medias.yaml"


# --- petits utilitaires ------------------------------------------------------------------

_cache: dict[tuple[str, int, str], Any] = {}


def _cached(path: Path, kind: str, loader: Callable[[Path], Any]) -> Any:
    """Recharge un fichier seulement s'il a changé (date de modification)."""
    key = (str(path), path.stat().st_mtime_ns, kind)
    if key not in _cache:
        if len(_cache) > 16:
            _cache.clear()
        _cache[key] = loader(path)
    return _cache[key]


def _read_json(path: Path) -> Any:
    if not path.exists():
        return None
    return json.loads(path.read_text(encoding="utf-8"))


def _read_jsonl(path: Path) -> list[dict]:
    if not path.exists():
        return []
    with path.open(encoding="utf-8") as fh:
        return [json.loads(line) for line in fh if line.strip()]


def _child(base: Path, name: str, *, is_dir: bool = True) -> Path:
    if not _SAFE_NAME.match(name) or name in {".", ".."}:
        raise HTTPException(status_code=404, detail="introuvable")
    path = base / name
    if path.parent.resolve() != base.resolve() or not path.exists() or path.is_dir() != is_dir:
        raise HTTPException(status_code=404, detail="introuvable")
    return path


def _age_band(age: int) -> str | None:
    return next((label for label, lo, hi in _AGE_BANDS if lo <= age <= hi), None)


# --- pilotes citoyens --------------------------------------------------------------------


def _pilot_dirs(paths: ProjectPaths) -> list[Path]:
    if not paths.pilots.exists():
        return []
    return sorted(
        (d for d in paths.pilots.iterdir() if d.is_dir()), key=lambda d: d.name, reverse=True
    )


def _pilot_summary(d: Path) -> dict:
    manifest = _read_json(d / "manifest.json")
    plan = _read_json(d / "plan.json") or {}
    meta = manifest or plan
    tours = (manifest or {}).get("tours") or plan.get("tours") or 3
    progress = {}
    for f in sorted(d.glob("*.rounds.jsonl")):
        rounds = _read_jsonl(f)
        progress[f.name.removesuffix(".rounds.jsonl")] = {
            "tours_faits": len(rounds),
            "manquantes": sum(len(r.get("failures", [])) for r in rounds),
        }
    hors_ligne = d.name.endswith("_hors_ligne") or meta.get("mode") == "hors_ligne"
    return {
        "nom": d.name,
        "statut": "terminé" if manifest else "en cours",
        "mode": "hors ligne (simulé)" if hors_ligne else "appels réels",
        "date": (manifest or {}).get("date") or plan.get("debut"),
        "sujet": meta.get("sujet"),
        "n_citoyens": meta.get("n_citoyens"),
        "tours": tours,
        "cout_total_usd": (manifest or {}).get("cout_total_usd"),
        "runs": progress,
        "runs_prevus": sorted(plan.get("runs", {})) or sorted(progress),
    }


def _pilot_detail(d: Path) -> dict:
    summary = _pilot_summary(d)
    manifest = _read_json(d / "manifest.json") or {}
    plan = _read_json(d / "plan.json") or {}
    citizens = _read_json(d / "citoyens.json") or []
    runs: dict[str, dict] = {}
    for f in sorted(d.glob("*.rounds.jsonl")):
        run_id = f.name.removesuffix(".rounds.jsonl")
        rounds = _read_jsonl(f)
        per_round, agents = [], {}
        for r in rounds:
            tally = Counter(x["vote"] for x in r["responses"])
            per_round.append({
                "tour": r["round_num"], **{v: tally.get(v, 0) for v in VOTES},
                "manquantes": len(r["failures"]),
            })  # fmt: skip
            for x in r["responses"]:
                a = agents.setdefault(str(x["agent_id"]), {"votes": {}, "convictions": {}})
                a["votes"][str(r["round_num"])] = x["vote"]
                a["convictions"][str(r["round_num"])] = x["conviction_score"]
                a["position"] = x["position"]
                a["argument"] = (x.get("arguments") or [""])[0]
                a["tour_position"] = r["round_num"]
            for x in r["failures"]:
                a = agents.setdefault(str(x["agent_id"]), {"votes": {}, "convictions": {}})
                a["votes"][str(r["round_num"])] = None
        run_meta = manifest.get("runs", {}).get(run_id, {})
        models = plan.get("runs", {}).get(run_id)
        label = run_meta.get("modele") or (
            models[0]
            if models and len(models) == 1
            else "mixte"
            if models
            else run_id.removeprefix("homogene_")  # passe lancée avant plan.json : le fournisseur
        )
        runs[run_id] = {
            "modele": label,
            "tours": per_round,
            "agents": agents,
            "affectation": run_meta.get("affectation"),
            "cout_usd": run_meta.get("cout_usd"),
            "duree_s": run_meta.get("duree_s"),
        }
    return {
        **summary,
        "question": manifest.get("question") or plan.get("question"),
        "temperature": manifest.get("temperature"),
        "mode_vote": manifest.get("mode_vote"),
        "prompt_version": manifest.get("prompt_version"),
        "indisponibles": manifest.get("indisponibles") or plan.get("indisponibles") or {},
        "citoyens": citizens,
        "detail_runs": runs,
        "resume": _read_json(d / "resume.json"),
    }


def _programme_class(statut: str) -> str:
    """Regroupe les statuts détaillés de data/programmes/manifest.json en quatre classes."""
    s = statut.casefold()
    if "pas de programme 2027" in s or "programme 2022" in s:
        return "Pas de programme 2027 publié (ancien programme)"
    if "complet" in s:
        return "Programme 2027 complet"
    if any(k in s for k in ("en ligne", "partiel", "propositions", "projet", "synthétique")):
        return "Programme en ligne ou partiel"
    return "Texte court (vision, manifeste, dépliant, discours)"


# --- populations -------------------------------------------------------------------------


def _load_citizens(path: Path) -> list[Citizen]:
    with path.open(encoding="utf-8") as fh:
        return [Citizen.model_validate(json.loads(line)) for line in fh if line.strip()]


def _population(paths: ProjectPaths, name: str) -> tuple[Path, list[Citizen]]:
    d = _child(paths.populations, name)
    return d, _cached(d / "citoyens.jsonl", "citizens", _load_citizens)


def _distribution(citizens: list[Citizen], field: Callable[[Citizen], str | None]) -> list[dict]:
    counts = Counter(v for v in (field(c) for c in citizens) if v)
    return [{"modalite": k, "effectif": n} for k, n in counts.most_common()]


def _ordered(citizens: list[Citizen], key: str, order: tuple[str, ...]) -> list[dict]:
    counts = Counter(profile_groups(c)[key] for c in citizens)
    return [{"modalite": k, "effectif": counts.get(k, 0)} for k in order]


def _attr(c: Citizen, rubrique: str, prefix: str) -> str | None:
    for label, value in c.attributs.get(rubrique, {}).items():
        if label.startswith(prefix):
            return re.sub(r"\s*\(\d[0-9A-Z]*\)\s*$", "", value)
    return None


def _population_summary(paths: ProjectPaths, name: str, champ: str) -> dict:
    d, citizens = _population(paths, name)
    manifest = _read_json(d / "manifest.json") or {}
    scope = [c for c in citizens if c.electeur] if champ == "electeurs" else citizens
    ages = Counter(_age_band(c.age) for c in scope)
    relations = Counter(link.relation for c in scope for link in c.liens_familiaux)
    return {
        "nom": name,
        "champ": champ,
        "effectifs": manifest.get("effectifs", {}),
        "ecarts": manifest.get("ecart_au_recensement_variation_totale", {}),
        "n": len(scope),
        "age": [{"modalite": label, "effectif": ages.get(label, 0)} for label, _, _ in _AGE_BANDS]
        if champ == "electeurs"
        else [{"modalite": "0-17 ans", "effectif": sum(1 for c in scope if c.age < 18)}]
        + [{"modalite": label, "effectif": ages.get(label, 0)} for label, _, _ in _AGE_BANDS],
        "sexe": _distribution(scope, lambda c: profile_groups(c)["sexe"]),
        "diplome": _distribution(scope, lambda c: _attr(c, "etudes", "Diplôme")),
        "diplome_groupe": _ordered(
            scope, "diplome", ("sans diplôme ou brevet", "CAP, BEP ou bac", "supérieur")
        ),
        "activite": _distribution(scope, lambda c: profile_groups(c)["activite"]),
        "groupe_social": _distribution(
            scope, lambda c: _attr(c, "travail", "Groupe socioprofessionnel")
        ),
        "region": _distribution(scope, lambda c: _attr(c, "territoire", "Région")),
        "statut_conjugal": _distribution(
            scope, lambda c: _attr(c, "menage_famille", "Statut conjugal")
        ),
        "logement": _distribution(scope, lambda c: _attr(c, "logement", "Statut d'occupation")),
        "liens_familiaux": [{"modalite": k, "effectif": n} for k, n in relations.most_common()],
    }


# --- médias ------------------------------------------------------------------------------


def _articles(paths: ProjectPaths) -> list[dict]:
    path = paths.medias / "articles.jsonl"
    return _cached(path, "articles", _read_jsonl) if path.exists() else []


# --- routeur -----------------------------------------------------------------------------


def build_project_router(paths: ProjectPaths | None = None) -> APIRouter:
    paths = paths or ProjectPaths()
    router = APIRouter(prefix="/api", tags=["projet"])

    @router.get("/vue-ensemble")
    def overview() -> dict:
        pilots = [_pilot_summary(d) for d in _pilot_dirs(paths)]
        real = [p for p in pilots if p["mode"] == "appels réels"]
        pops = []
        if paths.populations.exists():
            for d in sorted(paths.populations.iterdir()):
                m = _read_json(d / "manifest.json") if d.is_dir() else None
                if m:
                    pops.append({"nom": d.name, **m.get("effectifs", {})})
        programmes = _read_json(paths.programmes / "manifest.json") or []
        statuts = Counter(_programme_class(p.get("statut_programme", "")) for p in programmes)
        runs = (
            sorted((paths.medias / "runs").glob("*.json"))
            if (paths.medias / "runs").exists()
            else []
        )
        last_run = _read_json(runs[-1]) if runs else None
        return {
            "populations": pops,
            "programmes": {"candidats": len(programmes), "par_statut": dict(statuts.most_common())},
            "medias": {
                "sources": len(load_catalog(paths.media_catalog)) if paths.media_catalog.exists() else 0,
                "articles": len(_articles(paths)),
                "derniere_collecte": last_run.get("collected_at") if last_run else None,
                "erreurs_derniere_collecte": len(last_run.get("errors", [])) if last_run else 0,
            },
            "pilotes": {
                "passes": len(pilots),
                "passes_reelles": len(real),
                "en_cours": [p["nom"] for p in pilots if p["statut"] == "en cours"],
                "cout_total_usd": round(sum(p["cout_total_usd"] or 0 for p in real), 4),
                "derniers": pilots[:5],
            },
            "syntheses": sorted(
                (f.stem for f in paths.pilots.glob("synthese_*.json")), reverse=True
            ) if paths.pilots.exists() else [],
        }  # fmt: skip

    @router.get("/pilotes")
    def pilots() -> list[dict]:
        return [_pilot_summary(d) for d in _pilot_dirs(paths)]

    @router.get("/pilotes/{nom}")
    def pilot(nom: str) -> dict:
        return _pilot_detail(_child(paths.pilots, nom))

    @router.get("/syntheses")
    def syntheses() -> list[str]:
        if not paths.pilots.exists():
            return []
        return sorted((f.stem for f in paths.pilots.glob("synthese_*.json")), reverse=True)

    @router.get("/syntheses/{nom}")
    def synthesis(nom: str) -> dict:
        return _read_json(_child(paths.pilots, f"{nom}.json", is_dir=False))

    @router.get("/resultats/societe")
    def society_results() -> dict:
        data = _read_json(paths.society_results)
        if data is None:
            raise HTTPException(404, "lancer python -m scripts.export_results_page")
        return data

    @router.get("/populations")
    def populations() -> list[dict]:
        if not paths.populations.exists():
            return []
        out = []
        for d in sorted(paths.populations.iterdir()):
            m = _read_json(d / "manifest.json") if d.is_dir() else None
            if m:
                out.append(
                    {"nom": d.name, "genere_le": m.get("genere_le"), **m.get("effectifs", {})}
                )
        return out

    @router.get("/populations/{nom}")
    def population(
        nom: str, champ: str = Query("electeurs", pattern="^(electeurs|ensemble)$")
    ) -> dict:
        return _population_summary(paths, nom, champ)

    @router.get("/populations/{nom}/citoyens")
    def citizens(
        nom: str,
        electeur: bool | None = None,
        sexe: str | None = None,
        tranche_age: str | None = None,
        diplome: str | None = None,
        q: str | None = Query(None, max_length=80),
        offset: int = Query(0, ge=0),
        limit: int = Query(20, ge=1, le=100),
    ) -> dict:
        _, people = _population(paths, nom)
        by_id = {c.citizen_id: c for c in people}
        selected = []
        needle = (q or "").casefold()
        for c in people:
            g = profile_groups(c)
            if electeur is not None and c.electeur != electeur:
                continue
            if (sexe and g["sexe"] != sexe) or (tranche_age and g["tranche_age"] != tranche_age):
                continue
            if diplome and g["diplome"] != diplome:
                continue
            if needle:
                text = " ".join(v for values in c.attributs.values() for v in values.values())
                if needle not in text.casefold():
                    continue
            selected.append(c)
        page = selected[offset : offset + limit]
        return {
            "total": len(selected),
            "citoyens": [
                {"id": c.citizen_id, "age": c.age, "electeur": c.electeur, **profile_groups(c),
                 "region": _attr(c, "territoire", "Région"), "recit": render_recit(c, by_id),
                 "fiche": render_fiche(c, by_id)}
                for c in page
            ],
        }  # fmt: skip

    @router.get("/programmes")
    def programmes() -> list[dict]:
        entries = _read_json(paths.programmes / "manifest.json") or []
        return [
            {
                "slug": e.get("slug"), "candidat": e.get("candidat"), "parti": e.get("parti"),
                "titre": e.get("titre"), "date": e.get("date_document"),
                "statut": e.get("statut_programme"), "note": e.get("note", ""),
                "caracteres": e.get("caracteres", 0), "documents": len(e.get("documents", [])),
                "sources": [d["url"] for d in e.get("documents", [])][:5],
            }
            for e in entries
        ]  # fmt: skip

    @router.get("/medias")
    def medias() -> dict:
        catalog = load_catalog(paths.media_catalog) if paths.media_catalog.exists() else []
        articles = _articles(paths)
        per_media = Counter(a["media"] for a in articles)
        latest: dict[str, str] = {}
        for a in articles:
            if a.get("published") and a["published"] > latest.get(a["media"], ""):
                latest[a["media"]] = a["published"]
        runs = (
            sorted((paths.medias / "runs").glob("*.json"))
            if (paths.medias / "runs").exists()
            else []
        )
        history = []
        for f in runs[-30:]:
            r = _read_json(f) or {}
            history.append({"collecte": r.get("collected_at"), "nouveaux": r.get("new_items", 0),
                            "erreurs": r.get("errors", [])})  # fmt: skip
        familles = Counter()
        for m in catalog:
            familles[m.famille] += per_media.get(m.slug, 0)
        return {
            "sources": [
                {"slug": m.slug, "nom": m.nom, "famille": m.famille, "ligne": m.ligne, "role": m.role,
                 "payant": m.payant, "articles": per_media.get(m.slug, 0),
                 "dernier_article": latest.get(m.slug)}
                for m in catalog
            ],
            "par_famille": [{"modalite": k, "effectif": n} for k, n in familles.most_common()],
            "collectes": history,
            "total_articles": len(articles),
        }  # fmt: skip

    @router.get("/medias/articles")
    def articles(
        famille: str | None = None,
        role: str | None = None,
        media: str | None = None,
        q: str | None = Query(None, max_length=80),
        limit: int = Query(50, ge=1, le=200),
    ) -> list[dict]:
        needle = (q or "").casefold()
        selected = [
            a for a in _articles(paths)
            if (not famille or a.get("famille") == famille)
            and (not role or a.get("role") == role)
            and (not media or a.get("media") == media)
            and (not needle or needle in (a.get("title", "") + " " + a.get("summary", "")).casefold())
        ]  # fmt: skip
        # Certains flux annoncent des articles à paraître : on les classe à leur date de collecte.
        selected.sort(
            key=lambda a: min(
                a.get("published") or a.get("collected_at") or "", a.get("collected_at") or "~"
            ),
            reverse=True,
        )
        return [
            {k: a.get(k) for k in ("media", "media_nom", "famille", "title", "link", "published")}
            | {"summary": (a.get("summary") or "")[:280]}
            for a in selected[:limit]
        ]

    return router
