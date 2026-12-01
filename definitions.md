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
- Fuel cell electric vehicles (FCEV), counted separately in `fuel_other`

**Rationale:** the policy question is about vehicles that draw all their tractive energy from the
grid. A PHEV's emissions depend on its driver's charging behaviour, which VAHAN does not record.
Including PHEVs would make the EV share uninterpretable.

**Visible consequence:** a state with a large PHEV fleet will show a lower EV share under this
definition than under a "electrified vehicles" definition. This is stated in the note.

---

## 2. VAHAN fuel labels

VAHAN's fuel filter has changed over time and is not documented in one place. The three labels
people assume exist are `ELECTRIC(BOV)`, `PURE EV` and `PLUG-IN HYBRID`. The live list carries more
than that, and the extra labels change the EV numerator.

**Enumeration is a step, not an assumption.** Before any export:

1. Open the fuel dropdown in the live VAHAN dashboard and copy every label, one per row, into
   `data/raw/fuel_filter_labels.csv`.
2. Run the export.
3. `scripts/01_clean_vahan.py` writes every label that actually appeared in the pull to
   `data/clean/fuel_labels_observed.csv`, with its treatment and a flag for labels missing from the
   declared map. An unmapped label is printed as `UNMAPPED` and retained as `UNCLASSIFIED`.

The table below is the declared treatment for the labels seen so far. It is edited only with a
dated `CHANGELOG.md` entry and a QA row, because a wrong entry here silently moves the EV count.

| VAHAN fuel label (as printed) | Treatment | Note |
|---|---|---|
| `ELECTRIC(BOV)` | EV | Battery-operated vehicle. The main series. |
| `PURE EV` | EV | Treated as BEV. Check for double counting against `ELECTRIC(BOV)` in the same month. |
| `PLUG-IN HYBRID` | Not EV | Excluded; counted in `fuel_other`. |
| `HYBRID` | Not EV | Excluded; counted in `fuel_other`. |
| `STRONG HYBRID EV` | Not EV | The label contains "EV". It is not one. Excluded. |
| `FUEL CELL` | Not EV | Excluded; counted in `fuel_other`. |
| `SOLAR` | Not EV | Excluded; counted in `fuel_other`. |
| `PETROL`, `DIESEL`, `CNG ONLY`, `LPG ONLY` | Comparator | Denominator only. |
| `PETROL/HYBRID`, `DIESEL/HYBRID` | Not EV | Excluded; counted in `fuel_other`. |
| *(anything else)* | `UNCLASSIFIED` | Retained and flagged. Never dropped. |

**Rule:** if `ELECTRIC(BOV)` and `PURE EV` both return non-zero for the same state-month-category,
check whether they are additive or overlapping before summing. `01_clean_vahan.py` writes a
cleaning-log row for every such cell and records the sum as potentially double-counted.

---

## 3. Category mapping

| Bucket | VAHAN category strings mapped in |
|---|---|
| `2W` | `MOTOR CYCLE`, `SCOOTER`, `MOPED`, `TWO WHEELER` |
| `2W_lowspeed` | Low-speed e-2W, where reported separately |
| `3W_passenger` | `AUTO RICKSHAW`, `E-RICKSHAW(P)`, `E-RICKSHAW WITH CART (G)`, `THREE WHEELER (PASSENGER)` |
| `3W_goods` | `GOODS CARRIER` (3W), `THREE WHEELER (GOODS)` |
| `4W_car` | `MOTOR CAR`, `JEEP`, `TAXI`, `FOUR WHEELER (PASSENGER)` |
| `4W_goods` | `LIGHT GOODS VEHICLE`, `GOODS CARRIER` (4W), N1 |
| `bus` | `BUS`, `STAGE CARRIAGE`, `CONTRACT CARRIAGE` |

`E-RICKSHAW WITH CART (G)` is a goods vehicle by function but sits in the e-rickshaw family. It is
mapped to `3W_goods` and the choice is flagged in the QA log, because it changes the Delhi
passenger-3W series materially.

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
| EV share of new registrations | BEV registrations | All-fuel registrations, same state × month × category |
| EVs per 1,000 population | Cumulative BEV registrations | State population, NCP projection for the matching year |
| Public chargers per 100 EVs | Cumulative public charging **stations** | Cumulative BEV registrations (stock basis) |
| Monthly growth | BEV registrations, month *m* | BEV registrations, month *m−1* |

**Population source:** National Commission on Population projections. Projected, not census. This is
stated wherever the figure is used.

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
| Fast charger | A DC outlet. "Fast charger suitable for cars" is a narrower count than "fast charger". |
| Swapping station | A battery-swap point. Not a charger. Never summed with chargers. |

Every charging row carries `count_type`, `count`, `as_of_date` and `source_id`. Rows with
different `count_type` are never summed. See QA-004 and QA-005.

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
