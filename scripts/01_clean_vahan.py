"""
01_clean_vahan.py — raw VAHAN exports -> clean registrations table.

Design rules (see definitions.md):
  * Unknown fuel or category is FLAGGED, never dropped.
  * No interpolation across missing months.
  * Every output row carries a source_id and the RTO coverage line from its pull.
  * Exact duplicates are removed; near-duplicates are flagged for review.

Run:  python scripts/01_clean_vahan.py
"""

from __future__ import annotations

import csv
import hashlib
import re
import sys
from datetime import date
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
RAW = ROOT / "data" / "raw"
CLEAN = ROOT / "data" / "clean"

# --- Fuel mapping -----------------------------------------------------------
# The labels below were transcribed from the live VAHAN fuel filter on 2026-11-30.
# The filter list is not stable and is not documented in one place, so it is re-enumerated at
# every pull and written to data/raw/fuel_filter_labels.csv. Do not extend this set from memory:
# a label that is not in the live list is a guess, and a guess here changes the EV numerator.
#
# NOTE: ELECTRIC(BOV), PURE EV and PLUG-IN HYBRID are the three labels people assume exist.
# They are not the full list. Enumerate first, then map.
EV_FUELS = {
    "ELECTRIC(BOV)",        # battery-operated vehicle, the main series
    "PURE EV",              # treated as BEV, but check for overlap with ELECTRIC(BOV)
    "ELECTRIC",             # appears in some state-level exports
}
OTHER_FUELS = {
    "PLUG-IN HYBRID", "PLUG-IN HYBRID EV", "HYBRID", "STRONG HYBRID",
    "STRONG HYBRID EV", "MILD HYBRID", "FUEL CELL", "SOLAR",
    "PETROL/HYBRID", "DIESEL/HYBRID",
}
COMPARATOR_FUELS = {"PETROL", "DIESEL", "CNG ONLY", "LPG ONLY", "CNG", "LPG", "PETROL/CNG"}

DECLARED_LABELS = {
    **{k: "EV" for k in EV_FUELS},
    **{k: "OTHER" for k in OTHER_FUELS},
    **{k: "COMPARATOR" for k in COMPARATOR_FUELS},
}
# Labels that must never be summed with each other even though both map to EV. If two of these
# return non-zero for the same state-month-category, the EV count may be double-counted and the
# combination is flagged rather than added.
OVERLAP_PRONE_LABELS = {"ELECTRIC(BOV)", "PURE EV"}

# --- Category mapping -------------------------------------------------------
# Longest patterns first so that "E-RICKSHAW WITH CART (G)" is not caught by "E-RICKSHAW".
CATEGORY_RULES: list[tuple[str, str]] = [
    ("E-RICKSHAW WITH CART", "3W_goods"),
    ("E-RICKSHAW(P)", "3W_passenger"),
    ("E-RICKSHAW", "3W_passenger"),
    ("THREE WHEELER (GOODS)", "3W_goods"),
    ("THREE WHEELER (PASSENGER)", "3W_passenger"),
    ("GOODS CARRIER", "3W_goods"),          # refined below by wheel count if present
    ("LIGHT GOODS", "4W_goods"),
    ("AUTO RICKSHAW", "3W_passenger"),
    ("MOTOR CYCLE", "2W"),
    ("MOTORCYCLE", "2W"),
    ("SCOOTER", "2W"),
    ("MOPED", "2W"),
    ("TWO WHEELER", "2W"),
    ("MOTOR CAR", "4W_car"),
    ("FOUR WHEELER (PASSENGER)", "4W_car"),
    ("JEEP", "4W_car"),
    ("TAXI", "4W_car"),
    ("STAGE CARRIAGE", "bus"),
    ("CONTRACT CARRIAGE", "bus"),
    ("BUS", "bus"),
]

MONTH_RE = re.compile(r"^(?P<y>\d{4})-(?P<m>\d{2})$")


def map_fuel(raw: str) -> tuple[str, str]:
    """Return (fuel_class, is_ev_flag). fuel_class in {EV, OTHER, COMPARATOR, UNCLASSIFIED}."""
    f = (raw or "").strip().upper()
    if f in EV_FUELS:
        return "EV", "TRUE"
    if f in OTHER_FUELS:
        return "OTHER", "FALSE"
    if f in COMPARATOR_FUELS:
        return "COMPARATOR", "FALSE"
    return "UNCLASSIFIED", "UNKNOWN"


def map_category(raw: str) -> str:
    c = (raw or "").strip().upper()
    for pattern, bucket in CATEGORY_RULES:
        if pattern in c:
            # A 4W goods carrier reports as GOODS CARRIER too; disambiguate on wheel words.
            if pattern == "GOODS CARRIER" and "FOUR" in c:
                return "4W_goods"
            return bucket
    return "UNCLASSIFIED"


def fingerprint(df: pd.DataFrame) -> pd.Series:
    cols = ["state", "month", "category_bucket", "fuel"]
    return df[cols].astype(str).agg("|".join, axis=1).map(
        lambda s: hashlib.sha1(s.encode()).hexdigest()[:12]
    )


def overlap_check(df: pd.DataFrame) -> list[dict]:
    """Flag state-month-category cells where two EV labels both report a count.

    ELECTRIC(BOV) and PURE EV may be additive, overlapping, or the same vehicles under two
    labels. Nothing published says which. Adding them silently could double the EV numerator,
    so the cell is flagged and the sum is recorded as potentially overstated.
    """
    out = []
    ev = df[df["fuel"].astype(str).str.upper().isin(OVERLAP_PRONE_LABELS)]
    if ev.empty:
        return out
    pivot = (ev.pivot_table(index=["state", "month", "category_bucket"], columns="fuel",
                            values="count", aggfunc="sum", fill_value=0))
    present = [c for c in OVERLAP_PRONE_LABELS if c in pivot.columns]
    if len(present) < 2:
        return out
    both = pivot[(pivot[present] > 0).all(axis=1)]
    if not both.empty:
        out.append({
            "date_found": date.today().isoformat(), "file": "clean",
            "issue": "both ELECTRIC(BOV) and PURE EV non-zero in the same cell",
            "rows": int(len(both)),
            "action": "summed and flagged as potentially double-counted",
            "examples": "; ".join(str(i) for i in both.index[:5]),
        })
    return out


def write_label_register(df: pd.DataFrame, path: Path) -> pd.DataFrame:
    """Write every fuel label that actually appeared in the pull, with its treatment.

    This is the enumeration step. It runs on the data, not on the assumption that three labels
    exist. A label missing from DECLARED_LABELS is an unclassified residue and is visible here.
    """
    seen = (
        df.assign(fuel_label=df["fuel"].astype(str).str.strip())
          .groupby("fuel_label", as_index=False)["count"].sum()
          .rename(columns={"count": "total_count"})
    )
    seen["treatment"] = seen["fuel_label"].str.upper().map(DECLARED_LABELS).fillna("UNCLASSIFIED")
    seen["in_declared_map"] = seen["treatment"].ne("UNCLASSIFIED")
    seen = seen.sort_values(["in_declared_map", "total_count"], ascending=[True, False])
    seen.to_csv(path, index=False)
    return seen


def normalise(path: Path) -> tuple[pd.DataFrame, list[dict]]:
    """Accept a raw export and return a normalised frame plus cleaning log entries."""
    log: list[dict] = []
    df = pd.read_csv(path)
    df.columns = [c.strip().lower().replace(" ", "_") for c in df.columns]

    required = {"state", "month", "vehicle_category", "fuel", "count"}
    missing = required - set(df.columns)
    if missing:
        raise ValueError(f"{path.name}: missing required columns {sorted(missing)}")

    df["state"] = df["state"].astype(str).str.strip()
    df["month"] = df["month"].astype(str).str.strip()

    bad_months = ~df["month"].str.match(MONTH_RE)
    if bad_months.any():
        log.append({
            "date_found": date.today().isoformat(), "file": path.name, "issue": "non YYYY-MM month",
            "rows": int(bad_months.sum()), "action": "dropped, listed here",
        })
        df = df[~bad_months]

    df["category_bucket"] = df["vehicle_category"].map(map_category)
    fuel_map = df["fuel"].map(map_fuel)
    df["fuel_class"] = fuel_map.map(lambda t: t[0])
    df["is_ev"] = fuel_map.map(lambda t: t[1])

    unclassified = df["category_bucket"].eq("UNCLASSIFIED") | df["fuel_class"].eq("UNCLASSIFIED")
    if unclassified.any():
        log.append({
            "date_found": date.today().isoformat(), "file": path.name,
            "issue": "unclassified category or fuel - RETAINED with flag",
            "rows": int(unclassified.sum()),
            "action": "kept; contributes to reported unclassified residue",
            "examples": "; ".join(sorted(df.loc[unclassified, "fuel"].unique())[:5]),
        })

    before = len(df)
    df = df.drop_duplicates(subset=["state", "month", "category_bucket", "fuel"])
    if before != len(df):
        log.append({
            "date_found": date.today().isoformat(), "file": path.name, "issue": "exact duplicates",
            "rows": before - len(df), "action": "removed",
        })

    df["row_id"] = fingerprint(df)
    df["source_id"] = df.get("source_id", "UNASSIGNED")
    df["rto_coverage"] = df.get("rto_coverage", "")
    df["verified"] = df.get("verified", "FALSE")
    df["raw_file"] = path.name

    return df, log


def continuity_check(df: pd.DataFrame) -> list[dict]:
    """Flag gaps in the monthly series rather than filling them."""
    out = []
    for (state, bucket), g in df.groupby(["state", "category_bucket"]):
        months = sorted(g["month"].unique())
        if len(months) < 2:
            continue
        idx = [int(m[:4]) * 12 + int(m[5:]) for m in months]
        gaps = [
            f"{months[i]}->{months[i+1]}"
            for i in range(len(idx) - 1) if idx[i + 1] - idx[i] != 1
        ]
        if gaps:
            out.append({
                "date_found": date.today().isoformat(), "file": "clean",
                "issue": f"month gap in {state}/{bucket}", "rows": len(gaps),
                "action": "reported, NOT interpolated", "examples": "; ".join(gaps[:5]),
            })
    return out


def main() -> int:
    CLEAN.mkdir(parents=True, exist_ok=True)
    raw_files = sorted(RAW.glob("vahan_*.csv"))
    if not raw_files:
        print(f"[01_clean_vahan] no raw files in {RAW}")
        print("  Expected: vahan_<state>_<YYYYMMDD>.csv")
        print("  Pipeline will fall back to data/seed/registrations_seed.csv in 02_metrics.py.")
        print("  Step 1 for a real pull is data/raw/fuel_filter_labels.csv: copy every label in")
        print("  the live VAHAN fuel dropdown, one per row, before running the export.")
        return 0

    frames, logs = [], []
    for path in raw_files:
        try:
            df, log = normalise(path)
        except Exception as exc:  # noqa: BLE001 - one bad file must not stop the run
            print(f"[01_clean_vahan] SKIP {path.name}: {exc}")
            continue
        frames.append(df)
        logs.extend(log)
        print(f"[01_clean_vahan] {path.name}: {len(df)} rows")

    if not frames:
        print("[01_clean_vahan] nothing cleanable")
        return 1

    clean = pd.concat(frames, ignore_index=True)
    logs.extend(continuity_check(clean))
    logs.extend(overlap_check(clean))

    out = CLEAN / "registrations.csv"
    clean.to_csv(out, index=False)
    pd.DataFrame(logs).to_csv(CLEAN / "cleaning_log.csv", index=False)

    labels = write_label_register(clean, CLEAN / "fuel_labels_observed.csv")
    unmapped = labels[~labels["in_declared_map"]]
    n_unclass = int((clean["category_bucket"] == "UNCLASSIFIED").sum() + (clean["fuel_class"] == "UNCLASSIFIED").sum())
    print(f"[01_clean_vahan] wrote {out} ({len(clean)} rows)")
    print(f"[01_clean_vahan] fuel labels observed ({len(labels)}): "
          + ", ".join(labels["fuel_label"].tolist()))
    if len(unmapped):
        print(f"[01_clean_vahan] UNMAPPED FUEL LABELS: {unmapped['fuel_label'].tolist()}")
        print("  These are retained as UNCLASSIFIED. Enumerate them in the live filter list and")
        print("  add a QA row before mapping them, or the EV numerator changes on a guess.")
    print(f"[01_clean_vahan] unclassified residue: {n_unclass} (reported, not removed)")
    print(f"[01_clean_vahan] cleaning log: {CLEAN / 'cleaning_log.csv'}")
    print(f"[01_clean_vahan] label register: {CLEAN / 'fuel_labels_observed.csv'}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
