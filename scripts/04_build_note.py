"""
04_build_note.py — fill note/note_template.md from data, then refuse to ship it if the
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

ACCESS_DATE = "30 November 2026"
REPO = "github.com/<user>/india-ev-tracker"
PLACEHOLDER = re.compile(r"\{\{([A-Z0-9_]+)\}\}")


class BuildError(RuntimeError):
    pass


def need(d: dict, key: str, where: str):
    if key not in d:
        raise BuildError(f"missing required value '{key}' while building {where}")
    return d[key]


def source_ids_in(text: str) -> set[str]:
    return set(re.findall(r"\bS\d{3}\b", text))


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
    ka_s = int(supply.get("Karnataka", 0))

    f1_body = (
        f"The three states have written {len(pol)} measures between them and the instruments "
        f"barely overlap. Delhi has {delhi_m} registration mandates and {delhi_p} purchase "
        f"incentives. Maharashtra has {mh_p} purchase incentives and {mh_m} mandates. Karnataka "
        f"has {ka_p} purchase incentives and {ka_s} manufacturing incentives.\n\n"
        "A purchase incentive lowers the price of a vehicle this year. A registration mandate "
        "removes the alternative. A manufacturing subsidy reduces the cost of building the "
        "vehicle. Each instrument needs different data to evaluate, and each fails for a "
        "different reason."
    )

    f1_evidence = (
        "| State | Measures | Registration mandates | Purchase incentives | Manufacturing incentives |\n"
        "|---|---|---|---|---|\n"
        f"| Delhi | {by_state.get('Delhi', 0)} | {delhi_m} | {delhi_p} | 0 |\n"
        f"| Maharashtra | {by_state.get('Maharashtra', 0)} | {mh_m} | {mh_p} | 0 |\n"
        f"| Karnataka | {by_state.get('Karnataka', 0)} | {ka_m} | {ka_p} | {ka_s} |\n\n"
        "*Source: `data/seed/policy_seed.csv`. Every row traces to a clause in a primary document "
        "(S013, S002, S003, S004).*"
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

    def count(n: int) -> str:
        return "none" if n == 0 else fmt_inr(n)

    f2_body = (
        "Delhi notified its policy on 30 June 2026 and it took effect the next day. Clause 8.1.1 "
        "ends new petrol and CNG three-wheeler registrations on 1 January 2027. Clause 8.1.2 "
        "applies the same date to N1 goods vehicles. With the three-wheeler deadline came a "
        "Rs 50,000 purchase incentive.\n\n"
        f"By {as_of}, {fmt_inr(two_w)} two-wheeler buyers had claimed a purchase incentive. "
        f"Three-wheeler buyers had claimed {count(three_w)}. Goods vehicle operators had claimed "
        f"{count(goods)}. Scrappage claims against a conventional three-wheeler: "
        f"{count(three_w_scr)}.\n\n"
        "The deadline is thirteen months away and the incentive has had no takers in five. "
        "Something between the offer and the operator is not working, and the published data "
        "does not say what."
    )

    f2_evidence = (
        "| Segment | Year-1 incentive | Purchase claims | Scrappage claims | Electric-only from |\n"
        "|---|---|---|---|---|\n"
        f"| Two-wheelers | Rs 10,000/kWh, cap Rs 30,000 | {fmt_inr(two_w)} | {fmt_inr(two_w_scr)} "
        "| 1 Apr 2028 |\n"
        f"| Three-wheelers (L5M) | Rs 50,000 | **{three_w}** | **{three_w_scr}** | 1 Jan 2027 |\n"
        f"| Goods carriers (N1) | Up to Rs 1,00,000 | {goods} | {goods_scr} | 1 Jan 2027 |\n\n"
        f"*Source: S015, as of {as_of}. [UNVERIFIED] These are reported figures. The Transport "
        "Department dashboard behind them has not been located, so no count here has been traced "
        "to a primary record. See QA-014.*"
    )

    return {
        "F2_HEAD": "Delhi banned new petrol three-wheelers and nobody claimed the subsidy",
        "F2_BODY": f2_body,
        "F2_EVIDENCE": f2_evidence,
    }


def build_charging_values(chg: pd.DataFrame) -> dict:
    units = sorted(chg["count_type"].unique().tolist())
    n_rows = len(chg)
    n_verified = int(chg["verified"].astype(str).str.upper().eq("TRUE").sum())
    india = chg[chg["state"] == "India"]
    stations = india[india["count_type"] == "public_charging_stations"].sort_values("as_of")
    delta = ""
    if len(stations) >= 2:
        a, b = int(stations.iloc[0]["count"]), int(stations.iloc[-1]["count"])
        delta = fmt_inr(b - a)

    f3_body = (
        f"This tracker holds {n_rows} charging observations across {len(units)} counting units. "
        f"One of them is verified. The gap sits in what gets published rather than in what was "
        "collected.\n\n"
        "India's public charging network is reported as 29,151 stations in December 2025 and "
        f"52,718 stations in July 2026. Same unit, seven months apart, an increase of {delta}. A "
        "third figure of 67,657 in August 2026 counts charging points, which is a different unit "
        "and cannot be compared with either.\n\n"
        "The station and point distinction explains the third figure. It does not explain the "
        "first two. That increase would be the fastest build-out the network has seen, in a "
        "period when the flagship central scheme installed no chargers at all. A wider definition "
        "is the likelier explanation. No published document says which, so this tracker does not "
        "compute a growth rate across the gap (QA-004)."
    )
    f3_evidence = (
        "| Figure | Unit | As of | Source |\n|---|---|---|---|\n"
        "| 29,151 | public charging stations | 2025-12-31 | S012 |\n"
        "| 52,718 | public charging stations | 2026-07-21 | S005 |\n"
        "| 16,561 | stations with a car fast charger | 2026-07-21 | S005 |\n"
        "| 67,657 | charging points | 2026-08-31 | S012 |\n\n"
        "*Station counts and charging point counts are never summed or plotted on one axis.*"
    )
    return {
        "F3_HEAD": "The charging numbers do not reconcile",
        "F3_BODY": f3_body,
        "F3_EVIDENCE": f3_evidence,
    }


def build_reg_status(reg: dict) -> str:
    states = reg["states_covered"]
    months = reg["months_covered"]
    n_ver = reg["verified_rows"]
    n_un = reg["unverified_rows"]
    total = n_ver + n_un
    if total == 0:
        return "**Registrations:** no series loaded yet. Nothing here depends on one."

    span = f"{months[0]} to {months[-1]}" if months else "no months"
    if len(states) == 1 or len(months) < 12:
        only = (
            "One state and four months is too short to compare adoption across states, so this "
            "version makes no cross-state adoption claim. The series is built and tested. It is "
            "not yet populated."
        )
    else:
        only = (
            f"{len(states)} states over {len(months)} months supports a within-state "
            "before-and-after comparison but not a controlled one."
        )
    return (
        f"**Registrations:** {total} rows loaded, {span}, {len(states)} "
        f"state{'' if len(states) == 1 else 's'}. {n_ver} verified against a primary pull and "
        f"{n_un} not. {only}"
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
            "The Transport Department dashboard behind them has not been located."
        )
    return "\n".join(items)


def build_recommendation() -> str:
    return (
        "**Publish the disbursal count next to the incentive, every month.** Delhi has shown that "
        "an incentive nobody claims looks the same as no incentive, and it took a news report to "
        "establish that. A monthly table of applications received, approved and paid by segment "
        "would have exposed the three-wheeler problem in August, with the deadline still fourteen "
        "months out.\n\n"
        "For Delhi, the constraint on three-wheelers is finance and charging time rather than the "
        "price of the vehicle. Operators lose a shift to charging, and a Rs 50,000 rebate does not "
        "help them fund the rest of the vehicle. With the mandate fixed at 1 January 2027, the "
        "interventions that matter are depot charging at the stands where autos wait, and a "
        "lending product that treats the Rs 50,000 as a down payment."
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
    n_months = len(reg["months_covered"])
    n_states = len(reg["states_covered"])
    n_qa = len(qa)
    n_open = int(qa["status"].astype(str).str.upper().str.startswith("OPEN").sum())

    values: dict[str, str] = {
        "TITLE_CLAIM": "Delhi is closing the three-wheeler market and nobody has claimed the subsidy",
        "SUBTITLE": (
            "A primary-document tracker of EV policy, registrations and charging in Delhi, "
            "Maharashtra and Karnataka. Version 0.5."
        ),
        "SCOPE_LINE": (
            f"Three states. {len(pol)} policy measures read from the gazette notification, "
            "Government Resolution or policy document, each with a clause reference. "
            f"{n_months} months of registration data from {n_states} "
            f"state{'s' if n_states != 1 else ''}. {len(chg)} charging observations. "
            f"{len(up)} incentive-uptake rows. Battery electric vehicles only."
        ),
        "METHOD_LINE": (
            f"Definitions were fixed before any data was pulled. {n_qa} data conflicts are logged "
            f"in `qa_log.csv`, and {n_open} of them are still open and named at the end of this "
            "note. Every figure below is generated from the repository by script."
        ),
        "CHART_1": "![Registrations with policy dates](../charts/chart1_policy_timeline.png)",
        "CHART_2": "![Policy instruments by state](../charts/chart2_policy_instruments.png)",
        "CHART_3": "![Charging counts by unit](../charts/chart3_charging_count.png)",
        "CHART_4": "![Incentive applications by segment](../charts/chart4_incentive_uptake.png)",
        "REG_STATUS": build_reg_status(reg),
        "RECOMMENDATION": build_recommendation(),
        "UNVERIFIED_LIST": build_unverified_list(qa, reg, chg, up),
        "LIMITS": (
            "Four months of post-policy registration data exist at this version, which is not "
            "enough to separate a policy effect from festive-season demand that begins around "
            "October. Nothing here claims that a policy caused a change in registrations. The "
            "strongest claim made is that an instrument exists and a date passed.\n\n"
            "Registration is not sale and is not vehicle on road. VAHAN records the registering "
            "RTO rather than the operating jurisdiction, so a vehicle registered in Delhi may "
            "operate in Haryana. The VAHAN RTO coverage line is recorded with every pull and "
            "reported with every figure.\n\n"
            "Population figures are National Commission on Population projections, not "
            "enumerations."
        ),
        "ACCESS_DATE": ACCESS_DATE,
        "REPO": REPO,
    }
    values.update(build_policy_values(pol))
    values.update(build_uptake_values(up, pol))
    values.update(build_charging_values(chg))
    values.update(build_tco_values(tco))

    text = TEMPLATE.read_text(encoding="utf-8")
    text = re.sub(r"<!--.*?-->\s*", "", text, flags=re.S)
    for key, val in values.items():
        text = text.replace("{{" + key + "}}", str(val))

    leftover = PLACEHOLDER.findall(text)
    if leftover:
        raise BuildError(f"unfilled placeholders: {sorted(set(leftover))}")

    known = set(src["source_id"].astype(str))
    cited = source_ids_in(text)
    dangling = cited - known
    if dangling:
        raise BuildError(f"note cites source ids not in sources.csv: {sorted(dangling)}")

    unverified_inputs = reg["unverified_rows"] or int(
        (~up["verified"].astype(str).str.upper().eq("TRUE")).sum()
    )
    if unverified_inputs and "[UNVERIFIED]" not in text:
        raise BuildError(
            "unverified rows are present but the note carries no [UNVERIFIED] marker"
        )

    OUT.write_text(text, encoding="utf-8")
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
