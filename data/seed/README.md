# data/seed

Scaffold data so the pipeline runs end to end before the VAHAN pull is complete.

**This is not a finding.** Rows here carry `verified` flags and the note generator prints anything
unverified with an `[UNVERIFIED]` marker.

| File | What it is | Verification state |
|---|---|---|
| `policy_seed.csv` | 23 policy measures across 3 states. Delhi's rows carry clause numbers; the Maharashtra and Karnataka rows cite the source document. | All three instruments were retrieved and read: S013, S016 and S003. |
| `tco_inputs.csv` | 5-year TCO inputs for e-3W vs CNG 3W | Mixed: each row carries `basis` = `primary` or `assumption`. 14 are assumptions. |
| `charging_seed.csv` | 15 charging observations across 4 counting units | 15 of 15 verified against S017, S018, S019, S021 and S022. The swapping rows are dated 1 July 2025; QA-019 records the identical table in S023. |
| `registrations_seed.csv` | 4 Delhi months, Apr to Jul 2026 | 0 of 4 verified. All four are reported by S008, a secondary source whose pure EV definition and vehicle scope are unnamed. |
| `uptake_seed.csv` | 6 incentive-application counts by segment, as of 26 Nov 2026 | 0 of 6 verified |

## Replacing seed data

1. `policy_seed.csv` is replaced only by a `data/clean/policy.csv` built from the same primary
   documents. All three instruments are in hand: the Delhi gazette, the Maharashtra GR and the
   Karnataka order.
2. `tco_inputs.csv` is replaced input by input as each figure is sourced. An input moves from
   `assumption` to `primary` only when a `source_id` is attached.
3. `charging_seed.csv` and `registrations_seed.csv` are superseded the moment `data/raw/` has a
   real pull. `01_clean_vahan.py` writes `data/clean/registrations.csv` and `02_metrics.py` prefers
   it automatically.
4. `uptake_seed.csv` is replaced when the Transport Department incentive dashboard is located. Until
   then every row stays `verified = FALSE`.

## Rule

A seed row may be wrong. It may not be silent. Every row carries either a `verified` flag or a
`basis` column, and the note generator refuses to print an unmarked figure that traces to an
unverified row.
