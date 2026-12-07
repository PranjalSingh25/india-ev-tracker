"""Seed files: the charging, policy, uptake and fallback registration tables.

These tests protect the honesty rules rather than the current numbers. A few published
figures are pinned so that an accidental edit to a seed row fails loudly.
"""

from __future__ import annotations

import datetime as dt

COUNT_TYPES = {
    "public_charging_stations",
    "public_charging_stations_with_car_fast_charger",
    "ev_chargers",
    "battery_swapping_stations",
}
STATES = {"Delhi", "Karnataka", "Maharashtra"}


def test_charging_schema(charging):
    assert list(charging[0].keys()) == [
        "state",
        "count_type",
        "count",
        "as_of",
        "source_id",
        "verified",
        "note",
    ]


def test_charging_units_and_states(charging, sources):
    for row in charging:
        assert row["count_type"] in COUNT_TYPES
        assert row["state"] in STATES | {"India"}, row["state"]
        assert row["source_id"] in sources
        assert sources[row["source_id"]]["type"] == "primary", row["source_id"]
        assert row["verified"].upper() in {"TRUE", "FALSE"}
        assert int(row["count"]) > 0
        dt.date.fromisoformat(row["as_of"])


def test_charging_keys_are_unique(charging):
    keys = [(r["state"], r["count_type"], r["as_of"]) for r in charging]
    assert len(keys) == len(set(keys))


def test_charging_has_no_unverified_rows(charging):
    # The battery-swapping rows were the last flagged ones and now cite S022.
    assert all(row["verified"].upper() == "TRUE" for row in charging)


def test_published_charging_figures(charging):
    lookup = {(r["state"], r["count_type"], r["as_of"]): int(r["count"]) for r in charging}
    assert lookup[("India", "public_charging_stations", "2025-12-16")] == 29151
    assert lookup[("India", "public_charging_stations", "2025-03-31")] == 26367
    assert lookup[("India", "public_charging_stations", "2026-07-29")] == 52718
    assert lookup[("India", "public_charging_stations_with_car_fast_charger", "2026-07-21")] == 16561
    assert lookup[("India", "ev_chargers", "2026-08-07")] == 67657
    assert lookup[("India", "battery_swapping_stations", "2025-07-01")] == 2611


def test_station_and_charger_units_stay_separate(charging):
    for row in charging:
        if row["count_type"] == "ev_chargers":
            assert row["count"] == "67657"
            assert row["state"] == "India"
        if row["count_type"] == "public_charging_stations_with_car_fast_charger":
            assert row["state"] == "India"


def test_swapping_rows_are_dated_and_traced(charging):
    swapping = [r for r in charging if r["count_type"] == "battery_swapping_stations"]
    assert {(r["state"], int(r["count"])) for r in swapping} == {
        ("Delhi", 878),
        ("Karnataka", 347),
        ("Maharashtra", 24),
        ("India", 2611),
    }
    assert all(r["as_of"] == "2025-07-01" for r in swapping)
    assert all(r["source_id"] == "S022" for r in swapping)


def test_two_dated_state_snapshots(charging):
    for state in STATES:
        dates = {
            r["as_of"]
            for r in charging
            if r["state"] == state and r["count_type"] == "public_charging_stations"
        }
        assert {"2025-12-16", "2026-07-29"} <= dates, state


def test_policy_matrix(policy, sources):
    assert len(policy) == 23
    assert {r["state"] for r in policy} == STATES
    assert all(r["source_id"] in sources for r in policy)
    assert all(
        r["page_or_clause"].strip()
        for r in policy
        if r["state"] in {"Delhi", "Maharashtra"}
    )
    assert all(r["status"] == "active" for r in policy)
    for row in policy:
        notified = dt.date.fromisoformat(row["notification_date"])
        effective = dt.date.fromisoformat(row["effective_date"])
        # The Maharashtra GR is dated 23 May 2025 and applies from 1 April 2025.
        if row["state"] != "Maharashtra":
            assert notified <= effective, row["policy_name"]
        if row["expiry"].strip():
            assert dt.date.fromisoformat(row["expiry"]) >= effective


def test_uptake_rows_are_flagged(uptake, sources):
    assert len(uptake) == 6
    assert {r["as_of"] for r in uptake} == {"2026-11-26"}
    assert all(r["source_id"] in sources for r in uptake)
    assert all(r["verified"].upper() == "FALSE" for r in uptake)


def test_fallback_registration_rows_are_flagged(seed_registrations):
    assert seed_registrations
    assert all(r["verified"].upper() == "FALSE" for r in seed_registrations)


def test_qa_log_shape(qa):
    ids = [row["qa_id"] for row in qa]
    assert len(ids) == len(set(ids))
    assert set(ids) == {f"QA-{n:03d}" for n in range(1, len(ids) + 1)}
    for row in qa:
        assert row["status"].upper().startswith(("OPEN", "CLOSED")), row["qa_id"]
        assert row["issue"].strip(), row["qa_id"]
        assert row["why"].strip(), row["qa_id"]


def test_qa_015_closed_and_qa_019_opened(qa):
    by_id = {row["qa_id"]: row for row in qa}
    assert by_id["QA-015"]["status"].upper().startswith("CLOSED")
    assert "S022" in by_id["QA-015"]["resolution_used"]
    assert by_id["QA-019"]["status"].upper().startswith("OPEN")
    assert "S023" in by_id["QA-019"]["sources_in_conflict"]
