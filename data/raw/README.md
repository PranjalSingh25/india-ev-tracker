# data/raw

Untouched downloads. Nothing in this folder is edited by hand or by script.

## Naming

```
vahan_<state>_<YYYYMMDD>.csv          e.g. vahan_delhi_20261130.csv
vahan_<state>_<YYYYMMDD>_coverage.png screenshot of the RTO coverage line at pull time
morth_reply_<YYYYMMDD>.pdf            Parliament reply, dated by the reply date
<state>_<instrument>_<YYYYMMDD>.pdf   gazette notification, GR or policy document
fuel_filter_labels.csv                every label in the live VAHAN fuel dropdown, one per row
```

The access date is in the filename because a source that does not carry its own date is a source
that cannot be cited later.

## Fuel label list

`fuel_filter_labels.csv` is filled before the export, not after. Copy every label from the live
VAHAN fuel dropdown into it. `scripts/01_clean_vahan.py` then writes the labels that actually
appeared in the pull to `data/clean/fuel_labels_observed.csv` and flags any that the mapping does
not recognise. The three labels people assume exist are not the whole list.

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
4. Raw pulls are gitignored by default. If a file is small and essential for reproducibility,
   remove the pattern in `.gitignore` for that specific file and say why in the commit message.

## How to pull, and why it is a manual step

The source is `analytics.parivahan.gov.in/analytics/vahanpublicreport`. It replaced the legacy
`vahan4dashboard`, which was discontinued after 15 August 2026 (QA-007).

The fuel filter is readable without any interaction: the 34 labels are in the page markup, and that
is where `fuel_filter_labels.csv` came from. The report is not. The form bears a CAPTCHA
(`/analytics/captcha-gen`), and the results table only renders after a POST that carries a solved
CAPTCHA. There is no documented bulk download and no captcha-free endpoint, so the export is done
by hand in a browser, one state at a time.

Per state, in the public report form:

| Field | Value |
|---|---|
| State | Delhi, then Maharashtra, then Karnataka, one export each |
| Time period | Calendar year, or a custom range from 2024-12-01 to 2026-11-30 |
| Category group | leave at all |
| Fuel | leave at all |
| EV type | leave at all |
| Status | Registered |

Export each one, name it `vahan_<state>_<YYYYMMDD>.csv`, and add a row to `MANIFEST.csv` with the
access date.

### What the file must contain

`01_clean_vahan.py` reads five columns and rejects the file if any are missing:

| Column | Format | Note |
|---|---|---|
| `state` | `Delhi`, `Maharashtra`, `Karnataka` | Matches the name in the report |
| `month` | `YYYY-MM` | A registration month, not the pull date |
| `vehicle_category` | the report's vehicle-class text | Mapped in `definitions.md` section 3 |
| `fuel` | the report's fuel label | Must appear in `fuel_filter_labels.csv` |
| `count` | integer | Registrations for that month, category and fuel |

The portal export does not use these names. Rename the headers, do not reshape the rows: one row per
state, month, category and fuel, with no merged cells. A totals row is dropped and logged by the
month check rather than silently counted, but it is cleaner not to export one.

`01_clean_vahan.py` then maps the fuel labels, flags anything the map does not cover, checks month
continuity, and writes `data/clean/registrations.csv`. The registration chart with policy markers is
already wired in `02_metrics.py` and will redraw itself against the new data on the next
`python run_all.py`. No code change is needed to switch from seed to real data.

## What is here now

`fuel_filter_labels.csv` is populated: 34 labels, enumerated from the live filter on 2 December
2026. No registration export has been pulled, so `MANIFEST.csv` is empty and the pipeline runs on
`data/seed/`. See `CHANGELOG.md` v0.6.2.
