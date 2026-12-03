# data/raw

Untouched downloads. Nothing in this folder is edited by hand or by script.

## Naming

```
vahan_<state>_<YYYYMMDD>.csv          e.g. vahan_delhi_20261130.csv
vahan_<state>_<YYYYMMDD>_allfuel.csv  the same pull with the fuel filter left at All, for the denominator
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

### The two exports to make

Set **X-Axis = Fuel** and **Y-Axis = Month Wise**. Everything else stays at All, except Status,
which is Registered. One export per state. The state selector is the field that decides scope: if
more than one state is selected the portal returns one table for all of them with no state column,
and that table cannot be split afterwards.

Leave **Type** at All. The first pull came back titled `Type (Transport)`, which restricts it to
transport-category vehicles and puts it outside an all-vehicle count without saying so anywhere
except the title.

That gives a Fuel x Month grid: 34 fuel rows, one column per month, plus a Total column and a Total
row. `01_clean_vahan.py` reads this shape directly, including the metadata block the portal
prepends.

A second export with **X-Axis = Fuel, Y-Axis = Month Wise, and the fuel filter left at All** is
what supplies the denominator for EV share. The first pull came back with every non-electric fuel at
zero, which means the EV Type filter was active on it, so there is no denominator and no share can
be computed from it. If the portal does not offer an unfiltered fuel axis, note that in
`MANIFEST.csv` and EV share stays unavailable rather than being estimated.

Name each file `vahan_<state>_<YYYYMMDD>.csv`, or `vahan_<state>_<YYYYMMDD>_allfuel.csv` for the
denominator export, and add a row to `MANIFEST.csv` with the access date.

### Loading more than one pull

`01_clean_vahan.py` keeps the most recent access date for any state, month, category and fuel key.
A re-pull therefore replaces the older row, and the older file stays in this folder as the record of
what the portal said on the earlier date. The cleaning log names how many rows were superseded.

Two files dated the same day that disagree stop the build. An EV-filtered export and an all-fuel
export of one state share the fuel rows with different counts, and the cleaner has no basis for
choosing between them. If the all-fuel export comes back with petrol and diesel non-zero, it
contains the EV rows as well, so load that one and leave the EV-filtered file here as the record.
If it comes back with the non-electric fuels still at zero, the EV Type filter is still on and the
denominator is not in the file.

### What the cleaner reads

The portal grid is melted to five columns. A long table in this shape is also accepted, which is
useful if a state's figures are transcribed from a PDF.

| Column | Format | Note |
|---|---|---|
| `state` | `Delhi`, `Maharashtra`, `Karnataka` | Recovered from the filename for a portal grid |
| `month` | `YYYY-MM` | A registration month, not the pull date |
| `vehicle_category` | the report's vehicle-class text, or `ALL` | A Fuel x Month grid carries no category, so every row is `ALL` |
| `fuel` | the report's fuel label | Must appear in `fuel_filter_labels.csv` |
| `count` | integer | Registrations for that month and fuel |

The portal's Total row and Total column are dropped before anything is summed. The portal total
counts strong hybrids, and this tracker does not, so its total is not the numerator. A month equal
to the pull month is dropped as partial rather than extrapolated.

`01_clean_vahan.py` then maps the fuel labels, flags anything the map does not cover, checks month
continuity, and writes `data/clean/registrations.csv`. The registration chart is wired in
`02_metrics.py` and redraws on the next `python run_all.py`. No code change is needed to switch from
seed to real data.

## What is here now

`fuel_filter_labels.csv` is populated: 34 labels, enumerated from the live filter on 2 December
2026.

`vahan_dl-ka-mh_20261202.csv` is the first real export: a Fuel x Month grid for 2024-01 to
2026-12, 34 fuel rows, three states. It is stored exactly as the portal produced it, including the
quoted metadata block the portal prepends and the literal `\n\n` characters it uses instead of a
newline. `01_clean_vahan.py` reads that format directly.

Four things about that file decide how it is used:

| Property | Consequence |
|---|---|
| The title reads `Type (Transport)` | The pull covers transport-category vehicles only. Private registrations are outside it, which is one reason its July 2026 count sits below a published all-Delhi figure |
| Only `ELECTRIC(BOV)`, `PURE EV` and `STRONG HYBRID EV` are non-zero | The EV Type filter was active, so no all-fuel denominator is in the file and no EV share can be computed from it |
| No state dimension | The three states are one combined series. No per-state figure can be taken from it. See QA-017 |
| A `Total` row and a `Total` column | Both are dropped. The portal's total includes strong hybrids, which this tracker excludes |
| December 2026 is two days long | Dropped as a partial month rather than plotted |

The metadata block also lists every option in every dropdown. That is the full domain, not the
selection, so it cannot be read as a record of what was chosen. The title is the exception: it
names the vehicle Type, and the cleaner logs it.

The cleaner recovers the state from the filename, so a per-state pull is a matter of naming the
file `vahan_delhi_20261202.csv` and re-running. Nothing else changes.
