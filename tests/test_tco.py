"""Unit tests for the TCO cash flows, the scenario inputs and the break-even search."""

from __future__ import annotations

import importlib.util
import pathlib

import pytest

ROOT = pathlib.Path(__file__).resolve().parents[1]


def _load_tco():
    spec = importlib.util.spec_from_file_location("tco", ROOT / "scripts" / "03_tco.py")
    module = importlib.util.module_from_spec(spec)
    assert spec.loader is not None
    spec.loader.exec_module(module)
    return module


@pytest.fixture(scope="module")
def tco():
    return _load_tco()


@pytest.fixture(scope="module")
def inputs(tco):
    return tco.load_inputs()


def test_npv_discounts_later_years(tco):
    assert tco.npv(0.0, [100.0, 100.0]) == pytest.approx(200.0)
    assert tco.npv(0.10, [0.0, 110.0]) == pytest.approx(100.0)


def test_scenario_incentives_are_read_from_the_seed(tco, inputs):
    assert tco.scenario_incentive(inputs, "state_purchase_incentive_delhi") == 50000
    assert tco.scenario_incentive(inputs, "state_purchase_incentive_maharashtra") == 30000
    assert tco.scenario_incentive(inputs, None) == 0


def test_a_missing_incentive_row_fails_instead_of_defaulting(tco, inputs):
    with pytest.raises(KeyError):
        tco.scenario_incentive(inputs, "parameter_that_does_not_exist")


def test_battery_cost_lands_in_the_replacement_year(tco, inputs):
    flows_four = tco.vehicle_cashflows(
        inputs, ev=True, daily_km=100, incentive=0, horizon=5, battery_year=4, elec_rate=7.5
    )
    flows_five = tco.vehicle_cashflows(
        inputs, ev=True, daily_km=100, incentive=0, horizon=5, battery_year=5, elec_rate=7.5
    )
    assert flows_four[4] > flows_five[4]
    assert flows_five[5] > flows_four[5]


def test_a_pack_that_outlasts_the_horizon_is_charged_for_the_share_used(tco, inputs):
    # Year 6 on a five-year horizon means five sixths of the pack is consumed inside it.
    # The charge is that share of the replacement cost, not the full cost and not zero.
    pack = inputs["battery_replacement_cost"]["ev"]
    assert tco.battery_charge(inputs, year=5, horizon=5, battery_year=6) == pytest.approx(
        pack * 5 / 6
    )
    assert tco.battery_charge(inputs, year=4, horizon=5, battery_year=6) == 0
    assert tco.battery_charge(inputs, year=5, horizon=5, battery_year=5) == pack


def test_the_out_of_horizon_row_does_not_fall_off_a_cliff(tco, inputs):
    # Charging nothing pushed the year-6 break-even from 49.5 to 15.2 km a day, which read
    # as a cheaper vehicle rather than a longer battery life. The prorated charge keeps
    # that row near the year-5 case while staying above the never-replaced bound.
    kwargs = dict(incentive=50000, horizon=5, elec_rate=7.5, rate=0.08)
    at_five = tco.break_even_km(inputs, battery_year=5, **kwargs)
    at_six = tco.break_even_km(inputs, battery_year=6, **kwargs)
    at_ninety_nine = tco.break_even_km(inputs, battery_year=99, **kwargs)
    assert at_ninety_nine < at_six <= at_five
    assert abs(at_six - at_five) < abs(at_ninety_nine - at_five)


def test_break_even_is_where_the_two_vehicles_cost_the_same(tco, inputs):
    be = tco.break_even_km(
        inputs, incentive=50000, horizon=5, battery_year=5, elec_rate=7.5, rate=0.08
    )
    assert be is not None
    below = tco.evaluate(
        inputs, daily_km=be - 5, incentive=50000, horizon=5, battery_year=5,
        elec_rate=7.5, rate=0.08,
    )
    above = tco.evaluate(
        inputs, daily_km=be + 5, incentive=50000, horizon=5, battery_year=5,
        elec_rate=7.5, rate=0.08,
    )
    assert below["delta_npv"] > 0
    assert above["delta_npv"] < 0
