"""Profils de citoyens construits à partir de ménages réels du recensement.

Chaque citoyen garde les codes INSEE d'origine, leurs libellés, ses liens familiaux dans le
ménage (conjoint, parents, enfants, frères et sœurs, grands-parents...) et la liste des
attributs qui restent à apparier depuis d'autres enquêtes (revenu, patrimoine, religion,
orientation politique...). Aucun attribut n'est inventé : ce qui ne vient pas du recensement
est laissé vide et listé dans ``a_apparier``.
"""

from __future__ import annotations

from collections import Counter
from itertools import combinations

from pydantic import BaseModel, ConfigDict

from src.population.census import MARGINAL_VARS, CensusSample, Row, total_variation

#: Variables du recensement retenues dans le profil, par rubrique.
PROFILE_VARS: dict[str, tuple[str, ...]] = {
    "identite": ("SEXE", "AGEREV", "INATC", "IMMI", "INAI", "ORIDT"),
    "territoire": ("REGION", "DEPT", "CANTVILLE", "ARM", "CATIRIS", "METRODOM"),
    "menage_famille": ("STAT_CONJ", "COUPLE", "LPRM", "TYPMR", "MODV", "INPER", "NENFR", "NE17FR"),
    "etudes": ("DIPL", "ETUD"),
    "travail": ("TACT", "STAT_GSEC", "GS", "EMPL", "STATR", "TP", "NA17", "ILT", "TRANS"),
    "logement": ("STOCD", "HLML", "TYPL", "NBPI", "SURF", "VOIT", "ANEMR"),
}

#: Attributs du profil de vie (RESEARCH_DESIGN.md, section 5.1) absents du recensement.
A_APPARIER: tuple[str, ...] = (
    "revenu",
    "patrimoine",
    "religion",
    "orientation_politique",
    "vote_2022",
    "personnalite",
    "sante",
    "evenements_de_vie",
    "reseau_hors_menage",
)

_EMPTY = {"Z", "ZZ", "ZZZ", "ZZZZZ", "ZZZZZZZZZ"}

_GENDERED = {
    "conjoint": ("conjoint", "conjointe"),
    "parent": ("père", "mère"),
    "enfant": ("fils", "fille"),
    "frere_soeur": ("frère", "sœur"),
    "grand_parent": ("grand-père", "grand-mère"),
    "petit_enfant": ("petit-fils", "petite-fille"),
    "beau_parent": ("beau-père", "belle-mère"),
    "gendre_bru": ("gendre", "belle-fille"),
    "autre_parent": ("autre membre de la famille", "autre membre de la famille"),
    "colocataire": ("colocataire", "colocataire"),
}


class FamilyLink(BaseModel):
    model_config = ConfigDict(frozen=True)

    cible: str
    relation: str  # clé neutre : conjoint, parent, enfant, frere_soeur...
    libelle: str  # forme genrée selon le sexe de la cible : père, mère, fils...


class Citizen(BaseModel):
    model_config = ConfigDict(frozen=True)

    citizen_id: str
    menage_id: str
    age: int
    electeur: bool
    poids: float
    attributs: dict[str, dict[str, str]]
    codes: dict[str, str]
    liens_familiaux: tuple[FamilyLink, ...] = ()
    a_apparier: tuple[str, ...] = A_APPARIER


_DIPLOMES = {
    "sans diplôme ou brevet": {"01", "02", "03", "11", "12"},
    "CAP, BEP ou bac": {"13", "14", "15"},
    "supérieur": {"16", "17", "18", "19"},
}
_ACTIVITE = {
    "11": "en emploi",
    "12": "au chômage",
    "21": "retraité",
    "22": "étudiant",
    "24": "au foyer",
    "25": "autre inactif",
}


def profile_groups(citizen: Citizen) -> dict[str, str]:
    """Groupes larges utilisés pour les quotas et les tableaux d'analyse."""
    age = citizen.age
    tranche = "18-34 ans" if age < 35 else "35-59 ans" if age < 60 else "60 ans et plus"
    dipl = citizen.codes.get("DIPL", "")
    diplome = next((g for g, codes in _DIPLOMES.items() if dipl in codes), "inconnu")
    return {
        "sexe": "femme" if citizen.codes.get("SEXE") == "2" else "homme",
        "tranche_age": tranche,
        "diplome": diplome,
        "activite": _ACTIVITE.get(citizen.codes.get("TACT", ""), "inconnu"),
        "statut_logement": "propriétaire" if citizen.codes.get("STOCD") == "10" else "autre",
    }


def _family_links(members: list[Row], ids: list[str]) -> dict[str, list[FamilyLink]]:
    links: dict[str, list[FamilyLink]] = {i: [] for i in ids}

    def add(a: int, b: int, rel_b_for_a: str, rel_a_for_b: str) -> None:
        """Record that b is ``rel_b_for_a`` of a, and a is ``rel_a_for_b`` of b."""
        if any(link.cible == ids[b] for link in links[ids[a]]):
            return
        for src, dst, rel in ((a, b, rel_b_for_a), (b, a, rel_a_for_b)):
            female = members[dst].get("SEXE") == "2"
            label = _GENDERED[rel][1 if female else 0]
            links[ids[src]].append(FamilyLink(cible=ids[dst], relation=rel, libelle=label))

    # 1. Liens à l'intérieur de chaque famille (NUMF) : couple, parents-enfants, fratrie.
    families: dict[str, list[int]] = {}
    for i, m in enumerate(members):
        if m.get("NUMF") in ("1", "2"):
            families.setdefault(m["NUMF"], []).append(i)
    for idx in families.values():
        adults = [i for i in idx if members[i].get("LIENF") in ("1", "2")]
        kids = [i for i in idx if members[i].get("LIENF") == "3"]
        if len(adults) == 2:
            add(adults[0], adults[1], "conjoint", "conjoint")
        for a in adults:
            for k in kids:
                add(a, k, "enfant", "parent")
        for x, y in combinations(kids, 2):
            add(x, y, "frere_soeur", "frere_soeur")

    # 2. Liens entre familles, via le lien à la personne de référence du ménage (LPRM).
    refs = [i for i, m in enumerate(members) if m.get("LPRM") == "1"]
    if refs:
        r = refs[0]
        spouses = [i for i, m in enumerate(members) if m.get("LPRM") == "2"]
        children = [i for i, m in enumerate(members) if m.get("LPRM") == "3"]
        for i, m in enumerate(members):
            code = m.get("LPRM")
            if code == "3":
                add(r, i, "enfant", "parent")
            elif code == "4":
                for g in (r, *spouses):
                    add(g, i, "petit_enfant", "grand_parent")
            elif code == "5":
                add(r, i, "parent", "enfant")
                for s in spouses:
                    add(s, i, "beau_parent", "gendre_bru")
                for c in children:
                    add(c, i, "grand_parent", "petit_enfant")
            elif code == "6":
                add(r, i, "autre_parent", "autre_parent")
            elif code in ("7", "8"):
                for j in range(len(members)):
                    if j != i:
                        add(i, j, "colocataire", "colocataire")
    return links


def build_citizens(
    households: list[list[Row]],
    modalities: dict[str, dict[str, str]],
    var_labels: dict[str, str],
) -> list[Citizen]:
    citizens: list[Citizen] = []
    for h, members in enumerate(households, start=1):
        menage_id = f"M{h:05d}"
        ids = [f"{menage_id}-{p:02d}" for p in range(1, len(members) + 1)]
        links = _family_links(members, ids)
        for cid, row in zip(ids, members, strict=True):
            attributs: dict[str, dict[str, str]] = {}
            for rubrique, variables in PROFILE_VARS.items():
                values = {}
                for var in variables:
                    code = row.get(var, "")
                    if not code or code in _EMPTY:
                        continue
                    values[var_labels.get(var, var)] = modalities.get(var, {}).get(code, code)
                attributs[rubrique] = values
            age = int(row.get("AGEREV") or 0)
            citizens.append(
                Citizen(
                    citizen_id=cid,
                    menage_id=menage_id,
                    age=age,
                    electeur=row.get("INATC") == "1" and age >= 18,
                    poids=float(row.get("IPONDI") or 0),
                    attributs=attributs,
                    codes={k: v for k, v in row.items() if v not in _EMPTY},
                    liens_familiaux=tuple(links[cid]),
                )
            )
    return citizens


def compare_marginals(citizens: list[Citizen], sample: CensusSample) -> dict[str, dict[str, float]]:
    """Distance de variation totale entre l'échantillon et le recensement, par variable.

    Les ménages étant tirés proportionnellement à leur poids, l'échantillon est
    auto-pondéré : on compare des effectifs bruts à des totaux pondérés.
    """
    report: dict[str, dict[str, float]] = {}
    for var in MARGINAL_VARS:
        all_counts = Counter(c.codes.get(var, "Z") for c in citizens)
        voter_counts = Counter(c.codes.get(var, "Z") for c in citizens if c.electeur)
        census = {
            k if k not in _EMPTY else "Z": v for k, v in sample.marginals.get(var, {}).items()
        }
        voters = {
            k if k not in _EMPTY else "Z": v for k, v in sample.voter_marginals.get(var, {}).items()
        }
        report[var] = {
            "ensemble": round(total_variation(dict(all_counts), census), 4),
            "electeurs": round(total_variation(dict(voter_counts), voters), 4),
        }
    return report
