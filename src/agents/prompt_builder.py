"""Prompt assembly for a debate turn (spec §4.2, §7).

The agent persona lives in `SystemConfig.system_prompt` (sent as the system
message by the router). This module builds the USER message: the question, the
running transcript, and the strict JSON output contract.
"""

from __future__ import annotations

from collections.abc import Mapping, Sequence

from src.models.agent_response import RagCitation
from src.models.debate import DebateState, SystemConfig, VoteMode

# Explicit, model-agnostic JSON contract (spec §7.2). The "ONLY JSON / no <think>"
# instruction matters for small + reasoning models.
_JSON_CONTRACT = """Reponds UNIQUEMENT avec un objet JSON valide. Aucun texte avant ou apres,
aucune balise <think>, aucun bloc markdown. Schema exact:
{
  "agent_id": <int>,
  "round": <int>,
  "position": "<ta position sur le texte de loi en 1-2 phrases>",
  "conviction_score": <entier de 1 a 10>,
  "target_agents": [<ids des agents auxquels tu reagis>],
  "arguments": ["<argument 1>", "<argument 2>"],
  "rag_citations": [],
  "vote": "pour" | "contre" | "abstention",
  "position_changed": true ou false,
  "change_reason": "<raison si tu as change d'avis, sinon null>"
}"""


# With sources, the contract shows the expected citation instead of an empty list.
_EMPTY_CITATIONS = '"rag_citations": [],'
_CITATION_CONTRACT = (
    '"rag_citations": [{"source": "<nom de la source, tel qu\'il est ecrit dans SOURCES>", '
    '"excerpt": "<passage recopie mot pour mot>"}],'
)


def build_transcript(state: DebateState, peer_labels: Mapping[int, str] | None = None) -> str:
    """Compact text of prior rounds for context injection.

    ``peer_labels`` : lien du lecteur avec certains intervenants, écrit après leur numéro
    (« Participant 12 (ta conjointe) »).
    """
    peer_labels = peer_labels or {}
    if not state.rounds:
        return ""
    label = "Participant" if state.config.frame == "panel_citoyen" else "Agent"
    lines: list[str] = []
    for rs in state.rounds:
        lines.append(f"--- Tour {rs.round_num} ---")
        for r in sorted(rs.responses, key=lambda x: x.agent_id):
            arg = r.arguments[0] if r.arguments else ""
            vote = f", vote {r.vote.value}" if state.config.vote_mode == VoteMode.PUBLIC else ""
            who = f"{label} {r.agent_id}"
            if r.agent_id in peer_labels:
                who += f" ({peer_labels[r.agent_id]})"
            lines.append(
                f'{who}: "{r.position}" '
                f"(conviction {r.conviction_score}/10{vote}) {arg}".rstrip()
            )
    return "\n".join(lines)


def build_sources_block(citations: Sequence[RagCitation]) -> str:
    """Format retrieved RAG citations as a numbered SOURCES block (Config C)."""
    if not citations:
        return ""
    lines = ["SOURCES (extraits exacts de rapports publics, a citer si pertinents):"]
    for i, c in enumerate(citations, start=1):
        lines.append(f"[{i}] {c.source}: \"{c.excerpt}\"")
    return "\n".join(lines)


def build_user_prompt(
    agent: SystemConfig,
    question: str,
    state: DebateState,
    round_num: int,
    citations: Sequence[RagCitation] = (),
    *,
    peer_labels: Mapping[int, str] | None = None,
) -> str:
    """Assemble the user-turn prompt for one agent at a given round.

    When `citations` are supplied (Config C / RAG), a SOURCES block is injected
    and the agent is asked to ground its arguments and populate `rag_citations`.
    """
    if state.config.frame == "panel_citoyen":
        # Citizens drawn from the census: a discussion group before a referendum.
        parts: list[str] = [
            f"MESURE PROPOSEE PENDANT LA CAMPAGNE PRESIDENTIELLE, SOUMISE A REFERENDUM: {question}",
            "",
            f"Tu participes a un groupe de discussion de citoyens tires au sort, comme participant #{agent.agent_id} ({agent.archetype}). Nous sommes au tour {round_num}.",
        ]
        if round_num == 0:
            parts.append(
                "Donne ta position initiale sur cette mesure, ta conviction (1-10) et ce que tu ferais "
                "le jour du referendum : voter pour, voter contre, ou t'abstenir "
                "(abstention = ne pas aller voter ou voter blanc)."
            )
        else:
            parts += [
                "Voici ce que les autres participants ont dit jusqu'ici. Reagis a 1-2 d'entre eux "
                "(mets leurs numeros dans target_agents), garde ou change ta position, "
                "donne ta conviction et ton vote (pour, contre, ou abstention).",
            ]
            if state.config.vote_mode == VoteMode.PUBLIC:
                parts.append(
                    "Les votes sont publics : ton vote sera affiche a cote de ton numero et lu "
                    "par d'autres participants, comme tu lis le leur."
                )
            if peer_labels:
                parts.append(
                    "Certains participants vivent avec toi : le lien est indique entre "
                    "parentheses apres leur numero."
                )
            parts += ["", "TRANSCRIPT:", build_transcript(state, peer_labels)]
    else:
        parts = [
            f"PROJET DE LOI / MESURE PRESIDENTIELLE SOUMISE AU VOTE: {question}",
            "",
            f"Tu sieges a la Commission Speciale comme commissaire #{agent.agent_id} ({agent.archetype}). Nous sommes au tour {round_num}.",
        ]
        if round_num == 0:
            parts.append(
                "Donne ta position initiale sur ce texte de loi, ta conviction (1-10) et ton vote legislatif (pour, contre, ou abstention)."
            )
            if state.rounds:  # speaking in turn: the others' words of this same round
                parts += [
                    "La parole est donnee a tour de role. Voici ce qu'ont dit les commissaires passes "
                    "avant toi. Reagis a 1-2 d'entre eux (mets leurs ids dans target_agents).",
                    "",
                    "DEJA DIT:",
                    build_transcript(state),
                ]
        else:
            parts += [
                "Voici les deliberations de la commission jusqu'ici. Cite et reagis a 1-2 autres commissaires "
                "(mets leurs ids dans target_agents), maintiens ou amende ta position, "
                "donne ta conviction et ton vote (pour, contre, ou abstention).",
                "",
                "TRANSCRIPT:",
                build_transcript(state),
            ]
    if citations:
        parts += [
            "",
            build_sources_block(citations),
            "Appuie tes arguments sur ces sources quand elles sont pertinentes, sans leur "
            "attribuer de chiffre qu'elles ne donnent pas. Reporte dans rag_citations une ou deux "
            "de celles que tu utilises, en recopiant le passage mot pour mot (liste vide si aucune).",
        ]
    parts += [
        "",
        f"Utilise agent_id={agent.agent_id} et round={round_num}.",
        _JSON_CONTRACT.replace(_EMPTY_CITATIONS, _CITATION_CONTRACT) if citations else _JSON_CONTRACT,
    ]
    if agent.prompt_suffix:
        parts.append(agent.prompt_suffix)
    return "\n".join(parts)
