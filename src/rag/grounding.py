"""Check a model's citations against the passages it was given.

A model may cite a passage word for word, reword it, or invent it. The URL shown to a
reader must therefore come from the corpus, never from the model: each citation is
matched to a supplied passage, whose URL it inherits, and flagged ``verbatim`` or not.
A citation that matches nothing keeps no URL.
"""

from __future__ import annotations

import re
import unicodedata
from collections.abc import Sequence

from src.models.agent_response import RagCitation

_NOT_WORD = re.compile(r"[\W_]+")
_CUT = re.compile(r"\[?(?:\.\.\.|…)\]?")
# Shorter fragments (« 2023 », « la dette ») would match by chance.
_MIN_QUOTE_CHARS = 20


def _letters(text: str) -> str:
    """Letters and digits only, without accents: what a faithful copy must preserve."""
    folded = unicodedata.normalize("NFKD", text.lower())
    return _NOT_WORD.sub("", "".join(ch for ch in folded if not unicodedata.combining(ch)))


def _quotes(citation: RagCitation, passage: RagCitation) -> bool:
    parts = [p for p in map(_letters, _CUT.split(citation.excerpt)) if p]
    text = _letters(passage.excerpt)
    return sum(map(len, parts)) >= _MIN_QUOTE_CHARS and all(p in text for p in parts)


def _names(citation: RagCitation, passage: RagCitation) -> bool:
    cited, supplied = _letters(citation.source), _letters(passage.source)
    return len(cited) >= _MIN_QUOTE_CHARS and (cited in supplied or supplied in cited)


def ground_citations(
    cited: Sequence[RagCitation], supplied: Sequence[RagCitation]
) -> list[RagCitation]:
    """Citations with the URL of the passage they come from.

    - excerpt found word for word in a passage: that passage's source and URL, verbatim;
    - otherwise, source name found: its URL, but the excerpt is flagged as reworded;
    - otherwise: no URL, flagged as not found.
    """
    grounded = []
    for citation in cited:
        quoted = next((p for p in supplied if _quotes(citation, p)), None)
        origin = quoted or next((p for p in supplied if _names(citation, p)), None)
        grounded.append(
            citation.model_copy(
                update={
                    "source": origin.source if origin else citation.source,
                    "url": origin.url if origin else None,
                    "verbatim": quoted is not None,
                }
            )
        )
    return grounded
