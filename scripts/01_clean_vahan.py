"""
01_clean_vahan.py: raw VAHAN exports -> clean registrations table.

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
import io
import re
import sys
from datetime import date
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
RAW = ROOT / "data" / "raw"
CLEAN = ROOT / "data" / "clean"

# --- Fuel mapping -----------------------------------------------------------
# The map lives in fuel_map.py so that this step and 02_metrics.py cannot drift apart.
# It was enumerated from the live VAHAN filter on 2026-12-02: 34 labels, of which 2 are BEV.
# See data/raw/fuel_filter_labels.csv for the register and QA-016 for what the earlier
# assumed map got wrong. Do not extend the map from memory: a guessed label changes the
# EV numerator, and the filter is not stable between pulls.
from fuel_map import (  # noqa: E402  (import after sys.path is set by the interpreter)
    DECLARED_LABELS,
    OVERLAP_PRONE_EV_LABELS as OVERLAP_PRONE_LABELS,
    classify as classify_fuel,
)

LABEL_REGISTER = RAW / "fuel_filter_labels.csv"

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

# --- Reading the portal's own export ----------------------------------------
# analytics.parivahan.gov.in does not emit a plain CSV. It writes a quoted block naming every
# filter option, then two LITERAL backslash-n characters, then the table. The table is a wide
# Fuel x Month grid with a Total row and a Total column.
#
# Two traps, both silent:
#   1. The Total row and column double-count if the grid is melted as-is.
#   2. The Total row counts STRONG HYBRID EV. This tracker is BEV only (fuel_map.py), so the
#      portal's own total is not the numerator and must be recomputed from the fuel rows.
PORTAL_SEP = "\\n\\n"
MONTH_LABEL_RE = re.compile(r"^(?P<y>\d{4})-(?P<mon>[A-Za-z]{3})$")
MONTHS = {m: i for i, m in enumerate(
    ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"], 1)}

STATE_SLUGS = {
    "delhi": "Delhi", "dl": "Delhi",
    "maharashtra": "Maharashtra", "mh": "Maharashtra",
    "karnataka": "Karnataka", "ka": "Karnataka",
    "dl-ka-mh": "DL+KA+MH", "dl-mh-ka": "DL+KA+MH",
}

RAW_NAME_RE = re.compile(r"^vahan_(?P<slug>.+?)_(?P<date>\d{8})(?:_(?P<tag>[a-z]+))?$")


def state_from_filename(path: Path) -> tuple[str, date | None]:
    """Recover the state and the access date from vahan_<slug>_<YYYYMMDD>.csv."""
    m = RAW_NAME_RE.match(path.stem)
    if not m:
        return path.stem, None
    slug = m.group("slug").lower()
    state = STATE_SLUGS.get(slug, slug.replace("-", " ").title())
    try:
        access = date(int(m.group("date")[:4]), int(m.group("date")[4:6]), int(m.group("date")[6:]))
    except ValueError:
        access = None
    return state, access


def log_date(path: Path | None) -> str:
    """Date a cleaning-log row to the pull, not to the day the script ran.

    A finding belongs to the file it was found in. Dating rows to the run made every rerun look
    like a fresh discovery and changed the committed log for no reason.
    """
    if path is not None:
        _, access = state_from_filename(path)
        if access is not None:
            return access.isoformat()
    return date.today().isoformat()


TITLE_RE = re.compile(
    r"Type \((?P<type>[^)]*)\) Wise Fuel and Month Wise Data for (?P<scope>[^(]+)\((?P<years>[^)]*)\)"
)


def portal_title(path: Path) -> dict[str, str]:
    """Read the report title out of the metadata block, if there is one.

    The block also lists every option in every dropdown, which is the full domain rather than the
    selection. The title is the only part that states what was actually chosen, and it states the
    vehicle Type. That matters: a Transport-only pull is a subset of all registrations, and the
    difference is the first thing to check when a figure looks low against a published one.
    """
    text = path.read_text(encoding="utf-8-sig", errors="replace")
    if PORTAL_SEP not in text:
        return {}
    meta = text.split(PORTAL_SEP, 1)[0]
    m = TITLE_RE.search(meta)
    if not m:
        return {}
    return {k: m.group(k).strip() for k in ("type", "scope", "years")}


def read_portal_matrix(path: Path) -> pd.DataFrame | None:
    """Return the portal grid as a long frame, or None if this is not that format.

    Output columns: state, month (YYYY-MM), vehicle_category, fuel, count.
    The portal grid carries no category dimension, so every row is category ALL.
    """
    text = path.read_text(encoding="utf-8-sig", errors="replace")
    if PORTAL_SEP not in text:
        return None
    _, _, body = text.partition(PORTAL_SEP)
    if "Fuel," not in body[:40]:
        return None

    grid = pd.read_csv(io.StringIO(body))
    label_col = grid.columns[0]
    if str(label_col).strip().lower() != "fuel":
        return None

    # Drop the portal's own totals before anything is summed.
    grid = grid[grid[label_col].astype(str).str.strip().str.lower() != "total"]
    month_cols = [c for c in grid.columns if c not in (label_col, "Total")]
    grid = grid.set_index(label_col)[month_cols]

    long = (
        grid.reset_index()
        .melt(id_vars=label_col, var_name="month_label", value_name="count")
        .rename(columns={label_col: "fuel"})
    )

    parsed = long["month_label"].astype(str).str.strip().str.match(MONTH_LABEL_RE)
    dropped = int((~parsed).sum())
    long = long[parsed].copy()
    parts = long["month_label"].str.strip().str.extract(MONTH_LABEL_RE)
    long["month"] = parts["y"] + "-" + parts["mon"].str.title().map(
        lambda m: f"{MONTHS[m]:02d}")

    long["count"] = pd.to_numeric(long["count"], errors="coerce")
    long = long.dropna(subset=["count"])
    long["count"] = long["count"].astype(int)

    state, _ = state_from_filename(path)
    long["state"] = state
    long["vehicle_category"] = "ALL"
    # A portal export is the primary record, so its counts are verified by definition. What is
    # not verified is the scope: see the state slug in the filename and the QA row that records
    # whether the pull covered one state or several.
    long["source_id"] = "S009"
    long["verified"] = "TRUE"

    if dropped:
        print(f"[01_clean_vahan] {path.name}: {dropped} non-month columns ignored")

    return long[["state", "month", "vehicle_category", "fuel", "count",
                 "source_id", "verified"]]


def map_fuel(raw: str) -> tuple[str, str]:
    """Return (fuel_class, is_ev_flag). fuel_class in {EV, COMPARATOR, OTHER, NOT_A_FUEL, UNCLASSIFIED}."""
    return classify_fuel(raw)


def map_category(raw: str) -> str:
    c = (raw or "").strip().upper()
    # The portal's Fuel x Month grid carries no category dimension. ALL is a real value here,
    # not a mapping failure, and must not be reported as unclassified residue.
    if c in {"ALL", "ALL CATEGORIES", "TOTAL"}:
        return "ALL"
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


def overlap_check(df: pd.DataFrame, found: str) -> list[dict]:
    """Flag state-month-category cells where two EV labels both report a count.

    ELECTRIC(BOV) and PURE EV may be additive, overlapping, or the same vehicles under two
    labels. Nothing published says which. Adding them silently could double the EV numerator,
    so the cell is flagged and the sum is recorded as potentially overstated. See QA-018.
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
            "date_found": found, "file": "clean",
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


def check_label_register(path: Path) -> tuple[int, list[str]]:
    """Compare the enumerated filter list against the declared map.

    The register is filled from the live VAHAN dropdown before an export. If it names a label
    the map does not know, the EV numerator is being decided by a guess, so the run stops.
    An empty register is not an error for the seed pipeline, which pulls no raw data.
    """
    if not path.exists():
        return 0, []
    reg = pd.read_csv(path)
    if "fuel_label" not in reg.columns or reg.empty:
        return 0, []
    seen = reg["fuel_label"].astype(str).str.strip().str.upper()
    missing = sorted(set(seen) - set(DECLARED_LABELS))
    return len(seen), missing


def normalise(path: Path) -> tuple[pd.DataFrame, list[dict]]:
    """Accept a raw export and return a normalised frame plus cleaning log entries.

    Two shapes are accepted: the long table this repository defines (state, month,
    vehicle_category, fuel, count), and the portal's own wide Fuel x Month grid, which is
    melted first. The wide form is the one the live report actually produces.
    """
    log: list[dict] = []
    found = log_date(path)
    wide = read_portal_matrix(path)
    if wide is not None:
        df = wide
        log.append({
            "date_found": found, "file": path.name,
            "issue": "portal grid (Fuel x Month) melted to long; portal Total row and column dropped",
            "rows": int(len(df)), "action": "portal Total excluded because it counts strong hybrids",
        })
        title = portal_title(path)
        if title:
            log.append({
                "date_found": found, "file": path.name,
                "issue": (f"report title: Type ({title['type']}), scope {title['scope']}, "
                          f"{title['years']}"),
                "rows": 0,
                "action": ("scope recorded, not adjusted; a Type filter is a subset of all "
                           "registrations"),
            })
    else:
        df = pd.read_csv(path)
    df.columns = [c.strip().lower().replace(" ", "_") for c in df.columns]

    required = {"state", "month", "vehicle_category", "fuel", "count"}
    missing = required - set(df.columns)
    if missing:
        raise ValueError(f"{path.name}: missing required columns {sorted(missing)}")

    # A month equal to the pull month is a partial month. The portal reports whatever has been
    # registered up to the moment of the pull, so the last month in a fresh export is a stub.
    _, access = state_from_filename(path)
    if access is not None:
        pull_month = f"{access.year}-{access.month:02d}"
        partial = df["month"].astype(str) == pull_month
        if partial.any():
            log.append({
                "date_found": found, "file": path.name,
                "issue": f"partial month {pull_month} dropped (pull taken {access.isoformat()})",
                "rows": int(partial.sum()), "action": "dropped, not extrapolated",
            })
            df = df[~partial].copy()

    df["state"] = df["state"].astype(str).str.strip()
    df["month"] = df["month"].astype(str).str.strip()

    bad_months = ~df["month"].str.match(MONTH_RE)
    if bad_months.any():
        log.append({
            "date_found": found, "file": path.name, "issue": "non YYYY-MM month",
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
            "date_found": found, "file": path.name,
            "issue": "unclassified category or fuel - RETAINED with flag",
            "rows": int(unclassified.sum()),
            "action": "kept; contributes to reported unclassified residue",
            "examples": "; ".join(sorted(df.loc[unclassified, "fuel"].unique())[:5]),
        })

    not_a_fuel = df["fuel_class"].eq("NOT_A_FUEL")
    if not_a_fuel.any():
        log.append({
            "date_found": found, "file": path.name,
            "issue": "NOT APPLICABLE fuel rows (trailers and similar) - RETAINED",
            "rows": int(not_a_fuel.sum()),
            "action": "kept with fuel_class NOT_A_FUEL; excluded from every EV and comparator total",
        })

    before = len(df)
    key = ["state", "month", "category_bucket", "fuel"]
    dup = df[df.duplicated(key, keep=False)]
    if not dup.empty:
        conflict = dup.groupby(key)["count"].nunique()
        conflict = conflict[conflict > 1]
        if len(conflict):
            raise ValueError(
                f"{len(conflict)} repeated keys carry different counts, first {conflict.index[0]}. "
                "A row repeated with two different numbers cannot be resolved by the cleaner."
            )
        df = df.drop_duplicates(subset=key)
        log.append({
            "date_found": found, "file": path.name, "issue": "exact duplicates",
            "rows": before - len(df), "action": "removed",
        })

    df["row_id"] = fingerprint(df)
    df["source_id"] = df.get("source_id", "UNASSIGNED")
    df["rto_coverage"] = df.get("rto_coverage", "")
    df["verified"] = df.get("verified", "FALSE")
    df["raw_file"] = path.name
    df["pull_date"] = access.isoformat() if access is not None else ""

    return df, log


def resolve_pulls(df: pd.DataFrame, logs: list[dict]) -> pd.DataFrame:
    """Keep one row per state-month-category-fuel, taking the most recent pull.

    A re-pull is expected and VAHAN revises backwards, so a later access date is the authority
    for the same key. Two files dated the same day that disagree cannot be ordered: that is what
    an EV-filtered export and an all-fuel export of one state look like if both are dropped in,
    and the cleaner has no basis for choosing between them. It stops instead of guessing.
    """
    key = ["state", "month", "category_bucket", "fuel"]
    if "pull_date" not in df.columns:
        return df
    dup = df[df.duplicated(key, keep=False)]
    if dup.empty:
        return df

    same_day = dup.groupby(key + ["pull_date"])["count"].nunique()
    same_day = same_day[same_day > 1]
    if len(same_day):
        files = sorted(dup["raw_file"].unique().tolist())
        raise ValueError(
            f"{len(same_day)} keys carry different counts in files dated the same day. "
            f"Files loaded: {', '.join(files)}. An EV-filtered export and an all-fuel export of "
            "the same state disagree on the shared fuel rows, so keep one of them for now."
        )

    before = len(df)
    df = (df.sort_values("pull_date", kind="stable")
            .drop_duplicates(subset=key, keep="last")
            .reset_index(drop=True))
    dropped = before - len(df)
    if dropped:
        dates = [p for p in df["pull_date"].astype(str).unique() if p]
        logs.append({
            "date_found": max(dates) if dates else date.today().isoformat(), "file": "clean",
            "issue": "duplicate key across files",
            "rows": dropped,
            "action": ("kept one row per key, preferring the newest access date; the earlier row is "
                       "still in data/raw"),
        })
    return df


def continuity_check(df: pd.DataFrame, found: str) -> list[dict]:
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
                "date_found": found, "file": "clean",
                "issue": f"month gap in {state}/{bucket}", "rows": len(gaps),
                "action": "reported, NOT interpolated", "examples": "; ".join(gaps[:5]),
            })
    return out


def main() -> int:
    CLEAN.mkdir(parents=True, exist_ok=True)

    n_registered, missing_labels = check_label_register(LABEL_REGISTER)
    if n_registered:
        print(f"[01_clean_vahan] fuel register: {n_registered} labels enumerated from the live filter")
    if missing_labels:
        print(f"[01_clean_vahan] FAIL: the live filter names labels the map does not cover:")
        for label in missing_labels:
            print(f"    {label}")
        print("  Add each one to scripts/fuel_map.py with a QA row before mapping it.")
        return 1

    raw_files = sorted(RAW.glob("vahan_*.csv"))
    if not raw_files:
        print(f"[01_clean_vahan] no raw files in {RAW}")
        print("  Expected: vahan_<state>_<YYYYMMDD>.csv")
        print("  Pipeline will fall back to data/seed/registrations_seed.csv in 02_metrics.py.")
        print("  The next step is the export itself: one state per file, X-Axis = Fuel,")
        print("  Y-Axis = Month Wise, Type and EV Type at All, from analytics.parivahan.gov.in.")
        return 0

    frames, logs, skipped = [], [], []
    for path in raw_files:
        try:
            df, log = normalise(path)
        except Exception as exc:  # noqa: BLE001 - report every bad file before stopping
            print(f"[01_clean_vahan] FAIL {path.name}: {exc}")
            skipped.append(path.name)
            continue
        frames.append(df)
        logs.extend(log)
        print(f"[01_clean_vahan] {path.name}: {len(df)} rows")

    if skipped:
        print(f"[01_clean_vahan] {len(skipped)} file(s) could not be read: {', '.join(skipped)}")
        print("  Nothing was written. A note built from the remaining files would describe a")
        print("  smaller set of states than the folder holds, which is the silent failure this")
        print("  pipeline exists to avoid. Fix the file, or move it out of data/raw and re-run.")
        return 1

    if not frames:
        print("[01_clean_vahan] nothing cleanable")
        return 1

    clean = pd.concat(frames, ignore_index=True)
    try:
        clean = resolve_pulls(clean, logs)
    except ValueError as exc:
        print(f"[01_clean_vahan] STOP: {exc}")
        return 1
    found = max(log_date(RAW / f) for f in clean["raw_file"].unique())
    logs.extend(continuity_check(clean, found))
    logs.extend(overlap_check(clean, found))

    out = CLEAN / "registrations.csv"
    clean.to_csv(out, index=False)
    pd.DataFrame(logs).to_csv(CLEAN / "cleaning_log.csv", index=False)

    labels = write_label_register(clean, CLEAN / "fuel_labels_observed.csv")
    unmapped = labels[~labels["in_declared_map"]]
    n_unclass = int((clean["category_bucket"] == "UNCLASSIFIED").sum() + (clean["fuel_class"] == "UNCLASSIFIED").sum())
    n_not_a_fuel = int((clean["fuel_class"] == "NOT_A_FUEL").sum())
    print(f"[01_clean_vahan] wrote {out} ({len(clean)} rows)")
    print(f"[01_clean_vahan] not-a-fuel rows (trailers and similar): {n_not_a_fuel}")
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
