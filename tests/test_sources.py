"""The source register and the raw-file manifest."""

from __future__ import annotations

import datetime as dt
import re

COLUMNS = [
    "source_id",
    "title",
    "publisher",
    "url",
    "doc_date",
    "accessed",
    "type",
    "used_for",
    "notes",
]


def test_schema(sources):
    assert list(next(iter(sources.values())).keys()) == COLUMNS


def test_ids_are_unique_and_well_formed(sources):
    assert all(re.fullmatch(r"S\d{3}", sid) for sid in sources)


def test_dates_are_iso_and_ordered(sources):
    for sid, row in sources.items():
        doc = dt.date.fromisoformat(row["doc_date"])
        accessed = dt.date.fromisoformat(row["accessed"])
        assert doc <= accessed, f"{sid}: document date is after access date"


def test_type_vocabulary(sources):
    assert {row["type"] for row in sources.values()} <= {"primary", "secondary"}


def test_urls_are_http_and_unique(sources):
    urls = [row["url"] for row in sources.values()]
    assert all(url.startswith("https://") for url in urls)
    assert len(urls) == len(set(urls))


def test_required_text_is_present(sources):
    for sid, row in sources.items():
        assert row["title"].strip(), sid
        assert row["publisher"].strip(), sid
        assert row["used_for"].strip(), sid


def test_manifest_source_ids_resolve(manifest, sources):
    for row in manifest:
        assert row["source_id"] in sources, row["filename"]


def test_manifest_dates_are_iso(manifest):
    for row in manifest:
        dt.date.fromisoformat(row["document_date"])
        dt.date.fromisoformat(row["access_date"])


def test_every_manifest_file_exists(manifest, root):
    for row in manifest:
        assert (root / "data" / "raw" / row["filename"]).exists(), row["filename"]
