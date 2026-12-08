"""The published note and the documents that must agree with it."""

from __future__ import annotations

import re


def _unverified_section(note: str) -> str:
    start = note.index("## What I could not verify")
    end = note.index("## Sources and limits")
    return note[start:end]


def test_no_placeholders(note):
    assert "{{" not in note and "}}" not in note


def test_no_dashes(note):
    assert "\u2013" not in note and "\u2014" not in note


def test_cited_sources_resolve(note, sources):
    cited = set(re.findall(r"\bS\d{3}\b", note))
    assert cited <= set(sources), cited - set(sources)


def test_version_agrees_everywhere(note, readme, changelog, version):
    assert f"Version {version}" in note
    assert f"Status (v{version})" in readme
    assert f"## [{version}]" in changelog


def test_qa_counts_match_the_log(note, qa):
    closed = [row for row in qa if row["status"].upper().startswith("CLOSED")]
    opened = [row for row in qa if row["status"].upper().startswith("OPEN")]
    assert f"{len(qa)} data, mapping and policy issues" in note
    assert f"{len(opened)} of them are still open" in note
    assert len(closed) + len(opened) == len(qa)


def test_every_open_issue_is_named(note, qa):
    section = _unverified_section(note)
    for row in qa:
        if row["status"].upper().startswith("OPEN"):
            assert row["qa_id"] in section, row["qa_id"]


def test_closed_issues_are_not_in_the_open_list(note, qa):
    section = _unverified_section(note)
    for row in qa:
        if row["status"].upper().startswith("CLOSED"):
            assert row["qa_id"] not in section, row["qa_id"]


def test_charging_counts_match_the_seed(note, charging):
    verified = sum(1 for row in charging if row["verified"].upper() == "TRUE")
    assert f"holds {len(charging)} charging observations" in note
    assert f"{verified} of them are verified" in note
    assert "Every charging row is traced to a primary document" in note


def test_reported_uptake_is_marked(note):
    section = _unverified_section(note)
    assert "Incentive uptake" in section
    assert "reported figures" in section


def test_no_stale_claims(note):
    assert "PM E-DRIVE" not in note
    assert "Kentucky" not in note
    assert "charging-point counts" not in note
    assert "does not compute a growth rate" in note


def test_deck_readme_describes_the_current_build(deck_readme):
    assert "Built at v0.9.0" in deck_readme
    assert "EV_Deck_Consulting_v2.pptx" in deck_readme
    assert "CHANGES-SINCE-DECK.md" in deck_readme


def test_readme_points_at_the_testing_doc(readme):
    assert "docs/TESTING.md" in readme
    assert "python check.py" in readme


def test_note_splits_registrations_at_the_delhi_policy_date(note):
    assert "### Before and after Delhi's policy date" in note
    assert "no policy row for the earlier period" in note


def test_note_opens_with_a_summary(note):
    summary = note[note.index("## At a glance"):note.index("**Registrations:**")]
    assert "The Rs 50,000 three-wheeler incentive" in summary
    assert "Public charging" in summary
    assert "Electric against CNG three-wheeler" in summary
    assert "0 reported purchase and 0 scrappage claims" in summary
    assert "not verified (QA-014)" in summary
