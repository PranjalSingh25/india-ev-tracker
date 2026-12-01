# Delhi is closing the three-wheeler market and nobody has claimed the subsidy

**A primary-document tracker of EV policy, registrations and charging in Delhi, Maharashtra and Karnataka. Version 0.5.**

Three states. 23 policy measures read from the gazette notification, Government Resolution or policy document, each with a clause reference. 4 months of registration data from 1 state. 11 charging observations. 6 incentive-uptake rows. Battery electric vehicles only.

Definitions were fixed before any data was pulled. 14 data conflicts are logged in `qa_log.csv`, and 6 of them are still open and named at the end of this note. Every figure below is generated from the repository by script.

**Registrations:** 4 rows loaded, 2026-04 to 2026-07, 1 state. 1 verified against a primary pull and 3 not. One state and four months is too short to compare adoption across states, so this version makes no cross-state adoption claim. The series is built and tested. It is not yet populated.

---

## Finding 1 — Only one of the three states is using a mandate

The three states have written 23 measures between them and the instruments barely overlap. Delhi has 3 registration mandates and 3 purchase incentives. Maharashtra has 4 purchase incentives and 0 mandates. Karnataka has 0 purchase incentives and 2 manufacturing incentives.

A purchase incentive lowers the price of a vehicle this year. A registration mandate removes the alternative. A manufacturing subsidy reduces the cost of building the vehicle. Each instrument needs different data to evaluate, and each fails for a different reason.

| State | Measures | Registration mandates | Purchase incentives | Manufacturing incentives |
|---|---|---|---|---|
| Delhi | 13 | 3 | 3 | 0 |
| Maharashtra | 7 | 0 | 4 | 0 |
| Karnataka | 3 | 0 | 0 | 2 |

*Source: `data/seed/policy_seed.csv`. Every row traces to a clause in a primary document (S013, S002, S003, S004).*

---

## Finding 2 — Delhi banned new petrol three-wheelers and nobody claimed the subsidy

Delhi notified its policy on 30 June 2026 and it took effect the next day. Clause 8.1.1 ends new petrol and CNG three-wheeler registrations on 1 January 2027. Clause 8.1.2 applies the same date to N1 goods vehicles. With the three-wheeler deadline came a Rs 50,000 purchase incentive.

By 2026-11-26, 12,584 two-wheeler buyers had claimed a purchase incentive. Three-wheeler buyers had claimed none. Goods vehicle operators had claimed 37. Scrappage claims against a conventional three-wheeler: none.

The deadline is thirteen months away and the incentive has had no takers in five. Something between the offer and the operator is not working, and the published data does not say what.

| Segment | Year-1 incentive | Purchase claims | Scrappage claims | Electric-only from |
|---|---|---|---|---|
| Two-wheelers | Rs 10,000/kWh, cap Rs 30,000 | 12,584 | 237 | 1 Apr 2028 |
| Three-wheelers (L5M) | Rs 50,000 | **0** | **0** | 1 Jan 2027 |
| Goods carriers (N1) | Up to Rs 1,00,000 | 37 | 1 | 1 Jan 2027 |

*Source: S015, as of 2026-11-26. [UNVERIFIED] These are reported figures. The Transport Department dashboard behind them has not been located, so no count here has been traced to a primary record. See QA-014.*

---

## Finding 3 — The charging numbers do not reconcile

This tracker holds 11 charging observations across 4 counting units. One of them is verified. The gap sits in what gets published rather than in what was collected.

India's public charging network is reported as 29,151 stations in December 2025 and 52,718 stations in July 2026. Same unit, seven months apart, an increase of 23,567. A third figure of 67,657 in August 2026 counts charging points, which is a different unit and cannot be compared with either.

The station and point distinction explains the third figure. It does not explain the first two. That increase would be the fastest build-out the network has seen, in a period when the flagship central scheme installed no chargers at all. A wider definition is the likelier explanation. No published document says which, so this tracker does not compute a growth rate across the gap (QA-004).

| Figure | Unit | As of | Source |
|---|---|---|---|
| 29,151 | public charging stations | 2025-12-31 | S012 |
| 52,718 | public charging stations | 2026-07-21 | S005 |
| 16,561 | stations with a car fast charger | 2026-07-21 | S005 |
| 67,657 | charging points | 2026-08-31 | S012 |

*Station counts and charging point counts are never summed or plotted on one axis.*

---

## What the three-wheelers cost

On the base case the electric three-wheeler costs Rs 3.60 per km against Rs 4.47 per km for the CNG comparator, and it saves about Rs 1,30,191 over five years. Break-even distance is 50 km per day.

Remove the Delhi purchase incentive and it is still cheaper, saving about Rs 80,191, with a break-even of 69 km per day. Most of the advantage comes from running cost. A state that wants this switch should look at charging access and finance cost before it looks at the sticker price.

| Scenario | e-3W Rs/km | CNG Rs/km | Five-year saving | Payback | Break-even |
|---|---|---|---|---|---|
| No state incentive | 3.94 | 4.47 | Rs 80,191 | 2 yr | 68.9 km/day |
| Delhi policy, year 1 | 3.60 | 4.47 | Rs 1,30,191 | 1 yr | 49.5 km/day |
| Maharashtra 2025 | 3.74 | 4.47 | Rs 1,10,191 | 1 yr | 57.3 km/day |

14 of the model's inputs are labelled assumptions rather than sourced facts: ex-showroom prices, real-world efficiency, maintenance per km and residual value most of all. They sit in `data/seed/tco_inputs.csv` with a basis column. Break-even moves with the electricity tariff and the battery replacement year, and both are tested in `data/tco_results.csv`. Read the direction, not the second decimal.

---

## Charts

![Registrations with policy dates](../charts/chart1_policy_timeline.png)

![Policy instruments by state](../charts/chart2_policy_instruments.png)

![Charging counts by unit](../charts/chart3_charging_count.png)

![Incentive applications by segment](../charts/chart4_incentive_uptake.png)

---

## Recommendation

**Publish the disbursal count next to the incentive, every month.** Delhi has shown that an incentive nobody claims looks the same as no incentive, and it took a news report to establish that. A monthly table of applications received, approved and paid by segment would have exposed the three-wheeler problem in August, with the deadline still fourteen months out.

For Delhi, the constraint on three-wheelers is finance and charging time rather than the price of the vehicle. Operators lose a shift to charging, and a Rs 50,000 rebate does not help them fund the rest of the vehicle. With the mandate fixed at 1 January 2027, the interventions that matter are depot charging at the stands where autos wait, and a lending product that treats the Rs 50,000 as a down payment.

---

## What I could not verify

- **QA-004**: National public charging infrastructure is reported as 29151 stations in December 2025, 52718 stations in July 2026 and 67657 charging points in August 2026. OPEN - seek both replies and compare their footnotes.
- **QA-005**: Karnataka public charging stations reported as 5403 in February 2025 and 6805 on 31 March 2026. OPEN.
- **QA-008**: Delhi EV registrations for April to July 2026 circulate as 7658, 8738, 9296 and 10719. OPEN - confirm on pull.
- **QA-010**: Maharashtra policy outlay reported as Rs 1993 crore and Rs 1995 crore. OPEN - obtain the GR PDF.
- **QA-013**: Draft versions of the policy gave strong hybrids a 50 percent road tax and registration concession. OPEN - read cl 4.7 of the gazette against the draft.
- **QA-014**: Zero e-auto purchase subsidy applications five months after a Rs 50000 incentive opened, against 12584 e-2W claims. OPEN - locate the Transport Department incentive dashboard.
- **Registration months**: 3 of 4 rows in the current series are not traced to a primary pull and carry an `[UNVERIFIED]` marker.
- **Incentive uptake**: all 6 application counts are reported figures. The Transport Department dashboard behind them has not been located.

---

## Sources and limits

Four months of post-policy registration data exist at this version, which is not enough to separate a policy effect from festive-season demand that begins around October. Nothing here claims that a policy caused a change in registrations. The strongest claim made is that an instrument exists and a date passed.

Registration is not sale and is not vehicle on road. VAHAN records the registering RTO rather than the operating jurisdiction, so a vehicle registered in Delhi may operate in Haryana. The VAHAN RTO coverage line is recorded with every pull and reported with every figure.

Population figures are National Commission on Population projections, not enumerations.

Every figure above is generated by `scripts/04_build_note.py` from the data in this repository.
No number was typed in by hand. Sources are listed in `sources.csv` with publisher, document date
and access date. Discrepancies are logged in `qa_log.csv` and are reported rather than resolved.

*Data accessed 30 November 2026. Repository: github.com/<user>/india-ev-tracker*
