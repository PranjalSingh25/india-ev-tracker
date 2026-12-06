"""Shared fixtures for the tracker test suite.

The tests read the committed data and generated note. They do not run the pipeline,
so a failure points at the repository contents rather than at a slow rebuild.
"""

from __future__ import annotations

import csv
import json
import pathlib
import re
import sys

import pytest

ROOT = pathlib.Path(__file__).resolve().parents[1]
SCRIPTS = ROOT / "scripts"
if str(SCRIPTS) not in sys.path:
    sys.path.insert(0, str(SCRIPTS))


def read_csv(relpath: str) -> list[dict[str, str]]:
    with (ROOT / relpath).open(encoding="utf-8", newline="") as handle:
        return list(csv.DictReader(handle))


def read_text(relpath: str) -> str:
    return (ROOT / relpath).read_text(encoding="utf-8")


@pytest.fixture(scope="session")
def root() -> pathlib.Path:
    return ROOT


@pytest.fixture(scope="session")
def sources() -> dict[str, dict[str, str]]:
    return {row["source_id"]: row for row in read_csv("sources.csv")}


@pytest.fixture(scope="session")
def qa() -> list[dict[str, str]]:
    return read_csv("qa_log.csv")


@pytest.fixture(scope="session")
def charging() -> list[dict[str, str]]:
    return read_csv("data/seed/charging_seed.csv")


@pytest.fixture(scope="session")
def policy() -> list[dict[str, str]]:
    return read_csv("data/seed/policy_seed.csv")


@pytest.fixture(scope="session")
def uptake() -> list[dict[str, str]]:
    return read_csv("data/seed/uptake_seed.csv")


@pytest.fixture(scope="session")
def manifest() -> list[dict[str, str]]:
    return read_csv("data/raw/MANIFEST.csv")


@pytest.fixture(scope="session")
def metrics() -> dict:
    return json.loads(read_text("data/metrics.json"))


@pytest.fixture(scope="session")
def note() -> str:
    return read_text("note/EV_Note_v1.md")


@pytest.fixture(scope="session")
def readme() -> str:
    return read_text("README.md")


@pytest.fixture(scope="session")
def changelog() -> str:
    return read_text("CHANGELOG.md")


@pytest.fixture(scope="session")
def docs_changes() -> str:
    return read_text("docs/CHANGES.md")


@pytest.fixture(scope="session")
def deck_readme() -> str:
    return read_text("deck/README.md")


@pytest.fixture(scope="session")
def seed_registrations() -> list[dict[str, str]]:
    return read_csv("data/seed/registrations_seed.csv")


@pytest.fixture(scope="session")
def version() -> str:
    """The version the note builder prints, treated as the source of truth."""
    match = re.search(r"Version (\d+\.\d+\.\d+)", read_text("scripts/04_build_note.py"))
    assert match, "scripts/04_build_note.py no longer carries a Version string"
    return match.group(1)
