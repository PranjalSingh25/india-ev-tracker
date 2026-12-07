"""
03_tco.py: five-year total cost of ownership, e-3W passenger vs CNG 3W.

Headline output is BREAK-EVEN DAILY KILOMETRES: the distance at which the electric
three-wheeler stops being more expensive than the CNG one over the horizon. Payback
in years is reported alongside, but break-even km is the number an operator or a
transport department can act on.

Every input is read from data/seed/tco_inputs.csv, where each row carries a source_id
and a basis flag of `primary` or `assumption`. An input with basis=assumption is
labelled as such in the note; nothing is silently asserted.

Run:  python scripts/03_tco.py
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
INPUTS = ROOT / "data" / "seed" / "tco_inputs.csv"
OUT_CSV = ROOT / "data" / "tco_results.csv"
OUT_JSON = ROOT / "data" / "tco_results.json"

SCENARIOS = {
    "no_incentive": {"incentive_param": None, "label": "No state incentive"},
    "delhi_2026": {
        "incentive_param": "state_purchase_incentive_delhi",
        "label": "Delhi policy, year 1",
    },
    "maharashtra_2025": {
        "incentive_param": "state_purchase_incentive_maharashtra",
        "label": "Maharashtra 2025",
    },
}

SENSITIVITY = {
    "daily_km": [60, 100, 140],
    "electricity_rate": [6.00, 7.50, 9.00],
    "battery_replacement_year": [4, 5, 6],
}


def load_inputs(path: Path = INPUTS) -> dict:
    df = pd.read_csv(path)
    out = {}
    for _, r in df.iterrows():
        key = r["parameter"]
        ev = pd.to_numeric(r["ev_value"], errors="coerce")
        cng = pd.to_numeric(r["cng_value"], errors="coerce")
        out[key] = {
            "unit": r["unit"],
            "ev": None if pd.isna(ev) else float(ev),
            "cng": None if pd.isna(cng) else float(cng),
            "source_id": r["source_id"] if isinstance(r["source_id"], str) else "",
            "basis": r["basis"],
            "note": r["note"],
        }
    return out


def scenario_incentive(p: dict, param: str | None) -> float:
    """Read a scenario's purchase incentive from tco_inputs.csv.

    The incentive is a policy figure with its own source row, so the model reads it from
    the seed rather than carrying a second copy in this file.
    """
    if param is None:
        return 0
    if param not in p:
        raise KeyError(f"tco_inputs.csv has no row for {param!r}")
    value = float(p[param]["ev"])
    return int(value) if value.is_integer() else value


def npv(rate: float, cashflows: list[float]) -> float:
    """cashflows[0] is t=0 and is not discounted."""
    return sum(cf / ((1 + rate) ** t) for t, cf in enumerate(cashflows))


def battery_charge(p: dict, *, year: int, horizon: int, battery_year: int) -> float:
    """Battery cost charged in one year of the horizon.

    A replacement that falls inside the horizon is charged in full in its year. When the
    pack outlasts the horizon, the horizon is charged for the share of pack life it
    consumes: the full replacement cost less a salvage credit for the life still left at
    the end. Without that share, a longer battery life would read as a cheaper vehicle.
    """
    if year > horizon:
        return 0.0
    cost = p["battery_replacement_cost"]["ev"]
    if year == battery_year:
        return cost
    if battery_year > horizon and year == horizon:
        return cost * horizon / battery_year
    return 0.0


def vehicle_cashflows(p: dict, *, ev: bool, daily_km: float, incentive: float,
                      horizon: int, battery_year: int, elec_rate: float) -> list[float]:
    days = p["days_per_year"]["ev" if ev else "cng"]
    km_year = daily_km * days

    price = p["ex_showroom_price"]["ev" if ev else "cng"]
    road_tax = p["road_tax"]["ev" if ev else "cng"]
    reg_fee = p["registration_fee"]["ev" if ev else "cng"]
    capex = price + road_tax + reg_fee - (incentive if ev else 0.0)

    if ev:
        energy = km_year * p["energy_efficiency"]["ev"] * elec_rate
    else:
        energy = (km_year / p["fuel_efficiency"]["cng"]) * p["cng_price"]["cng"]

    maintenance = km_year * p["maintenance_per_km"]["ev" if ev else "cng"]
    insurance = p["insurance_annual"]["ev" if ev else "cng"]

    flows = [capex]
    for year in range(1, horizon + 1):
        cf = energy + maintenance + insurance
        if ev:
            cf += battery_charge(p, year=year, horizon=horizon, battery_year=battery_year)
        flows.append(cf)

    residual_pct = p["residual_value_pct"]["ev" if ev else "cng"]
    flows[-1] -= price * residual_pct
    return flows


def evaluate(p: dict, *, daily_km: float, incentive: float, horizon: int,
             battery_year: int, elec_rate: float, rate: float) -> dict:
    ev_flows = vehicle_cashflows(p, ev=True, daily_km=daily_km, incentive=incentive,
                                 horizon=horizon, battery_year=battery_year, elec_rate=elec_rate)
    cng_flows = vehicle_cashflows(p, ev=False, daily_km=daily_km, incentive=0.0,
                                  horizon=horizon, battery_year=battery_year, elec_rate=elec_rate)
    total_km = daily_km * p["days_per_year"]["ev"] * horizon
    ev_npv, cng_npv = npv(rate, ev_flows), npv(rate, cng_flows)

    cum_ev = cum_cng = 0.0
    payback = None
    for year, (e, c) in enumerate(zip(ev_flows, cng_flows, strict=False)):
        cum_ev += e / ((1 + rate) ** year)
        cum_cng += c / ((1 + rate) ** year)
        if payback is None and year > 0 and cum_ev <= cum_cng:
            payback = year

    return {
        "ev_tco_per_km": round(ev_npv / total_km, 3),
        "cng_tco_per_km": round(cng_npv / total_km, 3),
        "ev_npv": round(ev_npv, 0),
        "cng_npv": round(cng_npv, 0),
        "delta_npv": round(ev_npv - cng_npv, 0),
        "payback_years": payback,
        "total_km": round(total_km, 0),
    }


def break_even_km(p: dict, *, incentive: float, horizon: int, battery_year: int,
                  elec_rate: float, rate: float) -> float | None:
    """Daily km at which NPV(electric) == NPV(CNG).

    The gap is positive when the electric vehicle costs more (true at very low mileage,
    because its capex is higher) and falls as mileage rises. Bisection on that crossing.
    """
    def gap(km: float) -> float:
        r = evaluate(p, daily_km=km, incentive=incentive, horizon=horizon,
                     battery_year=battery_year, elec_rate=elec_rate, rate=rate)
        return r["delta_npv"]

    lo, hi = 5.0, 400.0
    if gap(lo) <= 0:
        return 0.0           # electric is cheaper even at trivial distance
    if gap(hi) > 0:
        return None          # no crossing below 400 km/day
    for _ in range(80):
        mid = (lo + hi) / 2
        if gap(mid) > 0:
            lo = mid
        else:
            hi = mid
    return round((lo + hi) / 2, 1)


def main() -> int:
    p = load_inputs()
    horizon = int(p["horizon_years"]["ev"])
    rate = p["discount_rate"]["ev"]
    base_km = p["daily_km"]["ev"]
    base_elec = p["electricity_rate"]["ev"]
    base_batt = int(p["battery_replacement_year"]["ev"])

    rows = []
    incentives = {
        key: scenario_incentive(p, sc["incentive_param"]) for key, sc in SCENARIOS.items()
    }
    for key, sc in SCENARIOS.items():
        incentive = incentives[key]
        r = evaluate(p, daily_km=base_km, incentive=incentive, horizon=horizon,
                     battery_year=base_batt, elec_rate=base_elec, rate=rate)
        be = break_even_km(p, incentive=incentive, horizon=horizon,
                           battery_year=base_batt, elec_rate=base_elec, rate=rate)
        rows.append({
            "scenario": key, "label": sc["label"], "incentive_ev": incentive,
            "daily_km": base_km, **r, "break_even_daily_km": be,
        })

    base_incentive = incentives["delhi_2026"]
    for name, values in SENSITIVITY.items():
        for v in values:
            kwargs = dict(daily_km=base_km, incentive=base_incentive, horizon=horizon,
                          battery_year=base_batt, elec_rate=base_elec, rate=rate)
            if name == "daily_km":
                kwargs["daily_km"] = v
            elif name == "electricity_rate":
                kwargs["elec_rate"] = v
            else:
                kwargs["battery_year"] = int(v)
            r = evaluate(p, **kwargs)
            label = f"{name} = {v}"
            if name == "battery_replacement_year" and int(v) > horizon:
                # No replacement falls inside the horizon, so the row charges the share of
                # pack life the horizon uses rather than the full pack or nothing.
                label = "battery life beyond the horizon, prorated"
            rows.append({
                "scenario": f"sensitivity_{name}={v}", "label": label,
                "incentive_ev": base_incentive, "daily_km": kwargs["daily_km"],
                **r,
                "break_even_daily_km": break_even_km(
                    p, incentive=base_incentive, horizon=horizon,
                    battery_year=kwargs["battery_year"], elec_rate=kwargs["elec_rate"], rate=rate),
            })

    df = pd.DataFrame(rows)
    df.to_csv(OUT_CSV, index=False, lineterminator="\n")

    assumptions = sorted(
        f"{k}: {v['note']}" for k, v in p.items() if v["basis"] == "assumption"
    )
    OUT_JSON.write_text(json.dumps({
        "results": rows,
        "assumption_count": len(assumptions),
        "assumptions": assumptions,
        "method": (
            "Discounted five-year cash flow in real terms. TCO per km = NPV(total cost) / "
            "undiscounted total km. Break-even km found by bisection on the NPV gap between "
            "the electric and CNG vehicle. When the battery outlasts the horizon, its cost "
            "is charged for the share of pack life the horizon consumes."
        ),
    }, indent=2), encoding="utf-8", newline="\n")

    print(df[["scenario", "ev_tco_per_km", "cng_tco_per_km", "delta_npv",
              "payback_years", "break_even_daily_km"]].to_string(index=False))
    print(f"\n[03_tco] {len(assumptions)} inputs are assumptions, not sourced facts")
    print(f"[03_tco] wrote {OUT_CSV.name} and {OUT_JSON.name}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
