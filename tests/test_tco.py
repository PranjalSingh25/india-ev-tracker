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


def test_a_replacement_after_the_horizon_charges_nothing(tco, inputs):
    # Year 6 on a five-year horizon is the no-replacement case, which is why the results
    # table labels that sensitivity row as a bound rather than as a year.
    at_six = tco.vehicle_cashflows(
        inputs, ev=True, daily_km=100, incentive=0, horizon=5, battery_year=6, elec_rate=7.5
    )
    never = tco.vehicle_cashflows(
        inputs, ev=True, daily_km=100, incentive=0, horizon=5, battery_year=99, elec_rate=7.5
    )
    assert at_six == never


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
