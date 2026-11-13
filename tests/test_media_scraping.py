"""Offline tests for the media feed collector (no network)."""

from __future__ import annotations

import json
from datetime import UTC, datetime

import pytest
from src.scraping.media import Media, collect, load_catalog, parse_feed

RSS = b"""<?xml version="1.0" encoding="UTF-8"?>
<rss version="2.0"><channel><title>Test</title>
<item><title>R&#233;forme des retraites : le vote</title>
<link>https://example.org/a1</link>
<pubDate>Fri, 13 Nov 2026 16:30:00 +0100</pubDate>
<description><![CDATA[<p>Le texte <b>adopt\xc3\xa9</b> &amp; contest\xc3\xa9.</p>]]></description></item>
<item><title>Deuxi\xc3\xa8me article</title><link>https://example.org/a2</link></item>
</channel></rss>"""

ATOM = b"""<?xml version="1.0" encoding="utf-8"?>
<feed xmlns="http://www.w3.org/2005/Atom"><title>T</title>
<entry><title>Atom item</title><link rel="alternate" href="https://example.org/b1"/>
<updated>2026-11-13T10:00:00Z</updated><summary>R\xc3\xa9sum\xc3\xa9</summary></entry>
</feed>"""


def test_parse_rss_cleans_html_and_dates():
    items = parse_feed(RSS, "test")
    assert [i.link for i in items] == ["https://example.org/a1", "https://example.org/a2"]
    assert items[0].title == "Réforme des retraites : le vote"
    assert items[0].summary == "Le texte adopté & contesté."
    assert items[0].published == "2026-11-13T15:30:00+00:00"
    assert items[1].published is None
    assert len({i.item_id for i in items}) == 2


def test_parse_atom_reads_href_links():
    (item,) = parse_feed(ATOM, "atom")
    assert item.link == "https://example.org/b1"
    assert item.published == "2026-11-13T10:00:00+00:00"
    assert item.summary == "Résumé"


def test_parse_refuses_xml_entities():
    evil = b'<?xml version="1.0"?><!DOCTYPE r [<!ENTITY a "x">]><rss><channel/></rss>'
    with pytest.raises(ValueError):
        parse_feed(evil, "evil")


def test_collect_is_incremental_and_survives_errors(tmp_path):
    medias = [
        Media(slug="ok", nom="OK", flux="https://ok/feed", famille="test"),
        Media(slug="ko", nom="KO", flux="https://ko/feed", famille="test"),
    ]

    def fake_fetch(url: str) -> bytes:
        if "ko" in url:
            raise OSError("boom")
        return RSS

    when = datetime(2026, 11, 13, 18, 0, tzinfo=UTC)
    first = collect(medias, tmp_path, fetcher=fake_fetch, delay=0, now=when)
    second = collect(medias, tmp_path, fetcher=fake_fetch, delay=0, now=when.replace(hour=19))
    assert first["new_items"] == 2
    assert second["new_items"] == 0
    assert first["errors"] == ["ko"]
    lines = (tmp_path / "articles.jsonl").read_text(encoding="utf-8").splitlines()
    assert len(lines) == 2
    assert json.loads(lines[0])["famille"] == "test"
    assert len(list((tmp_path / "runs").glob("*.json"))) == 2


def test_catalogue_is_valid():
    medias = load_catalog()
    assert len(medias) >= 80
    assert all(m.flux.startswith("https://") for m in medias)
    assert {"fact_checking", "satire", "reference", "partisan"} <= {m.role for m in medias}
