"""Sourced corpus: page excerpts, exact-quote check, URL carried into the citations.

The check against the PDFs themselves needs the network: ``scripts/verify_corpus.py``.
"""

import hashlib
import json
import re

import pytest
from scripts.verify_corpus import check, is_quoted
from src.config_loader import build_debate_config, load_topics
from src.models.agent_response import RagCitation
from src.models.debate import SystemConfig
from src.orchestrator import DebateOrchestrator
from src.rag import Document, Excerpt, RagPipeline, chunk_document, ground_citations, load_corpus
from src.rag.corpus import CORPUS_DIR, _parse_frontmatter, parse_excerpts
from src.router.base import CompletionResult

BODY = """## p. 12

Le solde serait
négatif en 2030.

## p. 40

Second passage [...] coupé.
"""


def _doc(doc_id="cor", *, pages=((12, "Le solde du système de retraite serait négatif en 2030."),),
         topics=("L1",), url="https://exemple.fr/rapport.pdf", sha256=None):
    excerpts = tuple(Excerpt(page=p, text=t) for p, t in pages)
    return Document(
        doc_id=doc_id, source="COR", title="Rapport annuel", text=" ".join(t for _, t in pages),
        topics=topics, url=url, sha256=sha256, excerpts=excerpts,
    )  # fmt: skip


class TestExcerpts:
    def test_pages_and_text_are_read_from_headings(self):
        assert parse_excerpts(BODY) == (
            Excerpt(page=12, text="Le solde serait négatif en 2030."),
            Excerpt(page=40, text="Second passage [...] coupé."),
        )

    def test_free_text_has_no_excerpt(self):
        assert parse_excerpts("Un texte sans page.") == ()

    def test_a_chunk_never_mixes_two_pages(self):
        doc = _doc(pages=((3, "retraite " * 80), (9, "court passage")))
        chunks = chunk_document(doc, max_chars=200, overlap=40)
        assert [c.page for c in chunks][-1] == 9 and len(chunks) > 2
        assert all("court" not in c.text for c in chunks if c.page == 3)
        assert {c.url for c in chunks} == {doc.url}


class TestExactQuote:
    PAGE = "Le système de retraite serait défi-\ncitaire de 0,2 % du PIB en 2030, selon l\u2019hypothèse\nretenue."

    def test_ignores_what_pdf_extraction_loses(self):
        assert is_quoted("Le système de retraite serait déficitaire de 0,2 % du PIB en 2030, "
                         "selon l'hypothèse retenue.", self.PAGE)  # fmt: skip

    def test_cut_must_keep_the_order(self):
        assert is_quoted("Le système de retraite [...] l'hypothèse retenue.", self.PAGE)
        assert not is_quoted("l'hypothèse retenue [...] Le système de retraite", self.PAGE)

    @pytest.mark.parametrize("altered", ["de 0,3 % du PIB en 2030", "systeme de retraite", "[...]"])
    def test_rejects_a_changed_figure_accent_or_empty_quote(self, altered):
        assert not is_quoted(altered, self.PAGE)

    def test_check_reports_wrong_digest_and_missing_passage(self, tmp_path):
        pdf = tmp_path / "rapport.pdf"
        pdf.write_bytes(b"%PDF-1.7")
        good = hashlib.sha256(pdf.read_bytes()).hexdigest()
        text = _doc().excerpts[0].text
        assert check(_doc(sha256=good), pdf, lambda _pdf, page: text if page == 12 else "") == []
        problems = check(_doc(sha256="0" * 64), pdf, lambda _pdf, _page: "autre page")
        assert len(problems) == 2 and "p. 12" in problems[1]


class TestGrounding:
    SUPPLIED = (
        RagCitation(source="COR — Rapport annuel, p. 12", url="https://exemple.fr/cor.pdf#page=12",
                    excerpt="Le solde du système de retraite serait négatif en 2030."),
        RagCitation(source="RTE — Bilan prévisionnel, p. 7", url="https://exemple.fr/rte.pdf#page=7",
                    excerpt="La consommation d'électricité atteindrait 580 TWh en 2035."),
    )  # fmt: skip

    def _one(self, source, excerpt, **extra):
        return ground_citations([RagCitation(source=source, excerpt=excerpt, **extra)], self.SUPPLIED)[0]

    def test_exact_quote_gets_the_source_and_url_of_its_passage(self):
        cite = self._one("[1]", "le solde du systeme de retraite serait négatif")
        assert cite.verbatim is True
        assert (cite.source, cite.url) == (self.SUPPLIED[0].source, self.SUPPLIED[0].url)

    def test_reworded_quote_keeps_the_url_but_is_flagged(self):
        cite = self._one("RTE — Bilan prévisionnel, p. 7", "La demande va beaucoup augmenter")
        assert cite.verbatim is False and cite.url == self.SUPPLIED[1].url

    def test_invented_citation_loses_any_url(self):
        cite = self._one("OFCE", "Le coût serait de 42 milliards d'euros.", url="https://faux.fr")
        assert cite.verbatim is False and cite.url is None

    def test_a_short_fragment_proves_nothing(self):
        assert self._one("OFCE", "en 2030").verbatim is False


async def test_debate_hands_over_topic_passages_and_grounds_the_answers():
    rag = RagPipeline.build()
    rag.index_corpus([_doc(), _doc("rte", pages=((7, "Le réseau électrique en 2035."),), topics=("L2",))])
    prompts = []

    class Router:
        async def complete(self, agent, prompt, *, temperature, max_tokens, json_mode=True):
            prompts.append(prompt)
            content = json.dumps({
                "position": "p", "conviction_score": 6, "vote": "pour",
                "rag_citations": [
                    {"source": "COR", "excerpt": "Le solde du système de retraite serait négatif",
                     "url": "https://invente.fr"},
                    {"source": "sans extrait"}, "texte libre"],
            })  # fmt: skip
            return CompletionResult(agent_id=agent.agent_id, model="fake", content=content)

    agent = SystemConfig(agent_id=1, archetype="A", provider="f", model="f/m", system_prompt="s")
    config = build_debate_config("L1", max_rounds=1, convergence_threshold=1, use_rag=True)
    state = await DebateOrchestrator(Router(), [agent], config, rag=rag).run()

    assert "COR — Rapport annuel, p. 12" in prompts[0] and "réseau électrique" not in prompts[0]
    assert '"rag_citations": [{"source"' in prompts[0]
    cites = state.rounds[0].responses[0].rag_citations  # malformed ones dropped, vote kept
    assert [(c.url, c.verbatim) for c in cites] == [("https://exemple.fr/rapport.pdf#page=12", True)]


class TestFrozenCorpus:
    def test_every_file_names_a_public_pdf_and_holds_only_page_excerpts(self):
        docs = load_corpus()
        assert len(docs) >= 6
        for doc in docs:
            assert doc.url and doc.url.startswith("https://"), doc.doc_id
            assert re.fullmatch(r"[0-9a-f]{64}", doc.sha256 or ""), doc.doc_id
            assert re.fullmatch(r"\d{4}-\d\d-\d\d", doc.date or ""), doc.doc_id
            assert re.fullmatch(r"\d{4}-\d\d-\d\d", doc.consulted_on or ""), doc.doc_id
            assert doc.topics and set(doc.topics) <= set(load_topics()), doc.doc_id
            assert doc.excerpts, doc.doc_id
            # No summary or comment outside the excerpts.
            _, body = _parse_frontmatter((CORPUS_DIR / f"{doc.doc_id}.md").read_text())
            assert body.startswith("## p. "), doc.doc_id

    def test_excerpts_fit_in_one_chunk(self):
        for doc in load_corpus():
            assert len(chunk_document(doc)) == len(doc.excerpts), doc.doc_id

    @pytest.mark.parametrize("topic", ["L1", "L2", "L3", "L4", "L5"])
    def test_each_bill_retrieves_its_own_sources_with_a_page_url(self, topic):
        pipe = RagPipeline.build()
        pipe.index_corpus()
        cites = pipe.retrieve(load_topics()[topic], top_k=6, topic=topic)
        assert len(cites) == 6
        urls = {d.url for d in load_corpus() if topic in d.topics}
        for cite in cites:
            url, page = cite.url.split("#page=")
            assert url in urls and cite.source.endswith(f", p. {page}")
