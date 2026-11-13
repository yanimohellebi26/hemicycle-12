"""Collecte des flux RSS/Atom des médias du catalogue ``config/medias.yaml``.

Corpus B de PLAN.md (écosystème médiatique), source des futurs agents journalistes.
La collecte est incrémentale : chaque passage n'ajoute que les articles inédits,
identifiés par l'empreinte de leur URL (ou de leur titre à défaut). Seuls les
titres, chapôs et métadonnées publiés dans les flux sont stockés, sous ``data/medias/``
(dossier ignoré par git).
"""

from __future__ import annotations

import hashlib
import html
import json
import re
import time
import urllib.request
import xml.etree.ElementTree as ET
from collections.abc import Callable, Iterable
from datetime import UTC, datetime
from email.utils import parsedate_to_datetime
from http.cookiejar import CookieJar
from pathlib import Path

import yaml
from pydantic import BaseModel, ConfigDict

ROOT = Path(__file__).resolve().parents[2]
CATALOG_PATH = ROOT / "config" / "medias.yaml"
STORE_DIR = ROOT / "data" / "medias"
MAX_BYTES = 5_000_000
USER_AGENT = (
    "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) "
    "Chrome/130.0 Safari/537.36 Hemicycle12-research"
)

_TAG = re.compile(r"<[^>]+>")
_SPACES = re.compile(r"\s+")


class Media(BaseModel):
    """One outlet of the catalogue (extra descriptive fields are kept as-is)."""

    model_config = ConfigDict(frozen=True, extra="allow")

    slug: str
    nom: str
    flux: str
    famille: str
    ligne: str = ""
    role: str = ""
    payant: str = ""
    proprietaire: str = ""


class FeedItem(BaseModel):
    model_config = ConfigDict(frozen=True)

    item_id: str
    media: str
    title: str
    link: str = ""
    published: str | None = None
    summary: str = ""


def load_catalog(path: Path | None = None) -> list[Media]:
    data = yaml.safe_load((path or CATALOG_PATH).read_text(encoding="utf-8")) or {}
    medias = [Media(**entry) for entry in data.get("medias", [])]
    slugs = [m.slug for m in medias]
    duplicates = {s for s in slugs if slugs.count(s) > 1}
    if duplicates:
        raise ValueError(f"slugs en double dans le catalogue : {sorted(duplicates)}")
    return medias


def _localname(tag: str) -> str:
    return tag.rsplit("}", 1)[-1]


def _clean(text: str | None) -> str:
    if not text:
        return ""
    return _SPACES.sub(" ", html.unescape(_TAG.sub(" ", html.unescape(text)))).strip()


def _iso(text: str | None) -> str | None:
    if not text:
        return None
    text = text.strip()
    try:
        dt = parsedate_to_datetime(text)
    except (TypeError, ValueError):
        try:
            dt = datetime.fromisoformat(text.replace("Z", "+00:00"))
        except ValueError:
            return None
    if dt.tzinfo is None:
        dt = dt.replace(tzinfo=UTC)
    return dt.astimezone(UTC).isoformat()


def parse_feed(body: bytes, media_slug: str) -> list[FeedItem]:
    """Parse an RSS 2.0, RSS 1.0 (RDF) or Atom document into items."""
    if b"<!ENTITY" in body[:8192]:
        raise ValueError("flux refusé : déclaration d'entités XML")
    root = ET.fromstring(body.lstrip(b"\xef\xbb\xbf \t\r\n"))
    items: list[FeedItem] = []
    for el in root.iter():
        if _localname(el.tag) not in ("item", "entry"):
            continue
        fields: dict[str, str] = {}
        for child in el:
            name = _localname(child.tag)
            if name == "title" and "title" not in fields:
                fields["title"] = "".join(child.itertext())
            elif name == "link" and "link" not in fields:
                rel = child.get("rel", "alternate")
                if rel == "alternate":
                    fields["link"] = (child.get("href") or child.text or "").strip()
            elif name in ("pubDate", "published", "updated", "date") and "date" not in fields:
                fields["date"] = child.text or ""
            elif (
                name in ("description", "summary", "encoded", "content") and "summary" not in fields
            ):
                fields["summary"] = "".join(child.itertext())
        title = _clean(fields.get("title"))
        link = fields.get("link", "")
        if not title and not link:
            continue
        key = (link or title).encode("utf-8")
        items.append(
            FeedItem(
                item_id=hashlib.sha1(key, usedforsecurity=False).hexdigest()[:16],
                media=media_slug,
                title=title,
                link=link,
                published=_iso(fields.get("date")),
                summary=_clean(fields.get("summary"))[:2000],
            )
        )
    return items


def fetch(url: str, timeout: float = 25.0) -> bytes:
    request = urllib.request.Request(
        url,
        headers={
            "User-Agent": USER_AGENT,
            "Accept": "application/rss+xml, application/atom+xml, application/xml, text/xml;q=0.9",
            "Accept-Language": "fr-FR,fr;q=0.9",
        },
    )
    # Some sites (e.g. Sud Ouest) redirect until a cookie is set: keep cookies per request.
    opener = urllib.request.build_opener(urllib.request.HTTPCookieProcessor(CookieJar()))
    with opener.open(request, timeout=timeout) as response:
        return response.read(MAX_BYTES)


def collect(
    medias: Iterable[Media],
    store_dir: Path | None = None,
    *,
    fetcher: Callable[[str], bytes] = fetch,
    delay: float = 0.3,
    now: datetime | None = None,
) -> dict:
    """Fetch every feed, append unseen items to ``articles.jsonl``, save a run report."""
    store = store_dir or STORE_DIR
    (store / "runs").mkdir(parents=True, exist_ok=True)
    seen_path = store / "seen_ids.txt"
    seen = set(seen_path.read_text(encoding="utf-8").split()) if seen_path.exists() else set()
    stamp = (now or datetime.now(UTC)).astimezone(UTC)
    report: dict = {
        "collected_at": stamp.isoformat(timespec="seconds"),
        "medias": {},
        "new_items": 0,
    }
    new_ids: list[str] = []
    with (store / "articles.jsonl").open("a", encoding="utf-8") as out:
        for index, media in enumerate(medias):
            if index and delay:
                time.sleep(delay)
            try:
                items = parse_feed(fetcher(media.flux), media.slug)
            except Exception as exc:  # network, HTTP or XML errors: logged, never fatal
                report["medias"][media.slug] = {"error": f"{type(exc).__name__}: {exc}"[:300]}
                continue
            fresh = [item for item in items if item.item_id not in seen]
            for item in fresh:
                seen.add(item.item_id)
                new_ids.append(item.item_id)
                record = item.model_dump() | {
                    "media_nom": media.nom,
                    "famille": media.famille,
                    "ligne": media.ligne,
                    "role": media.role,
                    "collected_at": report["collected_at"],
                }
                out.write(json.dumps(record, ensure_ascii=False) + "\n")
            report["medias"][media.slug] = {"items": len(items), "new": len(fresh)}
            report["new_items"] += len(fresh)
    if new_ids:
        with seen_path.open("a", encoding="utf-8") as fh:
            fh.write("\n".join(new_ids) + "\n")
    report["errors"] = sorted(s for s, r in report["medias"].items() if "error" in r)
    run_file = store / "runs" / f"{stamp.strftime('%Y%m%dT%H%M%SZ')}.json"
    run_file.write_text(json.dumps(report, ensure_ascii=False, indent=1), encoding="utf-8")
    return report
