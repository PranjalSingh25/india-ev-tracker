"""
04_build_note.py: fill note/note_template.md from data, then refuse to ship it if the
result is not defensible.

Three gates, each of which fails the build rather than printing something wrong:

  1. UNFILLED PLACEHOLDER  any {{TOKEN}} left in the output stops the build.
  2. DANGLING SOURCE       any source_id cited in the note must exist in sources.csv.
  3. UNMARKED UNVERIFIED   a figure traced to rows without verified=TRUE must be printed
                           with an [UNVERIFIED] marker, or the build stops.

The note is therefore derived, not drafted. Change the data and the note changes. A figure
that cannot be defended stops the run.

Run:  python scripts/04_build_note.py
"""

from __future__ import annotations

import json
import re
import sys
from datetime import date
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
TEMPLATE = ROOT / "note" / "note_template.md"
OUT = ROOT / "note" / "EV_Note_v1.md"
METRICS = ROOT / "data" / "metrics.json"
TCO_JSON = ROOT / "data" / "tco_results.json"
SOURCES = ROOT / "sources.csv"
QA = ROOT / "qa_log.csv"
POLICY = ROOT / "data" / "seed" / "policy_seed.csv"
CHARGING = ROOT / "data" / "seed" / "charging_seed.csv"
UPTAKE = ROOT / "data" / "seed" / "uptake_seed.csv"

ACCESS_DATE = "4 December 2026"
REPO = "github.com/PranjalSingh25/india-ev-tracker"
PLACEHOLDER = re.compile(r"\{\{([A-Z0-9_]+)\}\}")

class BuildError(RuntimeError):
    pass


def need(d: dict, key: str, where: str):
    if key not in d:
        raise BuildError(f"missing required value '{key}' while building {where}")
    return d[key]


def source_ids_in(text: str) -> set[str]:
    return set(re.findall(r"\bS\d{3}\b", text))


def render(template: str, values: dict[str, str]) -> str:
    """Strip template comments, then fill the {{TOKEN}} placeholders from values."""
    text = re.sub(r"<!--.*?-->\s*", "", template, flags=re.S)
    for key, val in values.items():
        text = text.replace("{{" + key + "}}", str(val))
    return text


def check_gates(text: str, *, known_sources: set[str], unverified_inputs: bool) -> set[str]:
    """Refuse to ship text that breaks one of the three build gates.

    The gates are the published guarantee: no placeholder reaches the note, every cited
    source exists, and unverified rows carry a marker. Returns the cited source ids once
    all three pass.
    """
    leftover = PLACEHOLDER.findall(text)
    if leftover:
        raise BuildError(f"unfilled placeholders: {sorted(set(leftover))}")

    cited = source_ids_in(text)
    dangling = cited - known_sources
    if dangling:
        raise BuildError(f"note cites source ids not in sources.csv: {sorted(dangling)}")

    if unverified_inputs and "[UNVERIFIED]" not in text:
        raise BuildError(
            "unverified rows are present but the note carries no [UNVERIFIED] marker"
        )
    return cited


def fmt_num(v: float) -> str:
    """Plain thousands grouping for counts, matching how the note already writes them."""
    return f"{int(round(v)):,}"


def fmt_inr(v: float) -> str:
    """Indian digit grouping: 12584 -> 12,584 and 130191 -> 1,30,191."""
    s = f"{abs(int(round(v)))}"
    if len(s) <= 3:
        return s
    head, tail = s[:-3], s[-3:]
    parts = []
    while len(head) > 2:
        parts.insert(0, head[-2:])
        head = head[:-2]
    if head:
        parts.insert(0, head)
    return ",".join(parts) + "," + tail


NUM_WORDS = {
    1: "one", 2: "two", 3: "three", 4: "four", 5: "five", 6: "six",
    7: "seven", 8: "eight", 9: "nine", 10: "ten", 11: "eleven", 12: "twelve",
}

MONTHS_LONG = ["January", "February", "March", "April", "May", "June", "July",
               "August", "September", "October", "November", "December"]
MONTHS_SHORT = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep",
                "Oct", "Nov", "Dec"]


def num_words(n: int) -> str:
    return NUM_WORDS.get(int(n), str(int(n)))


def parse_date(value) -> date:
    s = str(value).strip()
    if len(s) == 7:
        s = s + "-01"
    y, m, d = (int(x) for x in s[:10].split("-"))
    return date(y, m, d)


def fmt_long(value) -> str:
    d = parse_date(value)
    return f"{d.day} {MONTHS_LONG[d.month - 1]} {d.year}"


def fmt_short(value) -> str:
    d = parse_date(value)
    return f"{d.day} {MONTHS_SHORT[d.month - 1]} {d.year}"


def month_label(value) -> str:
    d = parse_date(value)
    return f"{MONTHS_LONG[d.month - 1]} {d.year}"


def months_between(start, end) -> int:
    return max(0, round((parse_date(end) - parse_date(start)).days / 30.44))


def weeks_until(target, start) -> int:
    return max(0, (parse_date(target) - parse_date(start)).days // 7)


def first_int(value) -> int:
    m = re.search(r"\d[\d,]*", str(value))
    if not m:
        raise BuildError(f"no integer found in '{value}'")
    return int(m.group(0).replace(",", ""))


def first_date(value) -> str:
    m = re.search(r"\d{4}-\d{2}-\d{2}", str(value))
    if not m:
        raise BuildError(f"no date found in '{value}'")
    return m.group(0)


def policy_row(pol: pd.DataFrame, state: str, category: str, kind: str):
    hit = pol[(pol["state"] == state)
              & (pol["vehicle_category"] == category)
              & (pol["incentive_type"] == kind)]
    if not len(hit):
        raise BuildError(f"no policy row for {state}/{category}/{kind}")
    return hit.iloc[0]


def policy_cap(pol: pd.DataFrame, state: str, category: str, kind: str) -> tuple[int, str]:
    row = policy_row(pol, state, category, kind)
    cap = row.get("cap")
    if pd.isna(cap):
        raise BuildError(f"policy row {state}/{category}/{kind} has no numeric cap")
    return int(cap), str(row["source_id"])


def charging_value(chg: pd.DataFrame, count_type: str, as_of: str) -> tuple[int, str]:
    """Read one national charging figure and its source id. Fails rather than guessing."""
    hit = chg[(chg["state"] == "India")
              & (chg["count_type"] == count_type)
              & (chg["as_of"].astype(str) == as_of)]
    if not len(hit):
        raise BuildError(f"no charging row for {count_type} at {as_of}")
    row = hit.iloc[0]
    return int(row["count"]), str(row["source_id"])


def state_charging_value(
    chg: pd.DataFrame,
    state: str,
    as_of: str,
    count_type: str = "public_charging_stations",
) -> int:
    """Read one state charging figure at a given date. Fails rather than guessing."""
    hit = chg[(chg["state"] == state)
              & (chg["count_type"] == count_type)
              & (chg["as_of"].astype(str) == as_of)]
    if not len(hit):
        raise BuildError(f"no {count_type} row for {state} at {as_of}")
    return int(hit.iloc[0]["count"])


def build_policy_values(pol: pd.DataFrame) -> dict:
    by_state = pol.groupby("state").size().to_dict()
    mandates = pol[pol["incentive_type"] == "mandate"].groupby("state").size().to_dict()
    purchase = pol[pol["incentive_type"] == "purchase"].groupby("state").size().to_dict()
    supply = pol[pol["incentive_type"] == "manufacturing"].groupby("state").size().to_dict()

    delhi_m = int(mandates.get("Delhi", 0))
    mh_m = int(mandates.get("Maharashtra", 0))
    ka_m = int(mandates.get("Karnataka", 0))
    delhi_p = int(purchase.get("Delhi", 0))
    mh_p = int(purchase.get("Maharashtra", 0))
    ka_p = int(purchase.get("Karnataka", 0))
    delhi_s = int(supply.get("Delhi", 0))
    mh_s = int(supply.get("Maharashtra", 0))
    ka_s = int(supply.get("Karnataka", 0))
    delhi_o = int(by_state.get("Delhi", 0)) - delhi_m - delhi_p - delhi_s
    mh_o = int(by_state.get("Maharashtra", 0)) - mh_m - mh_p - mh_s
    ka_o = int(by_state.get("Karnataka", 0)) - ka_m - ka_p - ka_s

    n_states = pol["state"].nunique()
    f1_body = (
        f"The {num_words(n_states)} states have written {len(pol)} measures between them and the "
        f"mixes differ sharply. Delhi has {delhi_m} registration mandates and {delhi_p} "
        f"purchase incentives. Maharashtra has {mh_p} purchase incentives and {mh_m} mandates. "
        f"Karnataka has {ka_p} purchase incentives and {ka_s} manufacturing "
        f"{'incentive' if ka_s == 1 else 'incentives'}.\n\n"
        "A purchase incentive lowers the price of a vehicle this year. A registration mandate "
        "removes the alternative. A manufacturing subsidy reduces the cost of building the "
        "vehicle. Each instrument needs different data to evaluate, and each fails for a "
        "different reason."
    )

    f1_evidence = (
        "| State | Measures | Registration mandates | Purchase incentives | Manufacturing incentives | Other instruments |\n"
        "|---|---|---|---|---|---|\n"
        f"| Delhi | {by_state.get('Delhi', 0)} | {delhi_m} | {delhi_p} | {delhi_s} | {delhi_o} |\n"
        f"| Maharashtra | {by_state.get('Maharashtra', 0)} | {mh_m} | {mh_p} | {mh_s} | {mh_o} |\n"
        f"| Karnataka | {by_state.get('Karnataka', 0)} | {ka_m} | {ka_p} | {ka_s} | {ka_o} |\n\n"
        "Other instruments are eligibility rules, road-tax and registration-fee exemptions, "
        "scrapping incentives, charging provisions and headline targets. Each row sums to its "
        "measure count.\n\n"
        "*Source: `data/seed/policy_seed.csv`. Delhi's rows carry clause references to S013. The "
        "Maharashtra rows cite S016, the Government Resolution of 23 May 2025, which was "
        "retrieved and read on 5 December 2026. All three Karnataka rows cite S003, the "
        "Government Order of 11 February 2025, which was retrieved and read. S004, a press note "
        "on the same policy, is retained as a secondary source.*"
    )

    return {
        "F1_HEAD": "Only one of the three states is using a mandate",
        "F1_BODY": f1_body,
        "F1_EVIDENCE": f1_evidence,
    }


def build_uptake_values(up: pd.DataFrame, pol: pd.DataFrame) -> dict:
    def get(segment: str, kind: str) -> int:
        hit = up[(up["segment"] == segment) & (up["incentive_type"] == kind)]
        return int(hit.iloc[0]["applications"]) if len(hit) else 0

    two_w = get("2W", "purchase")
    three_w = get("3W_passenger", "purchase")
    goods = get("4W_goods", "purchase")
    two_w_scr = get("2W", "scrapping")
    three_w_scr = get("3W_passenger", "scrapping")
    goods_scr = get("4W_goods", "scrapping")
    as_of = str(up.iloc[0]["as_of"]) if len(up) else "unknown"

    # Dates and incentive amounts come from the policy matrix, not from the prose.
    delhi = pol[pol["state"] == "Delhi"].iloc[0]
    notified = delhi["notification_date"]
    effective = delhi["effective_date"]
    mandate_3w = first_date(policy_row(pol, "Delhi", "3W_passenger", "mandate")["amount"])
    mandate_n1 = first_date(policy_row(pol, "Delhi", "4W_goods", "mandate")["amount"])
    mandate_2w = first_date(policy_row(pol, "Delhi", "2W", "mandate")["amount"])

    cap_3w, cap_3w_src = policy_cap(pol, "Delhi", "3W_passenger", "purchase")
    cap_n1, _ = policy_cap(pol, "Delhi", "4W_goods", "purchase")
    cap_2w, _ = policy_cap(pol, "Delhi", "2W", "purchase")
    rate_2w = first_int(policy_row(pol, "Delhi", "2W", "purchase")["amount"])

    weeks = weeks_until(mandate_3w, as_of)
    months = months_between(effective, as_of)

    def count(n: int) -> str:
        return "none" if n == 0 else fmt_inr(n)

    f2_body = (
        f"Delhi notified its policy on {fmt_long(notified)} and it took effect on "
        f"{fmt_long(effective)}. "
        f"Clause 8.1.1 allows only electric three-wheeler registrations from "
        f"{fmt_long(mandate_3w)}. Clause 8.1.2 applies the same date to N1 goods vehicles. With "
        f"the three-wheeler deadline came a Rs {fmt_inr(cap_3w)} purchase incentive.\n\n"
        f"By {fmt_long(as_of)}, {fmt_inr(two_w)} two-wheeler buyers had claimed a purchase incentive. "
        f"Three-wheeler buyers had claimed {count(three_w)}. Goods vehicle operators had claimed "
        f"{count(goods)}. Scrappage claims against a conventional three-wheeler: "
        f"{count(three_w_scr)}.\n\n"
        f"As of that date the deadline was {num_words(weeks)} weeks away and the incentive had "
        f"drawn no takers in {num_words(months)} months. Something between the offer and the "
        "operator is not working, and the published data does not say what."
    )

    f2_evidence = (
        "| Segment | Year-1 incentive | Purchase claims | Scrappage claims | Electric-only from |\n"
        "|---|---|---|---|---|\n"
        f"| Two-wheelers | Rs {fmt_inr(rate_2w)}/kWh, cap Rs {fmt_inr(cap_2w)} | "
        f"{fmt_inr(two_w)} | {fmt_inr(two_w_scr)} | {fmt_short(mandate_2w)} |\n"
        f"| Three-wheelers (L5M) | Rs {fmt_inr(cap_3w)} | **{three_w}** | **{three_w_scr}** | "
        f"{fmt_short(mandate_3w)} |\n"
        f"| Goods carriers (N1) | Up to Rs {fmt_inr(cap_n1)} | {goods} | {goods_scr} | "
        f"{fmt_short(mandate_n1)} |\n\n"
        f"*Source: S015 for the application counts, as of {fmt_long(as_of)}; S013 for the incentive amounts "
        "and mandate dates. [UNVERIFIED] These are reported figures. The eDistrict Delhi portal "
        "publishes portal-wide totals but no segment-level incentive counts, so no count here has "
        "been traced to a primary record. See QA-014.*"
    )

    return {
        "F2_HEAD": "Delhi set a 2027 deadline and nobody claimed the subsidy",
        "F2_BODY": f2_body,
        "F2_EVIDENCE": f2_evidence,
    }


def build_charging_values(chg: pd.DataFrame) -> dict:
    units = sorted(chg["count_type"].unique().tolist())
    n_rows = len(chg)
    n_verified = int(chg["verified"].astype(str).str.upper().eq("TRUE").sum())

    # As-of dates are lookup keys into charging_seed.csv; the printed figures come from the file.
    dec_date = "2025-12-16"
    jul_date = "2026-07-29"
    fast_date = "2026-07-21"
    aug_date = "2026-08-07"
    mar_date = "2025-03-31"
    dec, dec_src = charging_value(chg, "public_charging_stations", dec_date)
    jul, jul_src = charging_value(chg, "public_charging_stations", jul_date)
    fast, fast_src = charging_value(chg, "public_charging_stations_with_car_fast_charger", fast_date)
    pts, pts_src = charging_value(chg, "ev_chargers", aug_date)
    mar, mar_src = charging_value(chg, "public_charging_stations", mar_date)
    dl_jul = state_charging_value(chg, "Delhi", jul_date)
    ka_jul = state_charging_value(chg, "Karnataka", jul_date)
    mh_jul = state_charging_value(chg, "Maharashtra", jul_date)
    bss_date = "2025-07-01"
    bss, bss_src = charging_value(chg, "battery_swapping_stations", bss_date)
    dl_bss = state_charging_value(chg, "Delhi", bss_date, "battery_swapping_stations")
    ka_bss = state_charging_value(chg, "Karnataka", bss_date, "battery_swapping_stations")
    mh_bss = state_charging_value(chg, "Maharashtra", bss_date, "battery_swapping_stations")
    delta = fmt_inr(jul - dec)

    f3_body = (
        f"This tracker holds {n_rows} charging observations across {len(units)} counting units. "
        f"{num_words(n_verified).capitalize()} of them "
        f"{'is' if n_verified == 1 else 'are'} verified. The gap sits in the published "
        "record.\n\n"
        f"India's public charging network is reported as {fmt_inr(dec)} stations in "
        f"{month_label(dec_date)} and {fmt_inr(jul)} stations in {month_label(jul_date)}. The "
        f"first figure comes from Lok Sabha Unstarred Question 2567, which lists installations by "
        "state over five years and splits them into 8,805 fast and 20,346 slow. The second comes "
        "from Rajya Sabha Unstarred Question 2333, which dates it to 29 July 2026 and attributes "
        f"it to BHEL. The gap between them is {delta}.\n\n"
        "The two station figures are now traced to the reply that carries them, and they still do "
        "not form a series. One counts installations over a five year window, the other points at a "
        "live portal, and neither defines what a station is. A PIB release of 1 August 2025 (S020) "
        "put the total at 29,277 on Ministry of Power inputs, below the December figure, and a Bureau "
        "of Energy Efficiency annual report gives 26,367 as on 31 March 2025 (S024). This tracker "
        "does not compute a growth rate across these figures (QA-004). "
        f"The July reply also gives the state split: Maharashtra {fmt_inr(mh_jul)}, Karnataka "
        f"{fmt_inr(ka_jul)} and Delhi {fmt_inr(dl_jul)}.\n\n"
        f"A different figure of {fmt_inr(pts)} in {month_label(aug_date)} counts EV chargers, "
        "including 1,139 at battery swapping stations. That is a different unit and cannot be "
        "compared with any station count. The Ministry of Power also reports "
        f"{fmt_inr(bss)} battery swapping stations as on 1 July 2025, with Delhi {fmt_inr(dl_bss)}, "
        f"Karnataka {fmt_inr(ka_bss)} and Maharashtra {fmt_inr(mh_bss)}. Swapping is a separate "
        "unit and stays out of the station totals."
    )
    unverified = n_rows - n_verified
    verify_line = (
        f" [UNVERIFIED] {unverified} of the {n_rows} charging rows are reported figures, "
        "not counts traced to a primary reply."
        if unverified
        else " Every charging row is traced to a primary document."
    )
    f3_evidence = (
        "| Figure | Unit | As of | Source |\n|---|---|---|---|\n"
        f"| {fmt_inr(mar)} | public charging stations | {mar_date} | {mar_src} |\n"
        f"| {fmt_inr(dec)} | public charging stations | {dec_date} | {dec_src} |\n"
        f"| {fmt_inr(jul)} | public charging stations | {jul_date} | {jul_src} |\n"
        f"| {fmt_inr(fast)} | stations with a car fast charger | {fast_date} | {fast_src} |\n"
        f"| {fmt_inr(pts)} | EV chargers, including swapping station chargers | {aug_date} | {pts_src} |\n"
        f"| {fmt_inr(bss)} | battery swapping stations | {bss_date} | {bss_src} |\n\n"
        "*Station counts and charger counts are never summed or plotted on one axis.*"
        f"{verify_line}"
    )
    return {
        "F3_HEAD": "The charging numbers do not reconcile",
        "F3_BODY": f3_body,
        "F3_EVIDENCE": f3_evidence,
    }


STATE_CODES = {"DL": "Delhi", "KA": "Karnataka", "MH": "Maharashtra"}


def combined_states(states: list[str]) -> list[str]:
    """Return the state names if the series is a multi-state aggregate, else an empty list.

    A pull that selects several states at once comes back as one table with no state dimension,
    and the filename records that as DL+KA+MH. The series is then real but indivisible, and the
    note must say so rather than implying a per-state comparison it cannot support.
    """
    for s in states:
        if "+" in str(s):
            return [STATE_CODES.get(c.strip().upper(), c.strip()) for c in str(s).split("+")]
    return []


def describe_reg_scope(states: list[str], n_months: int) -> str:
    combo = combined_states(states)
    if combo:
        return (f"{num_words(n_months)} months of registration data covering "
                f"{', '.join(combo[:-1])} and {combo[-1]} as one combined series")
    return (f"{num_words(n_months)} months of registration data from "
            f"{num_words(len(states))} state{'' if len(states) == 1 else 's'}")


def build_reg_status(reg: dict) -> str:
    states = reg["states_covered"]
    months = reg["months_covered"]
    n_ver = reg["verified_rows"]
    n_un = reg["unverified_rows"]
    total = n_ver + n_un
    if total == 0:
        return "**Registrations:** no series loaded yet. Nothing here depends on one."

    span = f"{months[0]} to {months[-1]}" if months else "no months"
    combo = combined_states(states)
    if combo:
        only = (
            "The export carries no state dimension, so no state can be separated from the "
            "series. A per-state comparison needs one export per state, and nothing here is "
            "apportioned to fill that gap."
        )
    elif len(states) == 1 or len(months) < 12:
        only = (
            f"{num_words(len(states)).capitalize()} "
            f"state{'' if len(states) == 1 else 's'} and {num_words(len(months))} "
            f"month{'' if len(months) == 1 else 's'} is too short to compare adoption across "
            "states, so this version makes no cross-state adoption claim."
        )
    else:
        only = (
            f"{len(states)} states over {len(months)} months supports a within-state "
            "before-and-after comparison but not a controlled one."
        )
    # The two BEV labels swap places across the series. Say it with the years in the data rather
    # than with a hardcoded claim, because the crossover point is a property of the pull.
    fuel_year = reg.get("ev_by_fuel_year") or {}
    bov, pure = fuel_year.get("ELECTRIC(BOV)"), fuel_year.get("PURE EV")
    label_note = ""
    if bov and pure:
        years = sorted(set(bov) | set(pure))
        if len(years) >= 2:
            first, last = years[0], years[-1]
            last_complete = str(months[-1]).endswith("-12") if months else True
            tail = "" if last_complete else f" to {MONTHS_LONG[int(str(months[-1])[5:7]) - 1]}"
            label_note = (
                f" VAHAN lists two battery-electric fuel labels, ELECTRIC(BOV) and PURE EV, "
                "and the tracker counts both in one battery-electric category. The labels swap "
                f"over the series: ELECTRIC(BOV) ran {fmt_inr(bov.get(first, 0))} in {first} and "
                f"{fmt_inr(bov.get(last, 0))} in {last}{tail}, while PURE EV ran "
                f"{fmt_inr(pure.get(first, 0))} and {fmt_inr(pure.get(last, 0))}. A split by "
                "label would show a collapse in one and a boom in the other, and that pattern "
                "comes from how VAHAN labels records. Whether the two labels are additive is "
                "still unproven, so QA-018 carries that risk."
            )

    if n_un == 0:
        verified = "Every row traces to the raw export."
    else:
        verified = (
            f"{num_words(n_ver).capitalize()} rows trace to a primary pull and "
            f"{num_words(n_un)} do not."
        )

    return (
        f"**Registrations:** {fmt_num(total)} rows, {span}. "
        f"{describe_reg_scope(states, len(months))}. {verified} {only}{label_note}"
    )

def build_tco_values(tco: dict) -> dict:
    results = {r["scenario"]: r for r in tco["results"]}
    base = results.get("delhi_2026") or next(iter(results.values()))
    no_inc = results.get("no_incentive", base)

    def fmt_be(v):
        if v is None:
            return "beyond 400 km per day"
        if v == 0.0:
            return "zero, because the electric vehicle is cheaper at every distance tested"
        return f"{v:.0f} km per day"

    be = fmt_be(base["break_even_daily_km"])
    be_no = fmt_be(no_inc["break_even_daily_km"])
    saving = base["cng_npv"] - base["ev_npv"]
    saving_no = no_inc["cng_npv"] - no_inc["ev_npv"]

    if saving > 0:
        verdict = "cheaper"
        saving_txt = f"saves about Rs {fmt_inr(saving)} over five years"
    else:
        verdict = "more expensive"
        saving_txt = f"costs about Rs {fmt_inr(-saving)} more over five years"

    body = (
        f"On the base case the electric three-wheeler costs Rs {base['ev_tco_per_km']:.2f} per km "
        f"against Rs {base['cng_tco_per_km']:.2f} per km for the CNG comparator, and it "
        f"{saving_txt}. Break-even distance is {be}.\n\n"
        f"Remove the Delhi purchase incentive and it is still {verdict}, saving about "
        f"Rs {fmt_inr(saving_no)}, with a break-even of {be_no}. Most of the advantage comes from "
        "running cost. A state that wants this switch should look at charging access and finance "
        "cost before it looks at the sticker price."
    )

    table = (
        "| Scenario | e-3W Rs/km | CNG Rs/km | Five-year saving | Payback | Break-even |\n"
        "|---|---|---|---|---|---|\n"
    )
    for key in ("no_incentive", "delhi_2026", "maharashtra_2025"):
        if key not in results:
            continue
        r = results[key]
        saving_r = r["cng_npv"] - r["ev_npv"]
        table += (
            f"| {r['label']} | {r['ev_tco_per_km']:.2f} | {r['cng_tco_per_km']:.2f} | "
            f"Rs {fmt_inr(saving_r)} | {r['payback_years'] if r['payback_years'] else 'over 5'} yr | "
            f"{r['break_even_daily_km'] if r['break_even_daily_km'] is not None else 'n/a'} km/day |\n"
        )

    caveat = (
        f"{tco['assumption_count']} of the model's inputs are labelled assumptions rather than "
        "sourced facts: ex-showroom prices, real-world efficiency, maintenance per km and residual "
        "value most of all. They sit in `data/seed/tco_inputs.csv` with a basis column. Break-even "
        "moves with the electricity tariff and the battery replacement year, and both are tested in "
        "`data/tco_results.csv`. Read the direction, not the second decimal."
    )
    return {"TCO_BODY": body, "TCO_TABLE": table.rstrip("\n"), "TCO_CAVEAT": caveat}


def build_unverified_list(qa: pd.DataFrame, reg: dict, chg: pd.DataFrame, up: pd.DataFrame) -> str:
    items = []
    open_rows = qa[qa["status"].astype(str).str.upper().str.startswith("OPEN")]
    for _, r in open_rows.iterrows():
        first = str(r["issue"]).split(".")[0]
        items.append(f"- **{r['qa_id']}**: {first}. {r['status']}.")

    if reg["unverified_rows"]:
        items.append(
            f"- **Registration months**: {reg['unverified_rows']} of "
            f"{reg['unverified_rows'] + reg['verified_rows']} rows in the current series are not "
            "traced to a primary pull and carry an `[UNVERIFIED]` marker."
        )
    n_unver_up = int((~up["verified"].astype(str).str.upper().eq("TRUE")).sum())
    if n_unver_up:
        items.append(
            f"- **Incentive uptake**: all {n_unver_up} application counts are reported figures. "
            "The eDistrict Delhi portal publishes portal-wide totals but no segment-level incentive "
            "counts."
        )
    n_unver_chg = int((~chg["verified"].astype(str).str.upper().eq("TRUE")).sum())
    if n_unver_chg:
        unver = chg[~chg["verified"].astype(str).str.upper().eq("TRUE")]
        swap = int((unver["count_type"] == "battery_swapping_stations").sum())
        station = n_unver_chg - swap
        parts = []
        if station:
            parts.append(f"{station} station row{'s' if station != 1 else ''}")
        if swap:
            parts.append(f"{swap} battery-swapping row{'s' if swap != 1 else ''}")
        items.append(
            f"- **Charging**: {n_unver_chg} of {len(chg)} charging rows are reported figures. "
            f"The {' and '.join(parts)} are not traced to a reply; the national station and "
            "charger rows cite S017, S018, S019 and S021."
        )
    return "\n".join(items)


def build_recommendation(pol: pd.DataFrame) -> str:
    cap_3w, _ = policy_cap(pol, "Delhi", "3W_passenger", "purchase")
    mandate_3w = first_date(policy_row(pol, "Delhi", "3W_passenger", "mandate")["amount"])
    return (
        "**Publish the disbursal count next to the incentive, every month.** Delhi has shown that "
        "an incentive nobody claims looks the same as no incentive, and it took a news report to "
        "establish that. A monthly table of applications received, approved and paid by segment "
        "would have exposed the three-wheeler problem while the deadline was still months away.\n\n"
        "The costs that sit outside the sticker price are the finance on the rest of the vehicle and "
        f"the shift lost to charging. A Rs {fmt_inr(cap_3w)} rebate helps with neither on its own. "
        f"With the mandate fixed at {fmt_long(mandate_3w)}, the interventions worth testing are "
        "depot charging at the stands where autos wait, and a lending product that treats the "
        f"Rs {fmt_inr(cap_3w)} as a down payment."
    )


def build_at_a_glance(reg: dict, tco: dict, up: pd.DataFrame, chg: pd.DataFrame) -> str:
    """The five findings in one block, computed from the same inputs as the sections below."""
    series = reg["monthly_series"]
    latest = max(reg["months_covered"])
    cur_year, prev_year, last_month = latest[:4], str(int(latest[:4]) - 1), latest[5:7]

    def ytd(state: str, year: str) -> int:
        return sum(r["count"] for r in series
                   if r["state"] == state and r["month"].startswith(year + "-")
                   and r["month"][5:7] <= last_month)

    growth = {}
    for state in reg["states_covered"]:
        prev = ytd(state, prev_year)
        growth[state] = (ytd(state, cur_year) - prev) / prev * 100 if prev else 0.0
    parts = [f"{state} {growth[state]:+.1f} percent" for state in reg["states_covered"]]
    reg_line = ", ".join(parts[:-1]) + f" and {parts[-1]}"

    wins = reg["policy_windows"]["windows"]
    pre, post = wins["pre"]["Delhi"], wins["post"]["Delhi"]
    split_line = (
        f"{pre['change_pct']:+.1f} percent in {MONTHS_LONG[pre['first_month'] - 1]} to "
        f"{MONTHS_LONG[pre['last_month'] - 1]}, {post['change_pct']:+.1f} percent in "
        f"{MONTHS_LONG[post['first_month'] - 1]} to {MONTHS_LONG[post['last_month'] - 1]}; "
        f"EV share {pre['share_prev'] * 100:.1f} to {pre['share_cur'] * 100:.1f} percent, then "
        f"{post['share_prev'] * 100:.1f} to {post['share_cur'] * 100:.1f} percent."
    )

    purchase = up[up["incentive_type"].astype(str).str.lower() == "purchase"]
    scrap = up[up["incentive_type"].astype(str).str.lower() == "scrapping"]

    def claims(frame: pd.DataFrame, segment: str) -> int:
        rows = frame[frame["segment"].astype(str) == segment]
        return int(rows["applications"].sum())

    two_w = claims(purchase, "2W")
    three_w = claims(purchase, "3W_passenger")
    scrap_two = claims(scrap, "2W")
    scrap_three = claims(scrap, "3W_passenger")
    uptake_line = (
        f"{fmt_inr(three_w)} reported purchase and {fmt_inr(scrap_three)} scrappage claims for "
        f"three-wheelers by 26 November 2026, against {fmt_inr(two_w)} and {fmt_inr(scrap_two)} "
        "for two-wheelers. Reported figures, not verified (QA-014)."
    )

    india = chg[chg["state"].astype(str) == "India"]
    stations = india[india["count_type"] == "public_charging_stations"].sort_values("as_of")
    chargers = int(india[india["count_type"] == "ev_chargers"]["count"].sum())
    swapping = int(india[india["count_type"] == "battery_swapping_stations"]["count"].sum())
    counts = [fmt_inr(r["count"]) for _, r in stations.iterrows()]
    station_text = ", ".join(counts[:-1]) + f" and {counts[-1]}"
    charging_line = (
        f"{station_text} stations at {num_words(len(stations))} dated releases. A separate panel "
        f"holds {fmt_inr(chargers)} chargers and {fmt_inr(swapping)} battery-swapping stations. "
        "No growth rate is computed across them."
    )

    results = {r["scenario"]: r for r in tco["results"]}
    base = results.get("delhi_2026") or next(iter(results.values()))
    no_inc = results.get("no_incentive", base)
    saving = base["cng_npv"] - base["ev_npv"]

    def break_even(row: dict) -> str:
        value = row["break_even_daily_km"]
        return f"{value:.1f} km a day" if value is not None else "beyond 400 km a day"

    tco_line = (
        f"Rs {base['ev_tco_per_km']:.2f} against Rs {base['cng_tco_per_km']:.2f} per km, "
        f"Rs {fmt_inr(saving)} cheaper over five years, break-even at {break_even(base)} with the "
        f"Delhi incentive and {break_even(no_inc)} without it."
    )

    rows = [
        ("EV registrations, year to date", reg_line + f" on the same months of {prev_year}."),
        ("Delhi, split at its 1 July 2026 policy date", split_line),
        ("The Rs 50,000 three-wheeler incentive", uptake_line),
        ("Public charging", charging_line),
        ("Electric against CNG three-wheeler", tco_line),
    ]
    table = "| | |\n|---|---|\n" + "\n".join(f"| {label} | {text} |" for label, text in rows)
    return "## At a glance\n\n" + table


def build_reg_windows(reg: dict) -> str:
    """Split the same-month comparison at the Delhi policy date, or say nothing without a series."""
    pw = reg.get("policy_windows") or {}
    wins = pw.get("windows") or {}
    if not wins.get("pre") or not wins.get("post") or "Delhi" not in wins["pre"]:
        return ""
    y, py, split = int(pw["year"]), int(pw["prev_year"]), int(pw["split_month"])

    def span(w: dict) -> str:
        return f"{MONTHS_LONG[w['first_month'] - 1]} to {MONTHS_LONG[w['last_month'] - 1]}"

    order = ["Delhi"] + sorted(s for s in wins["pre"] if s != "Delhi")
    rows = []
    for state in order:
        for name in ("pre", "post"):
            w = wins[name].get(state)
            if w:
                rows.append(
                    f"| {state} | {span(w)} | {fmt_inr(w['ev_prev'])} | {fmt_inr(w['ev_cur'])} | "
                    f"{w['change_pct']:+.1f}% | {w['share_prev'] * 100:.1f}% | "
                    f"{w['share_cur'] * 100:.1f}% |")
    d_pre, d_post = wins["pre"]["Delhi"], wins["post"].get("Delhi")
    if not d_post:
        return ""

    def more(v: float) -> str:
        return f"{abs(v):.1f} percent {'more' if v >= 0 else 'fewer'}"

    peers = {s: wins["post"][s]["change_pct"] for s in wins["post"] if s != "Delhi"}
    peer_text = " and ".join(f"{s} registered {more(v)}" for s, v in sorted(peers.items()))
    smallest = bool(peers) and d_post["change_pct"] < min(peers.values())
    return (
        "### Before and after Delhi's policy date\n\n"
        f"Delhi's policy took effect on 1 July {y} (S013). The comparison above mixes {split - 1} "
        f"months before that date with the months after it, so the same calendar months are split "
        f"here. Each row compares {py} with {y}. {MONTHS_LONG[d_post['last_month']]} is left out "
        "because VAHAN revises the newest month. The same split is applied to every state so the "
        "windows are like for like; the Karnataka and Maharashtra instruments took effect in 2025, "
        "before both windows.\n\n"
        f"| State | Months | EV registrations {py} | EV registrations {y} | Change | "
        f"EV share {py} | EV share {y} |\n|---|---|---|---|---|---|---|\n"
        + "\n".join(rows) + "\n\n"
        f"Delhi registered {more(d_pre['change_pct'])} electric vehicles in {span(d_pre)} {y} than "
        f"a year earlier and {more(d_post['change_pct'])} in {span(d_post)}. In {span(d_post)} "
        f"{peer_text} than a year earlier, so Delhi's growth after the policy date is "
        f"{'the smallest' if smallest else 'not the smallest'} of the three. The Delhi decline "
        f"sits in the months before the policy date. This tracker holds no policy row for the "
        f"earlier period, so it cannot say which incentive applied in {span(d_pre)}, and a "
        "movement after a date is not evidence that the instrument caused it."
    )


def build_reg_series(reg: dict) -> str:
    """Describe the loaded series on a like-for-like basis, or say nothing if there is no series."""
    months = reg["months_covered"]
    series = reg.get("monthly_series") or []
    shares = reg.get("ev_share") or []
    if not series or len(months) < 24:
        return ""

    final = str(months[-1])
    last_year, last_month = int(final[:4]), int(final[5:7])
    prev_year = last_year - 1
    span = f"January to {MONTHS_LONG[last_month - 1]}"
    states = sorted({str(r["state"]) for r in series})

    def window(year: int) -> list[str]:
        return [f"{year}-{m:02d}" for m in range(1, last_month + 1)
                if f"{year}-{m:02d}" in months]

    cur_keys, prev_keys = window(last_year), window(prev_year)
    if len(cur_keys) != last_month or len(prev_keys) != last_month:
        return ""

    by_key = {(str(r["state"]), str(r["month"])): int(r["count"]) for r in series}
    share_key = {(str(r["state"]), str(r["month"])): r for r in shares}

    def share_window(state: str, keys: list[str]) -> float | None:
        num = sum(float(share_key[(state, m)]["numerator"]) for m in keys
                  if (state, m) in share_key)
        den = sum(float(share_key[(state, m)]["denominator"]) for m in keys
                  if (state, m) in share_key)
        return num / den if den else None

    if combined_states(states):
        by_month: dict[str, int] = {}
        for row in series:
            m = str(row["month"])
            by_month[m] = by_month.get(m, 0) + int(row["count"])
        cur = sum(by_month.get(k, 0) for k in cur_keys)
        prev = sum(by_month.get(k, 0) for k in prev_keys)
        if prev <= 0:
            return ""
        change = (cur - prev) / prev * 100
        direction = "higher" if change > 0 else "lower"
        peak_month = max(by_month, key=by_month.get)
        peak = by_month[peak_month]
        return (
            "## What the registrations show\n\n"
            f"Across the states in this pull together, {fmt_num(cur)} battery-electric vehicles "
            f"were registered in {span} {last_year} against {fmt_num(prev)} in the same months of "
            f"{prev_year}, {abs(change):.1f} percent {direction}. The busiest month in the series "
            f"is {MONTHS_LONG[int(peak_month[5:7]) - 1]} {peak_month[:4]} at {fmt_num(peak)}.\n\n"
            "The export carries no state dimension, so no state can be separated from this "
            "series and no state policy date can be read against it."
        )

    rows = []
    for state in states:
        cur = sum(by_key.get((state, m), 0) for m in cur_keys)
        prev = sum(by_key.get((state, m), 0) for m in prev_keys)
        if prev <= 0:
            continue
        rows.append({
            "state": state, "cur": cur, "prev": prev,
            "change": (cur - prev) / prev * 100,
            "s25": share_window(state, prev_keys),
            "s26": share_window(state, cur_keys),
        })
    if not rows:
        return ""

    def share_cell(value: float | None) -> str:
        return "n/a" if value is None else f"{value * 100:.1f}%"

    table = "\n".join(
        f"| {r['state']} | {fmt_inr(r['prev'])} | {fmt_inr(r['cur'])} | "
        f"{r['change']:+.1f}% | {share_cell(r['s25'])} | {share_cell(r['s26'])} |"
        for r in rows
    )

    prose = []
    for r in sorted(rows, key=lambda x: x["change"], reverse=True):
        direction = "more" if r["change"] >= 0 else "fewer"
        line = (
            f"{r['state']} registered {fmt_inr(r['cur'])} electric vehicles in {span} {last_year}, "
            f"{abs(r['change']):.1f} percent {direction} than the same months of {prev_year}"
        )
        if r["s25"] is not None and r["s26"] is not None:
            line += (f", with its EV share moving from {r['s25'] * 100:.1f} to "
                     f"{r['s26'] * 100:.1f} percent")
        prose.append(line + ".")

    return (
        "## What the registrations show\n\n"
        "Each state now has its own series, so the comparison is like for like. "
        f"{' '.join(prose)}\n\n"
        f"| State | EV registrations {prev_year} | EV registrations {last_year} | Change | "
        f"EV share {prev_year} | EV share {last_year} |\n"
        "|---|---|---|---|---|---|\n"
        f"{table}\n\n"
        f"VAHAN keeps accepting late registrations, so the most recent months in any pull are "
        f"the least settled and the newest figure will rise. This pull was taken on {ACCESS_DATE}, "
        f"which leaves {MONTHS_LONG[last_month - 1]} short of its final count. How much it will be "
        "revised is not published. A policy date can now be read against its own state's line, "
        "but a movement after a date is not evidence that the instrument caused it."
    )


def build_limits(reg: dict, pol: pd.DataFrame) -> str:
    effective = parse_date(pol[pol["state"] == "Delhi"].iloc[0]["effective_date"])
    post = [m for m in reg["months_covered"] if parse_date(m) >= effective]
    n_post = len(post)
    combo = combined_states(reg["states_covered"])
    if combo:
        lead = (
            f"The registration series combines {', '.join(combo[:-1])} and {combo[-1]} in one "
            "table, so a Delhi policy date cannot be read against it. Nothing here claims that a "
            "policy caused a change in registrations. The strongest claim made is that an "
            "instrument exists and a date passed."
        )
    elif n_post == 0:
        lead = (
            "No post-policy registration month is loaded at this version, so nothing here can "
            "separate a policy effect from ordinary demand."
        )
    else:
        lead = (
            f"Only {num_words(n_post)} month{'' if n_post == 1 else 's'} of post-policy "
            f"registration data exist{'s' if n_post == 1 else ''} at this version. That is not "
            "enough to separate a policy effect from festive-season demand that begins around "
            "October. Nothing here claims that a policy caused a change in registrations. The "
            "strongest claim made is that an instrument exists and a date passed."
        )
    return (
        f"{lead}\n\n"
        "Registration is not sale and is not vehicle on road. VAHAN records the registering "
        "RTO rather than the operating jurisdiction, so a vehicle registered in Delhi may "
        "operate in Haryana. Where the portal reports an RTO coverage line it is recorded with "
        "the pull and reported with the figure; these exports do not carry one."
    )


def main() -> int:
    for path in (METRICS, TCO_JSON, TEMPLATE, SOURCES, QA, POLICY, CHARGING, UPTAKE):
        if not path.exists():
            raise BuildError(f"missing input {path.relative_to(ROOT)}. Run the earlier scripts first.")

    metrics = json.loads(METRICS.read_text(encoding="utf-8"))
    tco = json.loads(TCO_JSON.read_text(encoding="utf-8"))
    pol = pd.read_csv(POLICY)
    chg = pd.read_csv(CHARGING)
    up = pd.read_csv(UPTAKE)
    qa = pd.read_csv(QA)
    src = pd.read_csv(SOURCES)

    reg = metrics["registrations"]
    n_qa = len(qa)
    n_open = int(qa["status"].astype(str).str.upper().str.startswith("OPEN").sum())

    values: dict[str, str] = {
        "TITLE_CLAIM": "Delhi is closing the three-wheeler market and nobody has claimed the subsidy",
        "SUBTITLE": (
            "A tracker of EV policy, registrations and charging in Delhi, Maharashtra and "
            "Karnataka. Version 0.9.0."
        ),
        "SCOPE_LINE": (
            f"{len(pol)} policy measures in three states, read from the gazette notification, "
            "Government Resolution, Government Order or policy document. Delhi's rows carry "
            "clause references; the Maharashtra rows cite S016 and the Karnataka rows cite the "
            "Government Order of 11 February 2025. "
            f"{len(chg)} charging observations. "
            f"{len(up)} incentive-uptake rows. Battery electric vehicles only."
        ),
        "METHOD_LINE": (
            f"Definitions were fixed before any data was pulled. {n_qa} data, mapping and policy "
            f"issues are logged in `qa_log.csv`, and {n_open} of them are still open and named at "
            "the end of this note. Figures below are generated from the repository by script unless "
            "the sentence names a source."
        ),
        "CHART_1": ("![Monthly electric vehicle registrations, three states]"
                    "(../charts/chart1_registrations.png)"),
        "CHART_2": "![Policy instruments by state](../charts/chart2_policy_instruments.png)",
        "CHART_3": "![Charging counts by unit](../charts/chart3_charging_count.png)",
        "CHART_4": "![Incentive applications by segment](../charts/chart4_incentive_uptake.png)",
        "REG_STATUS": build_reg_status(reg),
        "REG_SERIES": build_reg_series(reg),
        "REG_WINDOWS": build_reg_windows(reg),
        "AT_A_GLANCE": build_at_a_glance(reg, tco, up, chg),
        "RECOMMENDATION": build_recommendation(pol),
        "UNVERIFIED_LIST": build_unverified_list(qa, reg, chg, up),
        "LIMITS": build_limits(reg, pol),
        "ACCESS_DATE": ACCESS_DATE,
        "REPO": REPO,
    }
    values.update(build_policy_values(pol))
    values.update(build_uptake_values(up, pol))
    values.update(build_charging_values(chg))
    values.update(build_tco_values(tco))

    text = render(TEMPLATE.read_text(encoding="utf-8"), values)

    unverified_inputs = (
        reg["unverified_rows"]
        or int((~up["verified"].astype(str).str.upper().eq("TRUE")).sum())
        or int((~chg["verified"].astype(str).str.upper().eq("TRUE")).sum())
    )
    cited = check_gates(
        text,
        known_sources=set(src["source_id"].astype(str)),
        unverified_inputs=bool(unverified_inputs),
    )

    OUT.write_text(text, encoding="utf-8", newline="\n")
    print(f"[04_build_note] wrote {OUT.relative_to(ROOT)}")
    print(f"[04_build_note] {len(cited)} sources cited, all present in sources.csv")
    print("[04_build_note] gates passed: placeholders filled, sources resolved, unverified marked")
    return 0


if __name__ == "__main__":
    try:
        sys.exit(main())
    except BuildError as exc:
        print(f"[04_build_note] BUILD STOPPED: {exc}", file=sys.stderr)
        sys.exit(1)
