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

## What is here now

Nothing. The pipeline runs on `data/seed/` until the first pull. See `CHANGELOG.md` v0.6.1.
