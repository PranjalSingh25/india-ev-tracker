"""Unit tests for the fuel map and the note builder's pure helpers."""

from __future__ import annotations

import importlib.util
import pathlib

import pandas as pd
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


@pytest.fixture(scope="module")
def charging_frame():
    return pd.read_csv(ROOT / "data" / "seed" / "charging_seed.csv")


def test_fuel_map_covers_every_observed_label():
    import fuel_map

    observed = pd.read_csv(ROOT / "data" / "raw" / "fuel_filter_labels.csv")
    assert len(observed) == 34
    for row in observed.itertuples(index=False):
        fuel_class, _ = fuel_map.classify(row.fuel_label)
        assert fuel_class == row.treatment, row.fuel_label


def test_fuel_classes_are_disjoint():
    import fuel_map

    groups = [
        fuel_map.EV_LABELS,
        fuel_map.COMPARATOR_LABELS,
        fuel_map.OTHER_LABELS,
        fuel_map.NOT_A_FUEL_LABELS,
    ]
    for i, left in enumerate(groups):
        for right in groups[i + 1:]:
            assert not left & right
    assert len(set().union(*groups)) == 34
    assert len(fuel_map.DECLARED_LABELS) == 34


def test_classify_edges():
    import fuel_map

    assert fuel_map.classify("PURE EV") == ("EV", "TRUE")
    assert fuel_map.classify("STRONG HYBRID EV") == ("OTHER", "FALSE")
    assert fuel_map.classify("PLUG-IN HYBRID EV") == ("OTHER", "FALSE")
    assert fuel_map.classify("NOT APPLICABLE") == ("NOT_A_FUEL", "FALSE")
    assert fuel_map.classify("") == ("UNCLASSIFIED", "UNKNOWN")
    assert fuel_map.classify("unobtainium") == ("UNCLASSIFIED", "UNKNOWN")


def test_number_formatting(build_note):
    assert build_note.fmt_inr(12584) == "12,584"
    assert build_note.fmt_inr(130191) == "1,30,191"
    assert build_note.fmt_inr(772526) == "7,72,526"
    assert build_note.fmt_num(130191) == "130,191"
    assert build_note.fmt_num(772526) == "772,526"
    assert build_note.num_words(3) == "three"
    assert build_note.num_words(15) == "15"


def test_month_and_date_helpers(build_note):
    assert build_note.month_label("2025-12-16") == "December 2025"
    assert build_note.fmt_long("2027-01-01") == "1 January 2027"
    assert build_note.fmt_short("2027-01-01") == "1 Jan 2027"


def test_source_id_extraction(build_note):
    assert build_note.source_ids_in("see S001 and S022, not S1") == {"S001", "S022"}


def test_charging_lookup(build_note, charging_frame):
    assert build_note.charging_value(
        charging_frame, "public_charging_stations", "2025-12-16"
    ) == (29151, "S017")
    assert build_note.state_charging_value(
        charging_frame, "Delhi", "2025-07-01", "battery_swapping_stations"
    ) == 878


def test_charging_lookup_refuses_to_guess(build_note, charging_frame):
    with pytest.raises(build_note.BuildError):
        build_note.charging_value(charging_frame, "public_charging_stations", "1999-01-01")
    with pytest.raises(build_note.BuildError):
        build_note.state_charging_value(charging_frame, "Delhi", "2025-07-01")
