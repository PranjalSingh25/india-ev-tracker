# india-ev-tracker

[![CI](https://github.com/PranjalSingh25/india-ev-tracker/actions/workflows/ci.yml/badge.svg)](https://github.com/PranjalSingh25/india-ev-tracker/actions/workflows/ci.yml)

**Status (v0.9.0):** 35 months of VAHAN registrations for Delhi, Karnataka and Maharashtra, a
clause-level policy matrix, 16 traced charging observations, and a five-year total cost of
ownership model. Every figure in the note is generated from the data in this repository.

Delhi notified an EV policy in June 2026 that allows only electric three-wheelers to be registered
from 1 January 2027. It attached a Rs 50,000 incentive to the switch and reported zero
three-wheeler applicants five months later.

[Product spec](docs/PRD.md) · [The note](note/EV_Note_v1.md) · [The deck](deck/EV_Deck_Consulting_v2.pptx) ·
[Sources](sources.csv) · [QA log](qa_log.csv) · [Definitions](definitions.md) ·
[Testing](docs/TESTING.md) · [Changelog](CHANGELOG.md)

## What the data shows

### Registrations, January to November

| State | EV registrations 2025 | EV registrations 2026 | Change | EV share 2025 | EV share 2026 |
|---|---|---|---|---|---|
| Delhi | 1,06,527 | 1,13,233 | +6.3% | 13.9% | 13.1% |
| Karnataka | 1,88,902 | 2,88,080 | +52.5% | 10.7% | 13.7% |
| Maharashtra | 2,47,332 | 3,71,213 | +50.1% | 8.2% | 11.0% |

![Electric vehicle registrations by state](charts/chart1_registrations.png)

Delhi had the highest EV share in 2025 and the weakest year-to-date growth, but the shortfall sits
in January to June 2026, before its new policy took effect on 1 July. Split at that date, Delhi's
EV registrations were 9.1% lower in January to June and 21.4% higher in July to October, against
51.9% and 53.2% in Karnataka and 35.7% and 60.9% in Maharashtra. The tracker holds no policy row
for Delhi's earlier period, and a movement after a policy date is not evidence that the policy
caused it.

### The subsidy nobody claimed

By 26 November 2026, 12,584 two-wheeler buyers had claimed a Delhi purchase incentive. Three-wheeler
buyers had claimed none, with the electric-only deadline then five weeks away. Goods vehicle
operators had claimed 37.

![Incentive applications by segment](charts/chart4_incentive_uptake.png)

The source is a news report, and the Transport Department dashboard behind it has not been located.
The counts carry an `[UNVERIFIED]` marker in the note.

### The electric three-wheeler wins on running cost

On the base case, with the Delhi year-one incentive, an electric three-wheeler costs Rs 3.60 per km
against Rs 4.47 for the CNG comparator, a five-year saving of Rs 1,30,191. It breaks even at 49.5 km
a day. Remove the incentive and it is still cheaper, breaking even at 68.9 km a day. Most of the
advantage comes from running cost, so charging access and finance cost matter more than the sticker
price.

### Charging counts do not reconcile

| Figure | Unit | As of |
|---|---|---|
| 26,367 | public charging stations | 31 March 2025 |
| 29,151 | public charging stations | 16 December 2025 |
| 52,718 | public charging stations | 29 July 2026 |
| 67,657 | EV chargers | 7 August 2026 |

These come from four documents. None of them defines a station, and the 67,657 row counts chargers.
The tracker reports each with its date and source, and computes no growth rate across them. Battery
swapping stations are a separate unit, never added to a station or charger total.

## Method and scope

- **Battery electric only.** Hybrids, plug-in hybrids and fuel-cell vehicles are excluded from every
  EV count and share.
- **EV share** is battery-electric registrations divided by all fuelled registrations in the same
  state and month. Trailer registrations (`NOT APPLICABLE`) are not a fuel and stay out of the
  denominator.
- **Flow and stock stay apart.** Registrations are a flow. Chargers are a stock.
- **Separate units stay separate.** Stations, chargers and battery-swapping units are never summed
  or drawn on one axis.
- **No inference across a definition change.** Where two sources disagree on what they count, the
  tracker records both and computes no rate between them.

Scope is Delhi, Maharashtra and Karnataka: state policy instruments, VAHAN registrations, public
charging, the Delhi incentive uptake, and a five-year TCO for an electric three-wheeler against a
CNG one. The three states use different instruments: Delhi regulates and subsidises demand,
Maharashtra subsidises demand and sets targets, and Karnataka subsidises manufacturing. The full
rules are in [`definitions.md`](definitions.md), and every open question is in
[`qa_log.csv`](qa_log.csv).

## Repository

| Path | Contents |
|---|---|
| `data/raw/` | Untouched downloads, with `MANIFEST.csv` recording source, date and access date |
| `data/clean/` | Parsed registrations and the cleaning log |
| `data/seed/` | Policy, charging, uptake and TCO inputs, each row carrying a source id |
| `data/metrics.json` | Computed registration, charging, policy and uptake figures |
| `charts/` | Four charts, regenerated by the pipeline |
| `note/` | The published note, generated from the data |
| `deck/` | The nine-slide deck and its slide map |
| `scripts/` | The pipeline, one step per file, numbered |
| `tests/` | pytest suite covering the seeds, metrics, note, cleaner, TCO model and hygiene |
| `docs/` | Testing notes and the ecosystem map |
| `sources.csv` | Every source with publisher, document date, access date and URL |
| `qa_log.csv` | Every data and policy question, with what was done about it |

Pipeline:

```
data/raw/ --01_clean_vahan.py--> data/clean/ --02_metrics.py--> data/metrics.json + charts/
                                                    |
                                      03_tco.py --> data/tco_results.csv + .json
                                                    |
                                    04_build_note.py --> note/EV_Note_v1.md
```

## Reproduce

```bash
python -m pip install -r requirements-dev.txt
python run_all.py
python check.py --sync
```

`check.py` runs ruff, the pipeline and the tests, then fails if a generated file is out of date.
CI runs the same gates on Python 3.11 and 3.12. Pulling fresh VAHAN data needs a solved CAPTCHA, so
that step is manual and documented in `data/raw/README.md`.

## Known limits

- VAHAN revises backwards. The pulls were taken on 4 December 2026, so November 2026 is short of its
  final count and the newest figures will rise.
- VAHAN lists `ELECTRIC(BOV)` and `PURE EV` as separate labels. They are reported as one
  battery-electric category, and whether they are additive is unproven.
- The Delhi incentive counts are reported figures from a news report. The eDistrict portal publishes
  portal-wide totals, not counts by segment.
- Registration is not sale and not vehicle on road. A vehicle registered in Delhi may operate in
  Haryana.

## Author

Pranjal Singh, B.Tech Chemical Engineering, Delhi Technological University. The repository is at
[github.com/PranjalSingh25/india-ev-tracker](https://github.com/PranjalSingh25/india-ev-tracker).
