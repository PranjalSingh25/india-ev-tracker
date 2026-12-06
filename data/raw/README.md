# data/raw

Untouched downloads. Nothing in this folder is edited by hand or by script.

## Naming

```
vahan_<state>_<YYYYMMDD>.csv          e.g. vahan_delhi_20261130.csv
vahan_<state>_<YYYYMMDD>_allfuel.csv  the same pull with the fuel filter left blank, for the denominator
vahan_<state>_<YYYYMMDD>_byclass.csv  Fuel x Vehicle Class diagnostic, not a monthly series
vahan_<state>_<YYYYMMDD>_coverage.png screenshot of the RTO coverage line at pull time
parliament/<house>_<qtype>_<number>_<YYYYMMDD>.pdf   Parliament reply, e.g. lsauq_2567_20251216.pdf
<state>_<instrument>_<YYYYMMDD>.pdf   gazette notification, GR or policy document
fuel_filter_labels.csv                every label in the live VAHAN fuel dropdown, one per row
```

A pull that has been replaced stays on disk. Put it in `superseded/`, which the cleaner does not
read, and say in `MANIFEST.csv` what replaced it. Diagnostics that are not monthly series go in
`diagnostics/`.

The access date is in the filename because a source that does not carry its own date is a source
that cannot be cited later.

## Fuel label list

`fuel_filter_labels.csv` is filled before the export, not after. Copy every label from the live
VAHAN fuel dropdown into it. `scripts/01_clean_vahan.py` then writes the labels that actually
appeared in the pull to `data/clean/fuel_labels_observed.csv` and flags any that the mapping does
not recognise.

## Manifest

`MANIFEST.csv` records one row per file: filename, source_id, URL or retrieval route, document
date, access date, and any note on the retrieval (proxy failure, partial page, login wall).

A raw file without a manifest row is treated as unattributed and is not used.

## Rules

1. **Never edit a file in this folder.** Clean it in `scripts/`, not in Excel.
2. **Never overwrite.** A re-pull gets a new access date, even if the content is identical. The
   fact that it was still the same on a later date is information.
3. **Keep the coverage screenshot.** VAHAN reports its own RTO coverage; that number changes and
   is needed to interpret every registration figure pulled that day.
4. **Committed raw files are deliberate.** `data/raw/vahan_*.csv` and `fuel_filter_labels.csv` are
   a few kilobytes each and are the only record of what the portal said on the day, so they are
   committed and every figure in the note can be re-derived from them. Other raw pulls, including
   PDFs, stay gitignored; if one has to be committed, add a narrow exception in `.gitignore` and say
   why in the commit message.

## How to pull, and why it is a manual step

The source is `analytics.parivahan.gov.in/analytics/vahanpublicreport`. It replaced the legacy
`vahan4dashboard`, which was discontinued after 15 August 2026 (QA-007).

The fuel filter is readable without any interaction: the 34 labels are in the page markup, and that
is where `fuel_filter_labels.csv` came from. The report is not. The form bears a CAPTCHA
(`/analytics/captcha-gen`), and the results table only renders after a POST that carries a solved
CAPTCHA. There is no documented bulk download and no captcha-free endpoint, so the export is done
by hand in a browser.

The report is a two-axis crosstab. You pick what goes down the rows and what goes across the
columns, and the export is that grid, not a flat table. The axes offered are:

| Axis | Options |
|---|---|
| X-Axis | Total Consolidated, Vehicle Category, Vehicle Class, Vehicle Type, Norms, Fuel, Owner Type, Vehicle Category Group |
| Y-Axis | Vehicle Category, Vehicle Category Group, Vehicle Class, Vehicle Type, Norms, Fuel, Maker, State Wise, Manufacturing Year, Financial Year, Calendar Year, Month Wise |

### The export to make, once per state

The form has two fuel filters, `Fuel` and `EV Type`. Both must be left blank. A pull with either
one set returns only the electric labels and no denominator.

| Field | Set to |
|---|---|
| State | one state |
| Status | **All** |
| Fuel | blank |
| EV Type | blank |
| Type | **blank** |
| X-Axis | Month Wise |
| Y-Axis | Fuel |

`Status` has no `Registered` option. The live list is All, Active and a set of terminal states.
`All` is used because the tracker counts registrations in the month they happened, and `Active`
would shrink the historical months every time a vehicle is scrapped.

`Type` has no `All` option. It offers Transport and Non-Transport, so blank is the only setting
that covers both. When it is blank the export title does not name a Type at all, which is why the
scope is recorded from the data and not from the title.

The axes can be set either way round. X-Axis = Month Wise with Y-Axis = Fuel produces months down
and fuels across; the other way produces the transpose. `01_clean_vahan.py` accepts both and
normalises them to the same long table.

The state selector is the field that decides scope. If more than one state is selected the portal
returns one table for all of them with no state column, and that table cannot be split afterwards.

An all-fuel pull is the only one that can supply a denominator. If every fossil fuel comes back at
zero, a fuel filter is still on, there is no denominator, and no share is computed. Name the file
`vahan_<state>_<YYYYMMDD>_allfuel.csv` and add a row to `MANIFEST.csv` with the access date.

To check a pull before saving it, the `PETROL` row must be non-zero and the `Total` row must be
several times the size of an EV-only pull. A Vehicle Class grid is a separate diagnostic and is not
a monthly series.

### Loading more than one pull

`01_clean_vahan.py` keeps the most recent access date for any state, month, category and fuel key.
A re-pull therefore replaces the older row. The older file stays in this folder as the record of
what the portal said on the earlier date, unless it has been retired to `superseded/`, which the
cleaner does not read. The cleaning log names how many rows were superseded.

Two files dated the same day that disagree stop the build. An EV-filtered export and an all-fuel
export of one state share the fuel rows with different counts, and the cleaner has no basis for
choosing between them. If the all-fuel export comes back with petrol and diesel non-zero, it
contains the EV rows as well, so load that one and leave the EV-filtered file here as the record.
If it comes back with the fossil fuels still at zero, the EV Type filter is still on and the
denominator is not in the file.

### What the cleaner reads

The portal grid is melted to the five columns below. When the pull contains fossil fuels, a sixth
column, `denominator_all_fuel`, carries the state-month total across every fuelled row except
`NOT APPLICABLE`. A long table in this shape is also accepted, which is useful if a state's figures
are transcribed from a PDF.

| Column | Format | Note |
|---|---|---|
| `state` | `Delhi`, `Maharashtra`, `Karnataka` | Recovered from the filename for a portal grid |
| `month` | `YYYY-MM` | A registration month, not the pull date |
| `vehicle_category` | the report's vehicle-class text, or `ALL` | A Fuel x Month grid carries no category, so every row is `ALL` |
| `fuel` | the report's fuel label | Must appear in `fuel_filter_labels.csv` |
| `count` | integer | Registrations for that month and fuel |
| `denominator_all_fuel` | integer | All fuelled registrations for the state and month, written only when the pull has fossil rows |

The portal's Total row and Total column are dropped before anything is summed. The portal total
counts strong hybrids, and this tracker does not, so its total is not the numerator. A month equal
to the pull month is dropped as partial rather than extrapolated.

`01_clean_vahan.py` then maps the fuel labels, flags anything the map does not cover, checks month
continuity, and writes `data/clean/registrations.csv`. The registration chart is wired in
`02_metrics.py` and redraws on the next `python run_all.py`. No code change is needed to switch from
seed to real data.

## What is here now

`fuel_filter_labels.csv` is populated: 34 labels, enumerated from the live filter on 2 December
2026. The 4 December pulls returned the same 34 labels.

Three single-state all-fuel exports were taken on 4 December 2026, one for each state:

| File | State | Grid |
|---|---|---|
| `vahan_delhi_20261204_allfuel.csv` | Delhi | months down, fuels across |
| `vahan_maharashtra_20261204_allfuel.csv` | Maharashtra | months down, fuels across |
| `vahan_karnataka_20261204_allfuel.csv` | Karnataka | months down, fuels across |

Each covers 2024-01 to 2026-12 with 34 fuel labels. Every fossil fuel is non-zero, so each file
supplies its own denominator. December 2026 is four days long and is dropped as a partial month.
The portal Total row and column are dropped, and `denominator_all_fuel` is written per state and
month.

The first pull, `vahan_dl-ka-mh_20261202.csv`, is in `superseded/`. It combined three states, was
scoped to transport vehicles and was filtered to electric fuel types, so it supports no per-state
figure and no share. It is kept as the record of what the portal returned on that date.

`diagnostics/vahan_delhi_20261204_byclass_allfuel.csv` is a Fuel x Vehicle Class grid for Delhi.
It has no month axis, is not read by the cleaner, and is used only to test whether the two
battery-electric labels split by vehicle class (QA-018). They do not: both appear in e-rickshaws,
two-wheelers, cars and buses.

`maharashtra_ev_policy_20250523.pdf` is the Government Resolution behind the Maharashtra policy
rows. It is source S016, dated 23 May 2025, and states a policy period of 1 April 2025 to 31 March
2030. It carries no total outlay, so the Rs 1,993 crore and Rs 1,995 crore figures stay as
secondary reports (QA-010).

`parliament/` holds the six replies behind the charging counts. S017 is Lok Sabha Unstarred
Question 2567 of 16 December 2025, which gives 29,151 stations with a state annexure and a fast and
slow split. S018 is Lok Sabha Question 453 of 21 July 2026, which gives 52,718 stations and 16,561
with a car fast charger, attributed to the BHEL portal. S019 is Lok Sabha Question 3760 of 11 August
2026, which gives 67,657 EV chargers as of 7 August 2026, including 1,139 at battery swapping
stations. S021 is Rajya Sabha Question 2333 of 7 August 2026, which gives 52,718 stations as of 29
July 2026 with a state annexure: Delhi 2,370, Karnataka 6,805, Maharashtra 6,985. S022 is Lok Sabha
Question 808 of 24 July 2025, which gives 2,611 battery swapping stations as on 1 July 2025, with
Delhi 878, Karnataka 347 and Maharashtra 24. S023 is Lok Sabha Question 669 of 6 February 2025, which
carries the same table dated as on 27 January 2025; the duplication is QA-019.

The metadata block can be truncated at the start, and the title format changed on 4 December 2026:
it no longer names a vehicle Type. The scope and years are read from the end of the block, and the
cleaner logs the title as stating no Type filter. The block still lists every option in every
dropdown, which is the full domain rather than the selection.
