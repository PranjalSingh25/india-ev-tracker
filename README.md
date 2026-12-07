# india-ev-tracker

[![CI](https://github.com/PranjalSingh25/india-ev-tracker/actions/workflows/ci.yml/badge.svg)](https://github.com/PranjalSingh25/india-ev-tracker/actions/workflows/ci.yml)

**Status (v0.8.6): policy matrix complete for three states with the Maharashtra GR read, three single-state all-fuel VAHAN pulls loaded, EV share computed per state and month, the charging counts traced to primary documents, the two battery-electric labels reported as one category, and a test suite with CI running on every push.**

**Start here:** [the note](note/EV_Note_v1.md) · [the 9-slide deck](deck/EV_Deck_Consulting_v1.pptx) (built at v0.6.2; [what has changed since](deck/CHANGES-SINCE-DECK.md)) · [the QA log](qa_log.csv) · [sources](sources.csv)

Delhi notified an EV policy in June 2026 that allows only electric three-wheelers to be registered
from 1 January 2027. It attached a Rs 50,000 incentive to the switch and reported zero three-wheeler
applicants five months later. This repository is the evidence behind that sentence and the record of
what cannot be confirmed.

It tracks electric-vehicle policy, registrations and charging infrastructure in **Delhi, Maharashtra
and Karnataka**, built from government documents and the VAHAN dashboard, with secondary reporting
named wherever the primary record is missing. Every figure in the published note is generated from
the data in this repository by `scripts/04_build_note.py`, except where a sentence names another
source.

---

## 1. What it is for

The three states use three different instruments:

| State | Instrument | Primary lever |
|---|---|---|
| Delhi | Demand-side plus regulation | Purchase and scrapping incentives, registration mandates |
| Maharashtra | Demand-side plus targets | Purchase incentives, toll waiver, motor vehicle tax exemption |
| Karnataka | Supply-side | Manufacturing capex subsidy, cluster development |

They publish in different formats, on different dates, under different definitions. This tracker
asks whether policy intensity, measured consistently, tracks registrations, and records where the
published data cannot answer the question. At v0.8.6 it can describe the policy instruments, expose
the charging conflict, and plot 35 months of real VAHAN registrations for each state with its own
EV share. A movement after a policy date is still not evidence that the instrument caused it.

---

## 2. Definitions

Written before any data was pulled, and changed only with a dated `CHANGELOG.md` entry.

### 2.1 What counts as an EV
**Battery electric only.** Plug-in hybrids, strong hybrids and fuel-cell vehicles are excluded from
every EV count and share. Fuel-cell vehicles are carried as `fuel_class = OTHER` so the exclusion is
visible.

VAHAN's fuel filter carries 34 labels, of which 2 are battery electric. The live list was
enumerated on 2 December 2026. The register is `data/raw/fuel_filter_labels.csv`, the map is
`scripts/fuel_map.py`, and the labels that actually appear in a pull are written to
`data/clean/fuel_labels_observed.csv`. A label the map does not cover stops the build instead of
being dropped. See `definitions.md` §2 and QA-016.

### 2.2 Vehicle categories
Six headline buckets: `2W`, `3W_passenger`, `3W_goods`, `4W_car`, `4W_goods`, `bus`. Low-speed
e-2Ws sit in a separate `2W_lowspeed` row (§2.3), and a Fuel x Month export carries `ALL` because
it has no category dimension. The mapping from raw VAHAN strings is in `definitions.md` and is
applied by `scripts/01_clean_vahan.py`.

### 2.3 Low-speed two-wheelers
Low-speed e-2Ws (≤25 km/h, ≤250 W) are excluded from the headline EV share, because VAHAN's public
charts exclude them and a share that is not comparable with the government's own is not useful.
They stay in a separate row and are reported as a memo line next to every e-2W share.

### 2.4 Denominator
EV share is BEV registrations divided by all-fuel registrations in the same state, month and
category bucket. The denominator is pulled in the same session as the numerator so the two cannot
drift apart by vintage. A month without a denominator gets a blank share, never an interpolated one.

The first live pull was filtered to electric vehicle types, so it has no denominator and no share is
computed from it. `data/raw/README.md` specifies the second export that supplies one.

### 2.5 Flow and stock
Registrations are a flow. Chargers per EV is a stock ratio (cumulative chargers over cumulative EV
registrations). The two are not mixed in one sentence without naming the basis.

### 2.6 Charging units
A station and a charging point are different units, and one station can hold several points. Every
charging figure carries its unit and as-of date, and station counts from different dates are not
compared without checking whether the definition moved. See QA-004, closed once the replies were
read and shown to rest on different collection systems. Battery swapping stations are a third unit
and are never added to either. See QA-019 on the identical swapping table in two replies.

---

## 3. Sources

`sources.csv` holds every source with publisher, document date and access date. `data/raw/` holds
the untouched download, with the access date in the filename. Every registration row in
`data/clean/` traces to a raw file and a `source_id`.

Hierarchy used throughout:

1. Gazette notification, Government Resolution or policy document
2. Parliament reply, PIB release or ministry dashboard, with the as-of date recorded
3. Reputable secondary reporting, used to locate the primary, to record a conflict, or as a marked
   stand-in where the primary record has not been retrieved
4. Nothing else

**VAHAN access:** the legacy `vahan4dashboard` report viewer was discontinued after 15 August 2026.
Pulls come from `analytics.parivahan.gov.in`. Guides that still name the old viewer are out of date.

---

## 4. Pipeline

```
data/raw/ --01_clean_vahan.py--> data/clean/ --02_metrics.py--> data/metrics.json + charts/
                                                    |
                                      03_tco.py --> data/tco_results.csv + .json
                                                    |
                                    04_build_note.py --> note/EV_Note_v1.md
```

`01_clean_vahan.py` standardises names, checks month continuity, removes exact duplicates, and flags
unknown-fuel and unknown-category rows instead of deleting them. Every flag is written to
`data/clean/cleaning_log.csv`, dated to the pull it came from rather than to the day the script ran,
so a rerun reproduces the log byte for byte. A re-pull supersedes the earlier row for the same key;
two files dated the same day that disagree stop the build. It also writes the fuel-label register
and flags cells where `ELECTRIC(BOV)` and `PURE EV` both report a count, since those may overlap.
QA-018 records what that flag means for the summed series.

`04_build_note.py` refuses to emit the note if:

- any `{{placeholder}}` is unfilled,
- any cited `S###` is missing from `sources.csv`,
- a figure comes from a row with `verified = FALSE` and the note carries no `[UNVERIFIED]` marker.

The note therefore cannot contain a number this repository cannot defend.

---

## 5. Scope and limits

**In scope:** Delhi, Maharashtra, Karnataka. BEV passenger and goods vehicles. State policy
instruments. Public charging infrastructure. A five-year TCO comparison for e-3W passenger against
CNG 3W. Incentive applications by segment for Delhi.

**Out of scope:**

- Zero-emission trucks beyond N1. Monthly volumes are too small and the category boundary is
  inconsistent across views.
- Battery circularity. No state publishes the data. Mapped qualitatively in `docs/ecosystem_map.md`.
- All-India aggregates. A national average hides the variation this tracker exists to show.
- Causality. Nothing here claims a policy caused a change in registrations.

**Known limits:**

- The registration series is per state, but the pulls were made in one sitting and VAHAN revises
  backwards. A share is computed only where a state-month has an all-fuel denominator. See QA-017.
- VAHAN lists the two battery-electric labels separately, and the tracker reports them as one
  battery-electric category. A split would show a collapse in one label and a boom in the other, and
  the Delhi diagnostic shows both labels across the same vehicle classes. Whether the labels are
  additive is unproven, so the combined series carries that risk. See QA-018.
- The pulls were taken on 4 December 2026, which leaves the most recent month short of its final
  count. VAHAN revises backwards and the size of that revision is not published.
- VAHAN coverage is not universal. Where the portal reports an RTO coverage line it is recorded
  per pull and reported with the registration figure; these exports do not carry one.
- Registration is not sale and not vehicle on road. A vehicle registered in Delhi may operate in
  Haryana.
- The Delhi incentive-uptake counts in `data/seed/uptake_seed.csv` come from a news report, not from
  the Transport Department dashboard. They are marked unverified and reported as reported figures.
  The eDistrict Delhi portal publishes portal-wide service and application totals, not EV incentive
  counts by segment, so it cannot replace the news report. See QA-014.

---

## 6. Upgrades

The repository is complete at v0.8.6 for what it claims. The items below are upgrades, not open
tasks, and no RTI is planned. Each would need a document to surface publicly or a field visit.

| # | Upgrade | Needs | Would unlock |
|---|---|---|---|
| 1 | A segment-level Delhi incentive count | A published dashboard or departmental table | Closing QA-014 and replacing reported uptake with an official count |
| 2 | A later Ministry of Power or BEE reply on battery swapping | A reply that carries a later state table | Testing whether the BEE table moved after 1 July 2025, which would close QA-019 |
| 3 | A published VAHAN fuel-label definition | A VAHAN or MoRTH clarification | Closing QA-018 and allowing a split by battery-electric label |
| 4 | A field check of 20 public chargers in Delhi | A visit | The charging section moves from reported counts to observation |
| 5 | A fresh VAHAN pull after the revision window settles | Time | Final rather than provisional counts for the most recent months |

The Maharashtra GR came off this list at v0.8.1, the Parliament replies behind the charging counts
at v0.8.2, and the state battery-swapping reply at v0.8.3. Per-state pulls and the all-fuel
denominator came off at v0.8.0. The two battery-electric labels are now reported as one category,
with QA-018 recording that additivity is unproven. The eDistrict portal and two annual reports were
checked at v0.8.5; none of them carries the figures QA-014 or QA-019 needs.

The deck is not on that list because the decision has been taken: it stays at v0.6.2. It is final
by the author's decision, so its version strings, its combined-series framing and its three QA
counts lag the repository. The record of what moved since the build, release by release and slide by
slide, is in [`deck/CHANGES-SINCE-DECK.md`](deck/CHANGES-SINCE-DECK.md). `deck/README.md` holds the
rules for a rebuild. The note remains the source of truth wherever the two differ.

---

## 7. Update log

| Version | Date | Change |
|---|---|---|
| v0.8.6 | 2026-12-07 | Documentation release. Adds `deck/CHANGES-SINCE-DECK.md`, a factual record of the nine releases since the deck was built at v0.6.2, with a status row for each slide. Corrects the stale version line in `deck/README.md`. No data or figure changes. |
| v0.8.5 | 2026-12-07 | BEE annual report adds a 26,367 station count as on 31 March 2025; Delhi gazette stored locally and the e-auto incentive clause corrected to 4.3.1; eDistrict and two annual reports checked, with QA-014 and QA-019 moved to the upgrade list |
| v0.8.4 | 2026-12-07 | The two battery-electric labels reported as one category with the decision stated in the note and definitions; QA-018 kept open for the unproven additivity |
| v0.8.3 | 2026-12-06 | State battery-swapping counts traced to the Ministry of Power reply of 24 July 2025; QA-015 closed and QA-019 opened for the identical table in two replies; pytest suite, ruff config and GitHub Actions CI added |
| v0.8.2 | 2026-12-05 | Parliament replies retrieved; charging rows verified, state rows rebuilt against two dated annexures; QA-004 and QA-005 closed, QA-015 narrowed to the swapping counts |
| v0.8.1 | 2026-12-05 | Maharashtra Government Resolution of 23 May 2025 retrieved and read; all seven Maharashtra rows now cite S016 with clause references; QA-010 closed as not stated because the GR carries no total outlay |
| v0.8.0 | 2026-12-04 | Three single-state all-fuel VAHAN pulls loaded; EV share computed per state and month; combined transport-only pull superseded; cleaner accepts either grid orientation; QA-008 and QA-017 closed, QA-018 narrowed |
| v0.7.2 | 2026-12-04 | Karnataka Government Order retrieved and read; all three Karnataka rows now cite S003, the capex row records the order's 20 to 35 percent zone table rather than the press note's 25 percent summary, and the Rs 50,000 crore investment target is classified as a target rather than a manufacturing incentive |
| v0.7.1 | 2026-12-04 | QA-013 closed on clause 3.1 and 4.7.1; QA-018 opened for the `ELECTRIC(BOV)` / `PURE EV` overlap and the note's cross-reference corrected; QA-003 re-read against the full gazette; S008 read in full, its date corrected and its scope recorded; cleaning log dated to the pull so reruns are reproducible; deck decision recorded instead of left open |
| v0.7.0 | 2026-12-03 | First live VAHAN pull loaded (taken 2 Dec): portal Fuel x Month grid parsed directly, 34 fuel labels matched against the register, 35 months of BEV registrations, `Type (Transport)` scope recorded, label crossover reported, QA-017 opened |
| v0.6.2 | 2026-12-02 | Fuel map rebuilt from the live VAHAN filter (34 labels); 8 phantom labels removed, 22 real ones added; map shared between cleaning and metrics; register-coverage build gate; pull procedure documented |
| v0.6.1 | 2026-12-01 | Source register corrected (S005 and S012 merged), note figures read from data rather than the script, arithmetic and clause-reference claims corrected, requirements and licence added |
| v0.6 | 2026-11-30 | Delhi notification obtained and QA-001/QA-006 closed; incentive-uptake table and chart added; fuel-label enumeration added to the cleaning step; fourth chart |
| v0.5 | 2026-11-30 | Repository scaffold, definitions fixed, policy matrix seeded, QA log seeded, pipeline written |
| v1.0 | planned | Per-state registrations for the three states, charging and bus series, field check |

Full history in [`CHANGELOG.md`](CHANGELOG.md). The detailed engineering record for v0.8.0 to
v0.8.6, including figures and validation, is in [`docs/CHANGES.md`](docs/CHANGES.md).

---

## 8. Testing and CI

`python check.py` runs the linter, rebuilds every figure and runs the test suite.
`python check.py --sync` also fails when the rebuild changes a committed generated file.

The tests read the committed sources, seeds and note. They check schemas, unit separation,
source resolution, the QA log, version agreement across documents, link and encoding hygiene,
and a small set of pinned published figures. [`docs/TESTING.md`](docs/TESTING.md) lists each
file and the rule it enforces.

GitHub Actions runs the same gates on Python 3.11 and 3.12 for every push to `main` and every
pull request. The workflow fails if a test, a lint rule or the generated-file sync check fails.
Dependencies are pinned so a rerun produces the same `metrics.json` and note.

---

## 9. Reproducing

```bash
pip install -r requirements.txt
python run_all.py
```

For the checks:

```bash
pip install -r requirements-dev.txt
python check.py
```

or the four pipeline steps separately:

```bash
python scripts/01_clean_vahan.py     # data/raw -> data/clean
python scripts/02_metrics.py         # data/clean -> metrics.json + charts/
python scripts/03_tco.py             # TCO model -> data/tco_results.csv + .json
python scripts/04_build_note.py      # metrics + tco -> note/EV_Note_v1.md
```

`data/seed/` lets the pipeline run end to end before the VAHAN pull exists. Seed rows carry
`verified = FALSE` and the note prints them with an `[UNVERIFIED]` marker. The seed data is a
scaffold, not a finding.

Once a real pull is present in `data/raw/`, `01_clean_vahan.py` uses it in place of the seed and
`02_metrics.py` reads `data/clean/registrations.csv`. The seed is not merged with a live pull and
does not top one up; if both are present the live file wins and the note says so.

---

## 10. Author

Pranjal Singh, B.Tech Chemical Engineering, Delhi Technological University (2027). Independent
research project. Not affiliated with any state government, charge point operator or research
organisation.
