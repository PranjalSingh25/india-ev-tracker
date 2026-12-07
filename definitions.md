# Definitions and mapping rules

Written **before** any data was pulled. Changed only with a dated entry in `CHANGELOG.md` and a
corresponding QA-log row if the change affects a published figure.

---

## 1. EV definition

**Included:** battery electric vehicles only (BEV).

**Excluded from EV counts:**
- Plug-in hybrid electric vehicles (PHEV)
- Strong hybrid electric vehicles (SHEV)
- Mild hybrid
- Fuel cell electric vehicles (FCEV), carried as `fuel_class = OTHER` rather than counted as EVs

**Rationale:** the policy question is about vehicles that draw all their tractive energy from the
grid. A PHEV's emissions depend on its driver's charging behaviour, which VAHAN does not record.
Including PHEVs would make the EV share uninterpretable.

**Visible consequence:** a state with a large PHEV fleet will show a lower EV share under this
definition than under a "electrified vehicles" definition. This is stated in the note.

---

## 2. VAHAN fuel labels

VAHAN's fuel filter is not documented in one place and is not stable between pulls. It was
enumerated on 2 December 2026 and returned **34 labels**. Two of them are battery electric.

The labels people assume exist are not the whole list, and one assumption is simply wrong.
`PLUG-IN HYBRID` is not a VAHAN label. The printed string is `PLUG-IN HYBRID EV`.

**The map is `scripts/fuel_map.py`.** `data/raw/fuel_filter_labels.csv` is the register of what the
live filter offered. The map must cover every label in that register, and `01_clean_vahan.py` stops
the build if one is missing. Editing the map requires a dated `CHANGELOG.md` entry and a QA row,
because a wrong entry silently moves the EV count. QA-016 records the first time this control fired
and what it caught.

VAHAN lists the two battery-electric labels separately, and the tracker treats them as one category.
The labels swap across the series, so a split would put a collapse beside a boom when the fleet may
have moved from one label to the other. The note reports the combined battery-electric series and
names both labels. QA-018 records that additivity is unproven.

| VAHAN fuel label (as printed) | Class | Note |
|---|---|---|
| `ELECTRIC(BOV)` | EV | Battery-operated vehicle. VAHAN lists it separately; counted in the combined BEV series with `PURE EV`. |
| `PURE EV` | EV | VAHAN lists it separately; counted in the combined BEV series with `ELECTRIC(BOV)`. Additivity is unproven (QA-018). |
| `PLUG-IN HYBRID EV` | Not EV | PHEV. Excluded; carried as `fuel_class = OTHER`. |
| `STRONG HYBRID EV` | Not EV | The label contains "EV". It is not one. Excluded. |
| `FUEL CELL HYDROGEN` | Not EV | Excluded; carried as `fuel_class = OTHER`. |
| `SOLAR` | Not EV | Excluded; carried as `fuel_class = OTHER`. |
| `PETROL/HYBRID`, `DIESEL/HYBRID`, `PETROL(E20)/HYBRID`, `PETROL/HYBRID/CNG`, `PETROL(E20)/HYBRID/CNG` | Not EV | Hybrids. Excluded; carried as `fuel_class = OTHER`. |
| `PETROL`, `PETROL(E20)`, `DIESEL`, `CNG ONLY`, `LPG ONLY`, `PETROL/CNG`, `PETROL(E20)/CNG`, `PETROL/LPG`, `PETROL(E20)/LPG`, `DUAL DIESEL/CNG`, `DUAL DIESEL/LNG`, `DUAL DIESEL/BIO CNG` | Comparator | Denominator only. |
| `BIO-CNG/BIO-GAS`, `DI-METHYL ETHER`, `ETHANOL(E100)`, `FLEX-FUEL(BIO-DIESEL)`, `FLEX-FUEL(ETHANOL)`, `HCNG`, `HYDROGEN(ICE)`, `LNG`, `METHANOL`, `PETROL/METHANOL` | Not EV | Alternative fuel. Excluded from both series. |
| `NOT APPLICABLE` | Not a fuel | No fuel record, usually trailers. Reported separately, never as residue. |
| *(anything else)* | `UNCLASSIFIED` | Retained and flagged. Never dropped. |

**Rule:** if `ELECTRIC(BOV)` and `PURE EV` both return non-zero for the same state-month-category,
check whether they are additive or overlapping before summing. `01_clean_vahan.py` writes a
cleaning-log row for every such cell and records the sum as potentially double-counted. The
question is unresolved in the published record and is carried as QA-018.

---

## 3. Category mapping

| Bucket | VAHAN category strings mapped in |
|---|---|
| `2W` | `MOTOR CYCLE`, `SCOOTER`, `MOPED`, `TWO WHEELER` |
| `2W_lowspeed` | Low-speed e-2W, where reported separately |
| `3W_passenger` | `AUTO RICKSHAW`, `E-RICKSHAW(P)`, `E-RICKSHAW`, `THREE WHEELER (PASSENGER)` |
| `3W_goods` | `E-RICKSHAW WITH CART (G)`, `GOODS CARRIER` (3W), `THREE WHEELER (GOODS)` |
| `4W_car` | `MOTOR CAR`, `JEEP`, `TAXI`, `FOUR WHEELER (PASSENGER)` |
| `4W_goods` | `LIGHT GOODS VEHICLE`, `GOODS CARRIER` (4W), N1 |
| `bus` | `BUS`, `STAGE CARRIAGE`, `CONTRACT CARRIAGE` |
| `ALL` | The portal's Fuel x Month crosstab, which carries no category dimension. Not a mapping failure. |

`E-RICKSHAW WITH CART (G)` is a goods vehicle by function but sits in the e-rickshaw family. It is
mapped to `3W_goods` and the choice is flagged in the QA log, because it changes the Delhi
passenger-3W series materially.

A `Fuel` x `Month Wise` export from the public report form has exactly one row per fuel and one
column per month, so there is no category to map. Those rows are `ALL`. EV share is available only
when the pull was made with the fuel filters blank, because that is the only pull that carries a
denominator.

---

## 4. Low-speed two-wheelers

**Decision: excluded from the headline EV share, reported as a memo line.**

Low-speed e-2Ws (≤25 km/h, ≤250 W) are a large share of e-2W volumes and are excluded from some
government charts. Two options were available:

- **(a) Include them.** Higher EV share, not comparable with published government figures.
- **(b) Exclude them.** Lower EV share, comparable with published figures.

**(b) was chosen**, because the point of this tracker is comparison across states and against the
government's own numbers. A share that is not comparable is not useful, however flattering.

**Consequence:** the memo line must be printed next to every e-2W share, or the share is
misleading in the other direction. `04_build_note.py` enforces this.

---

## 5. Denominators

| Metric | Numerator | Denominator |
|---|---|---|
| EV share of new registrations | BEV registrations | All fuelled registrations, same state x month x category. `NOT APPLICABLE` is excluded; hybrids stay in. |
| Public chargers per 100 EVs | Cumulative public charging **stations** | Cumulative BEV registrations (stock basis) |
| Monthly growth | BEV registrations, month *m* | BEV registrations, month *m-1* |

The pulls are made with Status = All, so a vehicle counts in its registration month even if its RC
was later cancelled, scrapped or de-registered. Active would make the historical series shrink every
time a vehicle left the fleet, which is not a flow measure.

A per-capita rate is not defined. A flow series cannot be turned into a stock without a complete
registration history, and the pull gives registrations, not vehicles on road.

---

## 6. Policy matrix definitions

| Field | Rule |
|---|---|
| `notification_date` | Date printed on the gazette notification or GR. Not the cabinet approval date, not the press date. |
| `effective_date` | Date the instrument takes effect, as printed. If it is "from the date of notification", say so and do not infer a date. |
| `status` | `active` (notified and in force), `draft` (published for comment, not notified), `lapsed` (expired), `superseded` |
| `amount` | The headline number, with its unit and its cap. "₹10,000 per kWh up to ₹30,000" is one row, not two. |
| `page_ref` | Page number in the source PDF. If the source has no page numbers, cite the clause number. |

**Draft vs notified is the single most important status distinction in this repository.** A draft
policy has no legal effect and cannot be cited as a live incentive. Delhi's 2026 policy was
published as a draft on 11 April 2026 for a 30-day comment period, then notified on 30 June 2026
under Cabinet Decision 3349 of 29 June, taking effect on 1 July 2026. The notified gazette (S013)
is the citable instrument; the draft (S001) is kept only for clause-level comparison. QA-001 and
QA-006 are closed on that basis.

---

## 7. Charging infrastructure

| Term | Definition used here |
|---|---|
| Public charging station (PCS) | A charging facility accessible to the public, as counted by the reporting ministry. |
| Charging point | A single charge outlet. One station may hold several points. |
| EV charger | The unit the 11 August 2026 reply uses for 67,657. It includes 1,139 chargers at battery swapping stations, so it is wider than a public station count. |
| Fast charger | A DC outlet. "Fast charger suitable for cars" is a narrower count than "fast charger". |
| Swapping station | A battery-swap point. Counted separately and never added to station or charger totals. |

Every charging row carries `count_type`, `count`, `as_of` and `source_id`. Rows with
different `count_type` are never summed. See QA-004, QA-005 and QA-019.

---

## 8. Total cost of ownership

**Segment:** e-3W passenger (L5M) vs CNG 3W passenger.

**Basis:** 5-year horizon, real (inflation-excluded) terms, 8% discount rate, cost per kilometre
and payback in years against the CNG comparator.

**Included:** ex-showroom price, state purchase incentive, road tax, registration fee, insurance,
energy, maintenance, battery replacement, residual value.

**Excluded, and stated in the note:** driver wages (identical across both, so they cancel in the
differential but not in the absolute cost), downtime for charging, financing cost, and any
opportunity cost of the charging stop.

**Every input in `data/seed/tco_inputs.csv` carries a `source_id` and a `basis` flag of
`primary` or `assumption`.** An assumption without a stated basis is a bug, not an input.

**Outputs:** TCO per km, payback period against CNG, and **break-even daily kilometres**: the
distance below which the CNG vehicle remains cheaper over the horizon. The break-even figure is
the one a transport official can act on, so it is the headline, not the payback.
