"""Negative tests for the three build gates in 04_build_note.py.

The gates are the reason the note can be trusted: each one turns a defect that would be
published silently into a stopped build. These tests feed each gate a bad input and assert
that it raises.
"""

from __future__ import annotations

import importlib.util
import pathlib

import pytest

ROOT = pathlib.Path(__file__).resolve().parents[1]


def _load_build_note():
    spec = importlib.util.spec_from_file_location(
        "build_note", ROOT / "scripts" / "04_build_note.py"
    )
    module = importlib.util.module_from_spec(spec)
    assert spec.loader is not None
    spec.loader.exec_module(module)
    return module


@pytest.fixture(scope="module")
def build_note():
    return _load_build_note()


def test_render_fills_the_placeholders_it_is_given(build_note):
    text = build_note.render("{{A}} and {{B}}", {"A": "one", "B": "two"})
    assert text == "one and two"


def test_an_unfilled_placeholder_stops_the_build(build_note):
    text = build_note.render("{{KNOWN}} and {{MISSING}}", {"KNOWN": "kept"})
    with pytest.raises(build_note.BuildError, match="unfilled placeholders"):
        build_note.check_gates(text, known_sources={"S001"}, unverified_inputs=False)


def test_a_cited_source_that_is_not_registered_stops_the_build(build_note):
    text = "The figure comes from S001 and from S999."
    with pytest.raises(build_note.BuildError, match="S999"):
        build_note.check_gates(text, known_sources={"S001"}, unverified_inputs=False)


def test_unverified_rows_without_a_marker_stop_the_build(build_note):
    text = "A note with no marker on it."
    with pytest.raises(build_note.BuildError, match=r"no \[UNVERIFIED\] marker"):
        build_note.check_gates(text, known_sources={"S001"}, unverified_inputs=True)


def test_a_marked_note_with_known_sources_passes(build_note):
    text = "S001 supports this. [UNVERIFIED] one row is a reported figure."
    cited = build_note.check_gates(text, known_sources={"S001"}, unverified_inputs=True)
    assert cited == {"S001"}


def test_a_marker_is_not_required_when_no_input_is_unverified(build_note):
    cited = build_note.check_gates("S001 only.", known_sources={"S001"}, unverified_inputs=False)
    assert cited == {"S001"}


def test_the_gates_read_every_source_id_shape(build_note):
    # A three-digit id inside a longer token is still an id, so the gate must catch it.
    with pytest.raises(build_note.BuildError, match="S042"):
        build_note.check_gates("See S042.", known_sources={"S001", "S002"}, unverified_inputs=False)
