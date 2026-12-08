"""data/metrics.json and the charts it points at."""

from __future__ import annotations

import datetime as dt


def test_required_sections(metrics):
    assert set(metrics) == {"registrations", "charging", "policy", "uptake", "charts"}


def test_charts_exist(metrics, root):
    assert len(metrics["charts"]) == 4
    for relpath in metrics["charts"]:
        assert (root / relpath).is_file(), relpath


def test_registration_series_shape(metrics):
    reg = metrics["registrations"]
    assert len(reg["months_covered"]) == 35
    assert reg["months_covered"][0] == "2024-01"
    assert reg["months_covered"][-1] == "2026-11"
    assert reg["states_covered"] == ["Delhi", "Karnataka", "Maharashtra"]
    assert len(reg["monthly_series"]) == 3 * 35
    assert reg["unverified_rows"] == 0


def test_monthly_series_keys_are_unique(metrics):
    keys = [(r["state"], r["month"]) for r in metrics["registrations"]["monthly_series"]]
    assert len(keys) == len(set(keys))
    for row in metrics["registrations"]["monthly_series"]:
        assert int(row["count"]) >= 0
        dt.date.fromisoformat(row["month"] + "-01")


def test_ev_share_arithmetic(metrics):
    shares = metrics["registrations"]["ev_share"]
    assert len(shares) == 105
    for row in shares:
        numerator = float(row["numerator"])
        denominator = float(row["denominator"])
        assert denominator > 0
        assert 0 <= numerator <= denominator
        assert abs(float(row["ev_share"]) - numerator / denominator) < 0.001
        assert row["verified"] is True


def test_charging_rows_match_the_seed(metrics, charging):
    rows = metrics["charging"]["rows"]
    assert len(rows) == len(charging)
    for row in rows:
        assert row["count_type"] in metrics["charging"]["conflict"]["units_present"]
        assert isinstance(row["verified"], bool)


def test_units_are_never_mixed(metrics):
    units = set(metrics["charging"]["conflict"]["units_present"])
    assert units == {
        "public_charging_stations",
        "public_charging_stations_with_car_fast_charger",
        "ev_chargers",
        "battery_swapping_stations",
    }
    assert "never summed" in metrics["charging"]["conflict"]["note"]


def test_unreconciled_pairs_are_same_unit(metrics):
    rows = metrics["charging"]["rows"]
    lookup = {(int(r["count"]), str(r["as_of"])): r["count_type"] for r in rows}
    pairs = metrics["charging"]["conflict"]["unreconciled_pairs"]
    assert pairs, "the 29,151 and 52,718 station pair should be recorded as unreconciled"
    for pair in pairs:
        start = lookup[(pair["from"]["count"], pair["from"]["as_of"])]
        end = lookup[(pair["to"]["count"], pair["to"]["as_of"])]
        assert start == end == "public_charging_stations"
        assert pair["delta"] == pair["to"]["count"] - pair["from"]["count"]


def test_policy_section_matches_the_seed(metrics, policy):
    assert metrics["policy"]["n_rows"] == len(policy) == 23
    assert metrics["policy"]["draft_rows"] == 0
    assert metrics["policy"]["status_counts"] == {"active": 23}


def test_uptake_section_matches_the_seed(metrics, uptake):
    section = metrics["uptake"]
    assert len(section["rows"]) == len(uptake) == 6
    assert section["verified_rows"] == 0
    assert section["unverified_rows"] == 6
    assert section["as_of"] == "2026-11-26"


def test_policy_windows_split_at_delhi_date(metrics):
    pw = metrics["registrations"]["policy_windows"]
    assert pw["split_month"] == 7 and pw["year"] == 2026 and pw["prev_year"] == 2025
    delhi_pre = pw["windows"]["pre"]["Delhi"]
    delhi_post = pw["windows"]["post"]["Delhi"]
    assert (delhi_pre["first_month"], delhi_pre["last_month"]) == (1, 6)
    assert (delhi_post["first_month"], delhi_post["last_month"]) == (7, 10)
    assert delhi_pre["change_pct"] < 0 < delhi_post["change_pct"]


def test_policy_windows_cover_the_year_to_date_total(metrics):
    # The two windows plus November must add up to the January to November total in the note.
    reg = metrics["registrations"]
    pw = reg["policy_windows"]["windows"]
    nov = {r["state"]: r["count"] for r in reg["monthly_series"] if r["month"] == "2026-11"}
    ytd = {}
    for r in reg["monthly_series"]:
        if r["month"].startswith("2026-"):
            ytd[r["state"]] = ytd.get(r["state"], 0) + r["count"]
    for state, total in ytd.items():
        parts = pw["pre"][state]["ev_cur"] + pw["post"][state]["ev_cur"] + nov[state]
        assert round(parts) == round(total), state
