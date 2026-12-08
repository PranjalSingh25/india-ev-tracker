# Delhi is closing the three-wheeler market and nobody has claimed the subsidy

**A tracker of EV policy, registrations and charging in Delhi, Maharashtra and Karnataka. Version 0.9.0.**

23 policy measures in three states, read from the gazette notification, Government Resolution, Government Order or policy document. Delhi's rows carry clause references; the Maharashtra rows cite S016 and the Karnataka rows cite the Government Order of 11 February 2025. 16 charging observations. 6 incentive-uptake rows. Battery electric vehicles only.

Definitions were fixed before any data was pulled. 19 data, mapping and policy issues are logged in `qa_log.csv`, and 3 of them are still open and named at the end of this note. Figures below are generated from the repository by script unless the sentence names a source.

## At a glance

| | |
|---|---|
| EV registrations, year to date | Delhi +6.3 percent, Karnataka +52.5 percent and Maharashtra +50.1 percent on the same months of 2025. |
| Delhi, split at its 1 July 2026 policy date | -9.1 percent in January to June, +21.4 percent in July to October; EV share 14.7 to 11.7 percent, then 14.1 to 16.1 percent. |
| The Rs 50,000 three-wheeler incentive | 0 reported purchase and 0 scrappage claims for three-wheelers by 26 November 2026, against 12,584 and 237 for two-wheelers. Reported figures, not verified (QA-014). |
| Public charging | 26,367, 29,151 and 52,718 stations at three dated releases. A separate panel holds 67,657 chargers and 2,611 battery-swapping stations. No growth rate is computed across them. |
| Electric against CNG three-wheeler | Rs 3.60 against Rs 4.47 per km, Rs 1,30,191 cheaper over five years, break-even at 49.5 km a day with the Delhi incentive and 68.9 km a day without it. |

**Registrations:** 3,570 rows, 2024-01 to 2026-11. 35 months of registration data from three states. Every row traces to the raw export. 3 states over 35 months supports a within-state before-and-after comparison but not a controlled one. VAHAN lists two battery-electric fuel labels, ELECTRIC(BOV) and PURE EV, and the tracker counts both in one battery-electric category. The labels swap over the series: ELECTRIC(BOV) ran 3,51,375 in 2024 and 59,599 in 2026 to November, while PURE EV ran 1,50,030 and 7,12,927. A split by label would show a collapse in one and a boom in the other, and that pattern comes from how VAHAN labels records. Whether the two labels are additive is still unproven, so QA-018 carries that risk.

## What the registrations show

Each state now has its own series, so the comparison is like for like. Karnataka registered 2,88,080 electric vehicles in January to November 2026, 52.5 percent more than the same months of 2025, with its EV share moving from 10.7 to 13.7 percent. Maharashtra registered 3,71,213 electric vehicles in January to November 2026, 50.1 percent more than the same months of 2025, with its EV share moving from 8.2 to 11.0 percent. Delhi registered 1,13,233 electric vehicles in January to November 2026, 6.3 percent more than the same months of 2025, with its EV share moving from 13.9 to 13.1 percent.

| State | EV registrations 2025 | EV registrations 2026 | Change | EV share 2025 | EV share 2026 |
|---|---|---|---|---|---|
| Delhi | 1,06,527 | 1,13,233 | +6.3% | 13.9% | 13.1% |
| Karnataka | 1,88,902 | 2,88,080 | +52.5% | 10.7% | 13.7% |
| Maharashtra | 2,47,332 | 3,71,213 | +50.1% | 8.2% | 11.0% |

VAHAN keeps accepting late registrations, so the most recent months in any pull are the least settled and the newest figure will rise. This pull was taken on 4 December 2026, which leaves November short of its final count. How much it will be revised is not published. A policy date can now be read against its own state's line, but a movement after a date is not evidence that the instrument caused it.

### Before and after Delhi's policy date

Delhi's policy took effect on 1 July 2026 (S013). The comparison above mixes 6 months before that date with the months after it, so the same calendar months are split here. Each row compares 2025 with 2026. November is left out because VAHAN revises the newest month. The same split is applied to every state so the windows are like for like; the Karnataka and Maharashtra instruments took effect in 2025, before both windows.

| State | Months | EV registrations 2025 | EV registrations 2026 | Change | EV share 2025 | EV share 2026 |
|---|---|---|---|---|---|---|
| Delhi | January to June | 54,589 | 49,632 | -9.1% | 14.7% | 11.7% |
| Delhi | July to October | 43,031 | 52,228 | +21.4% | 14.1% | 16.1% |
| Karnataka | January to June | 96,253 | 1,46,200 | +51.9% | 10.7% | 13.2% |
| Karnataka | July to October | 75,081 | 1,15,044 | +53.2% | 10.9% | 14.9% |
| Maharashtra | January to June | 1,31,017 | 1,77,835 | +35.7% | 8.9% | 10.1% |
| Maharashtra | July to October | 93,576 | 1,50,538 | +60.9% | 8.3% | 12.4% |

Delhi registered 9.1 percent fewer electric vehicles in January to June 2026 than a year earlier and 21.4 percent more in July to October. In July to October Karnataka registered 53.2 percent more and Maharashtra registered 60.9 percent more than a year earlier, so Delhi's growth after the policy date is the smallest of the three. The Delhi decline sits in the months before the policy date. This tracker holds no policy row for the earlier period, so it cannot say which incentive applied in January to June, and a movement after a date is not evidence that the instrument caused it.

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

*Source: `data/seed/policy_seed.csv`. Delhi's rows carry clause references to S013. The Maharashtra rows cite S016, the Government Resolution of 23 May 2025, which was retrieved and read on 5 December 2026. All three Karnataka rows cite S003, the Government Order of 11 February 2025, which was retrieved and read. S004, a press note on the same policy, is retained as a secondary source.*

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

*Source: S015 for the application counts, as of 26 November 2026; S013 for the incentive amounts and mandate dates. [UNVERIFIED] These are reported figures. The eDistrict Delhi portal publishes portal-wide totals but no segment-level incentive counts, so no count here has been traced to a primary record. See QA-014.*

---

## Finding 3: The charging numbers do not reconcile

This tracker holds 16 charging observations across 4 counting units. 16 of them are verified. The gap sits in the published record.

India's public charging network is reported as 29,151 stations in December 2025 and 52,718 stations in July 2026. The first figure comes from Lok Sabha Unstarred Question 2567, which lists installations by state over five years and splits them into 8,805 fast and 20,346 slow. The second comes from Rajya Sabha Unstarred Question 2333, which dates it to 29 July 2026 and attributes it to BHEL. The gap between them is 23,567.

The two station figures are now traced to the reply that carries them, and they still do not form a series. One counts installations over a five year window, the other points at a live portal, and neither defines what a station is. A PIB release of 1 August 2025 (S020) put the total at 29,277 on Ministry of Power inputs, below the December figure, and a Bureau of Energy Efficiency annual report gives 26,367 as on 31 March 2025 (S024). This tracker does not compute a growth rate across these figures (QA-004). The July reply also gives the state split: Maharashtra 6,985, Karnataka 6,805 and Delhi 2,370.

A different figure of 67,657 in August 2026 counts EV chargers, including 1,139 at battery swapping stations. That is a different unit and cannot be compared with any station count. The Ministry of Power also reports 2,611 battery swapping stations as on 1 July 2025, with Delhi 878, Karnataka 347 and Maharashtra 24. Swapping is a separate unit and stays out of the station totals.

| Figure | Unit | As of | Source |
|---|---|---|---|
| 26,367 | public charging stations | 2025-03-31 | S024 |
| 29,151 | public charging stations | 2025-12-16 | S017 |
| 52,718 | public charging stations | 2026-07-29 | S021 |
| 16,561 | stations with a car fast charger | 2026-07-21 | S018 |
| 67,657 | EV chargers, including swapping station chargers | 2026-08-07 | S019 |
| 2,611 | battery swapping stations | 2025-07-01 | S022 |

*Station counts and charger counts are never summed or plotted on one axis.* Every charging row is traced to a primary document.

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

- **QA-014**: Zero e-auto purchase subsidy applications five months after a Rs 50,000 incentive opened, against 12,584 e-2W claims. OPEN - the eDistrict portal publishes portal-wide counts only; listed as an upgrade.
- **QA-018**: VAHAN reports two battery-electric labels, ELECTRIC(BOV) and PURE EV, and both carry a count in 33 of the 35 months in the live pull. OPEN - reported as one category; additivity unproven; listed as an upgrade.
- **QA-019**: The same battery swapping state table appears in two Ministry of Power replies five months apart: 2,611 stations as on 27 January 2025 (S023) and the same 2,611 as on 1 July 2025 (S022), with the same state values. OPEN - neither annual report carries a state-wise table; listed as an upgrade.
- **Incentive uptake**: all 6 application counts are reported figures. The eDistrict Delhi portal publishes portal-wide totals but no segment-level incentive counts.

---

## Sources and limits

Only five months of post-policy registration data exist at this version. That is not enough to separate a policy effect from festive-season demand that begins around October. Nothing here claims that a policy caused a change in registrations. The strongest claim made is that an instrument exists and a date passed.

Registration is not sale and is not vehicle on road. VAHAN records the registering RTO rather than the operating jurisdiction, so a vehicle registered in Delhi may operate in Haryana. Where the portal reports an RTO coverage line it is recorded with the pull and reported with the figure; these exports do not carry one.

Every figure above is generated by `scripts/04_build_note.py`, which reads the CSV and JSON files
in this repository at build time. Sources are listed in `sources.csv` with publisher, document date
and access date. Discrepancies are logged in `qa_log.csv` or the source register and reported rather
than resolved.

*Registration data accessed 4 December 2026. Other sources carry their own access date in
`sources.csv`. Repository: github.com/PranjalSingh25/india-ev-tracker*
