# PRD: India EV Policy, Registration and TCO Tracker

| Field | Value |
|---|---|
| Product | India EV Tracker (v0.9.0) |
| Repository | `india-ev-tracker` |
| Author | Pranjal Singh |
| Status | Portfolio PRD, written retrospectively on 21 December 2026 from the repository's verified outputs |
| Evidence base | `README.md`, `note/EV_Note_v1.md`, `deck/`, `definitions.md`, `qa_log.csv`, `sources.csv` in this repository |

**Note on timing.** This document states the problem, users, requirements, edge cases and success metrics in a product-spec format. The build predates the document and every figure below comes from the repository. The tracker covers three states: Delhi, Maharashtra and Karnataka. Battery-electric vehicles only.

---

## 1. Problem

Anyone trying to follow India's electric-vehicle transition runs into the same four problems:

1. **Numbers do not agree.** Charging stations, chargers and swap units are published by different bodies, with no shared definition, and are routinely added together or turned into growth rates they cannot support.
2. **Policy is buried in gazettes.** A mandate that changes who can register what is often not in the launch coverage, and its detail sits in a notification clause.
3. **EV share hides the story.** A state can lead on EV share and still be the weakest grower; an annual number hides the months that matter.
4. **TCO is argued from sticker price.** Running cost, incentives and daily utilisation decide whether an electric commercial vehicle pays back.

## 2. Goals and non-goals

**Goals**
- Build one reproducible tracker across registrations, policy, charging and total cost of ownership, in which every figure is generated from data in the repository.
- Never blend figures that count different things: flow and stock kept apart; stations, chargers and swap units never summed; no growth rate across a definition change.
- Put every number on a source with a publisher, document date and access date; mark anything reported but not verified.
- Turn the data into a written note, a deck and a clear recommendation.

**Non-goals**
- A national database of every state's EV policy. Scope is Delhi, Maharashtra and Karnataka.
- Real-time data. Pulls are snapshots and are dated.
- Forecasting EV sales.

## 3. Users and jobs

| User | Job to be done |
|---|---|
| **Policy analyst / consultant** (primary) | Understand what each state's instruments do and how registrations moved against them |
| **Fleet or commercial-vehicle operator** (secondary) | Know whether an electric three-wheeler beats CNG on total cost, and at what daily distance |
| **Journalist or editor** (secondary) | Quote a number that comes with a source, a date and a caveat |
| **Reviewer of the work** (tertiary) | Rebuild every figure and see every open question |

## 4. User stories

| # | Story | Acceptance |
|---|---|---|
| U1 | As an analyst, I want registrations and battery-electric share by state and month, so I can separate growth from share | 35 months of VAHAN data; share = battery-electric registrations ÷ all fuelled registrations in the same state and month |
| U2 | As a policy analyst, I want each policy instrument at clause level with its date, so I can reason about a mandate and an incentive | Clause-level policy matrix for three states; Delhi mandate dated 1 January 2027 with a Rs 50,000 incentive |
| U3 | As an editor, I want each figure tied to a source and date, and flagged when unverified | `sources.csv` with publisher, document date, access date and URL; `[UNVERIFIED]` marker in the note for reported-only counts |
| U4 | As an analyst, I want a warning when a policy-date movement is not evidence of causation | Delhi January to June 9.1% lower and July to October 21.4% higher, split at 1 July; stated that no policy row exists for the earlier period |
| U5 | As an operator, I want a five-year total cost of ownership for an electric three-wheeler against a CNG comparator, with and without the incentive | Rs 3.60/km vs Rs 4.47/km; Rs 1,30,191 five-year saving; break-even 49.5 km/day with incentive, 68.9 without |
| U6 | As a careful analyst, I want the tracker to refuse to compute a growth rate when the definitions do not match | Four charging figures from four documents, each published with its date and source; no growth rate computed |
| U7 | As a reviewer, I want the note and the deck generated from the data, so they cannot drift from it | `04_build_note.py` generates the note; `check.py --sync` fails if a generated file is out of date |

## 5. Requirements

**Functional**
- **Data:** raw downloads untouched under `data/raw/` with a manifest; cleaned registrations under `data/clean/` with a cleaning log; seeds under `data/seed/` where each row carries a source id.
- **Metrics:** registrations by state and month; battery-electric share; charging counts by unit; incentive uptake by segment; five-year TCO; computed into `data/metrics.json`.
- **Policy:** clause-level matrix across the three states; each instrument dated and sourced; earlier Delhi periods left empty rather than back-filled.
- **TCO model:** electric three-wheeler against a CNG comparator; base case with the Delhi year-one incentive and a without-incentive case; break-even in km/day.
- **Outputs:** four generated charts; the research note; a nine-slide consulting deck and its slide map.
- **QA:** `qa_log.csv` for every data and policy question with what was done about it; 15 source conflicts logged and 8 closed.

**Non-functional**
- **Definitions first:** battery-electric only (hybrids, plug-in hybrids and fuel-cell excluded); `EV share` denominator excludes `NOT APPLICABLE` trailer registrations.
- **Discipline rules:** flow (registrations) and stock (chargers) kept apart; stations, chargers and swap units never summed or drawn on one axis; no rate computed across a definition change.
- **Reproducibility:** `python run_all.py` then `python check.py --sync`; CI on Python 3.11 and 3.12.
- **Fresh VAHAN pulls** require a solved CAPTCHA and are manual.

## 6. Edge cases and how the product handles them

| Edge case | Handling |
|---|---|
| Four charging figures: 26,367 stations (Mar 2025), 29,151 (Dec 2025), 52,718 (Jul 2026), 67,657 chargers (Aug 2026) | Published each with date, source and unit; no growth rate between them |
| Battery-swapping stations are counted separately | Never added to stations or chargers |
| Delhi's incentive counts come from a news report; the eDistrict portal publishes only portal-wide totals | Carries an `[UNVERIFIED]` marker in the note |
| Delhi's earlier policy period has no row | Wave split at 1 July 2026 and stated as a movement, not an effect |
| VAHAN revises figures backwards; November 2026 pull is short | Pull dates recorded; figures marked as rising |
| VAHAN lists `ELECTRIC(BOV)` and `PURE EV` as separate labels; additivity unproven | Reported as one battery-electric category; additivity flagged |
| Registration is not sale and not vehicle on road | Stated as a limit; a Delhi-registered vehicle may operate in Haryana |
| Trailer registrations labelled `NOT APPLICABLE` | Kept out of the fuelled-registration denominator |

## 7. Wireframe: note and deck

```
NOTE (generated from metrics.json)            DECK (nine slides)
+------------------------------------+        +----------------------------------+
| Headline: Delhi mandate + uptake   |        | 1  Title / question              |
+------------------------------------+        | 2  Why this matters              |
| Registrations, Jan-Nov            |        | 3  What we measured              |
| state | 2025 | 2026 | chg | share  |        | 4  Registrations: two-series     |
| Delhi |  ... | ...  | +6.3% | ...  |        | 5  Delhi after the policy date   |
| Karnataka | ... | ... | +52.5% | ...|        | 6  The subsidy nobody claimed    |
| Maharashtra | ...| ... | +50.1% | ...|       | 7  E-3W vs CNG: TCO & break-even |
+------------------------------------+        | 8  Charging counts do not reconcile
| The subsidy nobody claimed         |        | 9  Recommendation / limits       |
| 12,584 2W | 0 3W | 37 goods      |        +----------------------------------+
+------------------------------------+
| E-3W TCO: Rs 3.60 vs Rs 4.47 / km  |
| Break-even: 49.5 / 68.9 km per day |
+------------------------------------+
| Charging: four figures, no rate    |
+------------------------------------+
```

## 8. Success metrics

| Metric | Target | Outcome |
|---|---|---|
| Coverage | Three states, monthly | 35 months of VAHAN registrations; 23 measures |
| A finding not in the launch coverage | Present the mandate and the uptake gap | Delhi's 1 January 2027 electric-only three-wheeler mandate; five weeks before the deadline 12,584 two-wheelers and no three-wheelers had claimed the incentive |
| Monetised recommendation | Yes | E-3W Rs 3.60/km vs CNG Rs 4.47/km; Rs 1,30,191 over five years; break-even 49.5 km/day with the incentive, 68.9 without |
| Source integrity | Every figure sourced and dated | `sources.csv`, `qa_log.csv`, build script fails on an uncited source |
| Reproducibility | Note and deck regenerated from data | `check.py --sync` passes in CI |

## 9. Risks and limitations (stated, not hidden)

- The 12,584 / 0 / 37 incentive counts are reported figures, not a downloaded register.
- A movement after a policy date is not evidence that the policy caused it.
- Registrations are a flow, not sales or vehicles on the road.
- VAHAN revises backwards; the newest month is always understated.
- The TCO is a model on stated assumptions, not an observed fleet record.

## 10. What would come next

- Locate the Transport Department incentive dashboard to replace the reported counts.
- Add the remaining high-volume states.
- Extend the TCO to include resale value and financing cost.
- A monthly refresh routine that keeps the integration discipline intact.
