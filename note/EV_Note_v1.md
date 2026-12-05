# Delhi is closing the three-wheeler market and nobody has claimed the subsidy

**A tracker of EV policy, registrations and charging in Delhi, Maharashtra and Karnataka. Version 0.8.0.**

23 policy measures in three states, read from the gazette notification, Government Resolution, Government Order or policy document. Delhi's rows carry clause references; the Maharashtra rows cite S002 and the Karnataka rows cite the Government Order of 11 February 2025. 11 charging observations. 6 incentive-uptake rows. Battery electric vehicles only.

Definitions were fixed before any data was pulled. 18 data, mapping and policy issues are logged in `qa_log.csv`, and 6 of them are still open and named at the end of this note. Figures below are generated from the repository by script unless the sentence names a source.

**Registrations:** 3,570 rows, 2024-01 to 2026-11. 35 months of registration data from three states. Every row traces to the raw export. 3 states over 35 months supports a within-state before-and-after comparison but not a controlled one. The two battery-electric labels swap over the series: ELECTRIC(BOV) ran 3,51,375 in 2024 and 59,599 in 2026 to November, while PURE EV ran 1,50,030 and 7,12,927. Either label alone would show a collapse or a boom that belongs to the label, so both are counted and the overlap is QA-018.

## What the registrations show

Each state now has its own series, so the comparison is like for like. Karnataka registered 2,88,080 electric vehicles in January to November 2026, 52.5 percent more than the same months of 2025, with its EV share moving from 10.7 to 13.7 percent. Maharashtra registered 3,71,213 electric vehicles in January to November 2026, 50.1 percent more than the same months of 2025, with its EV share moving from 8.2 to 11.0 percent. Delhi registered 1,13,233 electric vehicles in January to November 2026, 6.3 percent more than the same months of 2025, with its EV share moving from 13.9 to 13.1 percent.

| State | EV registrations 2025 | EV registrations 2026 | Change | EV share 2025 | EV share 2026 |
|---|---|---|---|---|---|
| Delhi | 1,06,527 | 1,13,233 | +6.3% | 13.9% | 13.1% |
| Karnataka | 1,88,902 | 2,88,080 | +52.5% | 10.7% | 13.7% |
| Maharashtra | 2,47,332 | 3,71,213 | +50.1% | 8.2% | 11.0% |

VAHAN keeps accepting late registrations, so the most recent months in any pull are the least settled and the newest figure will rise. This pull was taken on 4 December 2026, which leaves November short of its final count. How much it will be revised is not published. A policy date can now be read against its own state's line, but a movement after a date is not evidence that the instrument caused it.

---

## Finding 1: Only one of the three states is using a mandate

The three states have written 23 measures between them and the mixes differ sharply. Delhi has 3 registration mandates and 3 purchase incentives. Maharashtra has 4 purchase incentives and 0 mandates. Karnataka has 0 purchase incentives and 1 manufacturing incentive.

A purchase incentive lowers the price of a vehicle this year. A registration mandate removes the alternative. A manufacturing subsidy reduces the cost of building the vehicle. Each instrument needs different data to evaluate, and each fails for a different reason.

| State | Measures | Registration mandates | Purchase incentives | Manufacturing incentives | Other instruments |
|---|---|---|---|---|---|
| Delhi | 13 | 3 | 3 | 0 | 7 |
| Maharashtra | 7 | 0 | 4 | 0 | 3 |
| Karnataka | 3 | 0 | 0 | 1 | 2 |

Other instruments are eligibility rules, road-tax and registration-fee exemptions, scrapping incentives, charging provisions and headline targets. Each row sums to its measure count.

*Source: `data/seed/policy_seed.csv`. Delhi's rows carry clause references to S013. The Maharashtra rows cite S002. All three Karnataka rows cite S003, the Government Order of 11 February 2025, which was retrieved and read. S004, a press note on the same policy, is retained as a secondary source.*

---

## Finding 2: Delhi set a 2027 deadline and nobody claimed the subsidy

Delhi notified its policy on 30 June 2026 and it took effect on 1 July 2026. Clause 8.1.1 allows only electric three-wheeler registrations from 1 January 2027. Clause 8.1.2 applies the same date to N1 goods vehicles. With the three-wheeler deadline came a Rs 50,000 purchase incentive.

By 26 November 2026, 12,584 two-wheeler buyers had claimed a purchase incentive. Three-wheeler buyers had claimed none. Goods vehicle operators had claimed 37. Scrappage claims against a conventional three-wheeler: none.

As of that date the deadline was five weeks away and the incentive had drawn no takers in five months. Something between the offer and the operator is not working, and the published data does not say what.

| Segment | Year-1 incentive | Purchase claims | Scrappage claims | Electric-only from |
|---|---|---|---|---|
| Two-wheelers | Rs 10,000/kWh, cap Rs 30,000 | 12,584 | 237 | 1 Apr 2028 |
| Three-wheelers (L5M) | Rs 50,000 | **0** | **0** | 1 Jan 2027 |
| Goods carriers (N1) | Up to Rs 1,00,000 | 37 | 1 | 1 Jan 2027 |

*Source: S015 for the application counts, as of 26 November 2026; S013 for the incentive amounts and mandate dates. [UNVERIFIED] These are reported figures. The Transport Department dashboard behind them has not been located, so no count here has been traced to a primary record. See QA-014.*

---

## Finding 3: The charging numbers do not reconcile

This tracker holds 11 charging observations across 4 counting units. One of them is verified. The gap sits in what gets published rather than in what was collected.

India's public charging network is reported as 29,151 stations in December 2025 and 52,718 stations in July 2026. Both carry the station label and sit seven months apart. A third figure of 67,657 in August 2026 counts charging points, which is a different unit and cannot be compared with either.

The station and point distinction explains the third figure. It does not explain the first two: the gap is 23,567. By August 2026 PM E-DRIVE had sanctioned 6,562 chargers and installed none (S005), so either the July count uses a broader definition or one of the two is measuring something else. No published document says which, and this tracker does not compute a growth rate across the gap (QA-004).

| Figure | Unit | As of | Source |
|---|---|---|---|
| 29,151 | public charging stations | 2025-12-31 | S005 |
| 52,718 | public charging stations | 2026-07-21 | S005 |
| 16,561 | stations with a car fast charger | 2026-07-21 | S005 |
| 67,657 | charging points | 2026-08-31 | S005 |

*Station counts and charging point counts are never summed or plotted on one axis.* [UNVERIFIED] 10 of the 11 charging rows are reported figures, not counts traced to a primary reply.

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

![Monthly electric vehicle registrations, three states](../charts/chart1_registrations.png)

![Policy instruments by state](../charts/chart2_policy_instruments.png)

![Charging counts by unit](../charts/chart3_charging_count.png)

![Incentive applications by segment](../charts/chart4_incentive_uptake.png)

---

## Recommendation

**Publish the disbursal count next to the incentive, every month.** Delhi has shown that an incentive nobody claims looks the same as no incentive, and it took a news report to establish that. A monthly table of applications received, approved and paid by segment would have exposed the three-wheeler problem while the deadline was still months away.

The costs that sit outside the sticker price are the finance on the rest of the vehicle and the shift lost to charging. A Rs 50,000 rebate helps with neither on its own. With the mandate fixed at 1 January 2027, the interventions worth testing are depot charging at the stands where autos wait, and a lending product that treats the Rs 50,000 as a down payment.

---

## What I could not verify

- **QA-004**: National public charging infrastructure is reported as 29,151 stations in December 2025, 52,718 stations in July 2026 and 67,657 charging points in August 2026. OPEN - seek both replies and compare their footnotes.
- **QA-005**: Karnataka public charging stations reported as 5,403 in February 2025 and 6,805 on 31 March 2026. OPEN.
- **QA-010**: Maharashtra policy outlay reported as Rs 1,993 crore and Rs 1,995 crore. OPEN - obtain the GR PDF.
- **QA-014**: Zero e-auto purchase subsidy applications five months after a Rs 50,000 incentive opened, against 12,584 e-2W claims. OPEN - locate the Transport Department incentive dashboard.
- **QA-015**: State-level charger and battery-swapping counts are logged under S005, but the S005 page reports national totals only. OPEN - retrieve the state-wise charging and swapping reply.
- **QA-018**: VAHAN reports two battery-electric labels, ELECTRIC(BOV) and PURE EV, and both carry a count in 33 of the 35 months in the live pull. OPEN - establish whether the two labels overlap.
- **Incentive uptake**: all 6 application counts are reported figures. The Transport Department dashboard behind them has not been located.
- **Charging**: 10 of 11 charging rows are reported figures. The originating Parliament replies have not been retrieved, so the station and point counts cannot be traced.

---

## Sources and limits

Only five months of post-policy registration data exist at this version. That is not enough to separate a policy effect from festive-season demand that begins around October. Nothing here claims that a policy caused a change in registrations. The strongest claim made is that an instrument exists and a date passed.

Registration is not sale and is not vehicle on road. VAHAN records the registering RTO rather than the operating jurisdiction, so a vehicle registered in Delhi may operate in Haryana. Where the portal reports an RTO coverage line it is recorded with the pull and reported with the figure; these exports do not carry one.

Every figure above is generated by `scripts/04_build_note.py`, which reads the CSV and JSON files
in this repository at build time. The one exception is the PM E-DRIVE scheme status, quoted from
S005 and named where it is used. Sources are listed in `sources.csv` with publisher, document date
and access date. Discrepancies are logged in `qa_log.csv` or the source register and reported rather
than resolved.

*Data accessed 4 December 2026. Repository: github.com/PranjalSingh25/india-ev-tracker*
