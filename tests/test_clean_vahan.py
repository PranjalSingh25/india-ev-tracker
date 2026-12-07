"""Unit tests for the VAHAN cleaner: portal parsing and pull de-duplication."""

from __future__ import annotations

import importlib.util
import pathlib

import pandas as pd
import pytest

ROOT = pathlib.Path(__file__).resolve().parents[1]

# The portal writes a literal backslash-n pair between its title block and the grid.
SEP = "\\n\\n"

MONTH_DOWN = (
    "Month,PURE EV,CNG ONLY,NOT APPLICABLE,Total\n"
    "2024-01,10,90,5,105\n"
    "2024-02,12,88,3,103\n"
)

FUEL_DOWN = (
    "Fuel,2024-01,2024-02\n"
    "PURE EV,10,12\n"
    "CNG ONLY,90,88\n"
    "NOT APPLICABLE,5,3\n"
    "Total,105,103\n"
)

COLS = ["state", "month", "category_bucket", "fuel", "count", "pull_date", "raw_file"]


def _load_cleaner():
    spec = importlib.util.spec_from_file_location(
        "clean_vahan", ROOT / "scripts" / "01_clean_vahan.py"
    )
    module = importlib.util.module_from_spec(spec)
    assert spec.loader is not None
    spec.loader.exec_module(module)
    return module


@pytest.fixture(scope="module")
def cleaner():
    return _load_cleaner()


def _portal(tmp_path: pathlib.Path, body: str) -> pathlib.Path:
    path = tmp_path / "vahan_delhi_20260101_allfuel.csv"
    path.write_text(
        '"Month Wise and Fuel Data for Delhi (2024-2026)"' + SEP + body,
        encoding="utf-8",
    )
    return path


def _pulls(rows: list[tuple]) -> pd.DataFrame:
    return pd.DataFrame(rows, columns=COLS)


def test_month_down_grid_melts_to_one_row_per_fuel_month(cleaner, tmp_path):
    df = cleaner.read_portal_matrix(_portal(tmp_path, MONTH_DOWN))
    assert df is not None
    assert set(df["state"]) == {"Delhi"}
    assert set(df["month"]) == {"2024-01", "2024-02"}
    assert set(df["fuel"]) == {"PURE EV", "CNG ONLY", "NOT APPLICABLE"}
    assert "Total" not in set(df["fuel"])


def test_trailer_rows_stay_out_of_the_denominator(cleaner, tmp_path):
    df = cleaner.read_portal_matrix(_portal(tmp_path, MONTH_DOWN))
    jan = df[df["month"] == "2024-01"]
    # 10 battery electric plus 90 CNG. The five trailer registrations are not a fuel.
    assert int(jan["denominator_all_fuel"].iloc[0]) == 100


def test_both_grid_orientations_give_the_same_rows(cleaner, tmp_path):
    month_down = cleaner.read_portal_matrix(_portal(tmp_path, MONTH_DOWN))
    fuel_down = cleaner.read_portal_matrix(_portal(tmp_path, FUEL_DOWN))
    order = ["month", "fuel"]
    left = month_down.sort_values(order).reset_index(drop=True)
    right = fuel_down.sort_values(order).reset_index(drop=True)
    pd.testing.assert_frame_equal(left, right)


def test_a_long_export_is_not_mistaken_for_a_portal_grid(cleaner, tmp_path):
    path = tmp_path / "vahan_delhi_20260101.csv"
    path.write_text("state,month,fuel,count\nDelhi,2024-01,PURE EV,10\n", encoding="utf-8")
    assert cleaner.read_portal_matrix(path) is None


def test_resolve_pulls_keeps_the_newest_access_date(cleaner):
    df = _pulls([
        ("Delhi", "2024-01", "ALL", "PURE EV", 10, "2026-12-02", "old.csv"),
        ("Delhi", "2024-01", "ALL", "PURE EV", 12, "2026-12-04", "new.csv"),
    ])
    logs: list[dict] = []
    out = cleaner.resolve_pulls(df, logs)
    assert len(out) == 1
    assert int(out.iloc[0]["count"]) == 12
    assert logs and "duplicate key" in logs[0]["issue"]


def test_resolve_pulls_stops_when_one_day_has_two_answers(cleaner):
    df = _pulls([
        ("Delhi", "2024-01", "ALL", "PURE EV", 10, "2026-12-04", "a.csv"),
        ("Delhi", "2024-01", "ALL", "PURE EV", 12, "2026-12-04", "b.csv"),
    ])
    with pytest.raises(ValueError, match="dated the same day"):
        cleaner.resolve_pulls(df, [])


def test_resolve_pulls_leaves_a_single_pull_alone(cleaner):
    df = _pulls([("Delhi", "2024-01", "ALL", "PURE EV", 10, "2026-12-04", "a.csv")])
    logs: list[dict] = []
    assert cleaner.resolve_pulls(df, logs) is df
    assert logs == []
