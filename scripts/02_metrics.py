"""
02_metrics.py: clean registrations -> metrics.json + charts.

Every metric is written to data/metrics.json with the inputs it came from and a
`verified` flag. A metric whose inputs are not verified is still computed, but it
carries verified=false so that 04_build_note.py can refuse to print it unmarked.

Run:  python scripts/02_metrics.py
"""

from __future__ import annotations

import json
import math
import sys
from datetime import date
from pathlib import Path

import matplotlib
import pandas as pd

from fuel_map import EV_LABELS

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.ticker

ROOT = Path(__file__).resolve().parent.parent
CLEAN = ROOT / "data" / "clean" / "registrations.csv"
SEED_REG = ROOT / "data" / "seed" / "registrations_seed.csv"
SEED_CHG = ROOT / "data" / "seed" / "charging_seed.csv"
SEED_POL = ROOT / "data" / "seed" / "policy_seed.csv"
SEED_UPTAKE = ROOT / "data" / "seed" / "uptake_seed.csv"
CHARTS = ROOT / "charts"
DATA = ROOT / "data"

INK = "#1b1b1b"
MUTED = "#8a8a8a"
ACCENT = "#0b6e4f"
WARN = "#b3261e"

# Policy markers use effective dates read from the instruments themselves: S013 (Delhi, 1 July
# 2026), S016 (Maharashtra GR, 01.04.2025, read at QA-010) and S003 (Karnataka Government Order,
# 11 February 2025). A marker shows when an instrument took effect, not when an effect appeared,
# and the chart subtitle says so.
POLICY_EVENTS: list[tuple[str, str, str]] = [
    ("Delhi", "2026-07-01", "Delhi policy in force"),
    ("Maharashtra", "2025-04-01", "Maharashtra policy in force"),
    ("Karnataka", "2025-02-11", "Karnataka order"),
]

# Delhi's policy took effect on 1 July 2026 (S013). The year-to-date comparison mixes the months
# before and after that date, so the same calendar months are also split at it.
POLICY_WINDOW_SPLIT = 7


def load_registrations() -> tuple[pd.DataFrame, str]:
    if CLEAN.exists():
        return pd.read_csv(CLEAN), "data/clean/registrations.csv"
    return pd.read_csv(SEED_REG), "data/seed/registrations_seed.csv (SEED - not verified)"


def compute_policy_windows(shares: list[dict], months: list[str]) -> dict:
    """Same-calendar-month comparison split at the Delhi policy date.

    The newest month is left out of the second window because VAHAN revises it.
    """
    if not shares or not months:
        return {}
    final = str(max(months))
    year, last_month = int(final[:4]), int(final[5:7])
    end = last_month - 1
    if end < POLICY_WINDOW_SPLIT:
        return {}
    by = {(r["state"], r["month"]): r for r in shares}
    states = sorted({r["state"] for r in shares})
    spans = {"pre": (1, POLICY_WINDOW_SPLIT - 1), "post": (POLICY_WINDOW_SPLIT, end)}
    windows: dict[str, dict] = {}
    for name, (lo, hi) in spans.items():
        for state in states:
            def total(y: int, lo: int = lo, hi: int = hi, state: str = state):
                rows = [by.get((state, f"{y}-{m:02d}")) for m in range(lo, hi + 1)]
                if any(r is None for r in rows):
                    return None
                return (sum(r["numerator"] for r in rows), sum(r["denominator"] for r in rows))
            prev, cur = total(year - 1), total(year)
            if not prev or not cur or prev[0] <= 0 or prev[1] <= 0 or cur[1] <= 0:
                continue
            windows.setdefault(name, {})[state] = {
                "first_month": lo, "last_month": hi,
                "ev_prev": int(prev[0]), "ev_cur": int(cur[0]),
                "change_pct": round((cur[0] - prev[0]) / prev[0] * 100, 1),
                "share_prev": round(prev[0] / prev[1], 4),
                "share_cur": round(cur[0] / cur[1], 4),
            }
    return {"year": year, "prev_year": year - 1, "split_month": POLICY_WINDOW_SPLIT,
            "windows": windows}


def compute_metrics(df: pd.DataFrame, origin: str) -> dict:
    ev = df[df["fuel"].astype(str).str.upper().isin(sorted(EV_LABELS))]

    by_state_month = (
        ev.groupby(["state", "month"], as_index=False)["count"].sum().sort_values(["state", "month"])
    )
    by_state_month["mom_growth"] = by_state_month.groupby("state")["count"].pct_change()

    shares = []
    if "denominator_all_fuel" in df.columns:
        for (state, month), g in df.groupby(["state", "month"]):
            den = pd.to_numeric(g["denominator_all_fuel"], errors="coerce").dropna()
            num = pd.to_numeric(g.loc[g["fuel"].astype(str).str.upper().isin(sorted(EV_LABELS)), "count"], errors="coerce").sum()
            if len(den) and den.iloc[0] > 0:
                shares.append({
                    "state": state, "month": month,
                    "ev_share": round(float(num) / float(den.iloc[0]), 4),
                    "numerator": float(num), "denominator": float(den.iloc[0]),
                    "verified": bool(g["verified"].astype(str).str.upper().eq("TRUE").all()),
                })

    # The two battery-electric labels are not interchangeable across time. In this pull
    # ELECTRIC(BOV) declines while PURE EV rises, which is a change of label rather than a change
    # of market. A series built on either one alone would show a collapse or a boom that is an
    # artefact, so the year split is carried into the note.
    evx = ev.assign(year=ev["month"].astype(str).str[:4])
    by_fuel_year: dict[str, dict[str, int]] = {}
    for fuel, g in evx.groupby("fuel"):
        by_fuel_year[str(fuel)] = {
            str(y): int(v) for y, v in g.groupby("year")["count"].sum().items()
        }

    return {
        "source_of_registrations": origin,
        "months_covered": sorted(df["month"].astype(str).unique().tolist()),
        "states_covered": sorted(df["state"].astype(str).unique().tolist()),
        "verified_rows": int(df["verified"].astype(str).str.upper().eq("TRUE").sum()),
        "unverified_rows": int((~df["verified"].astype(str).str.upper().eq("TRUE")).sum()),
        "ev_share": shares,
        "monthly_series": by_state_month.round(4).to_dict(orient="records"),
        "ev_by_fuel_year": by_fuel_year,
        "policy_windows": compute_policy_windows(
            shares, sorted(df["month"].astype(str).unique().tolist())),
    }


def compute_charging() -> dict:
    chg = pd.read_csv(SEED_CHG)
    chg["verified"] = chg["verified"].astype(str).str.upper().eq("TRUE")
    rows = chg.to_dict(orient="records")
    units = sorted(chg["count_type"].unique().tolist())
    conflict = {
        "units_present": units,
        "note": (
            "Station counts and charger counts are different units and are never summed "
            "or plotted on one axis. See QA-004."
        ),
        "unreconciled_pairs": [],
    }
    ind = chg[chg["state"] == "India"]
    st = ind[ind["count_type"] == "public_charging_stations"].sort_values("as_of")
    if len(st) >= 2:
        a, b = st.iloc[0], st.iloc[-1]
        conflict["unreconciled_pairs"].append({
            "from": {"count": int(a["count"]), "as_of": str(a["as_of"])},
            "to": {"count": int(b["count"]), "as_of": str(b["as_of"])},
            "delta": int(b["count"] - a["count"]),
            "days": None,
            "why_unresolved": "Same unit, seven months apart. The July reply attributes its figure to the BHEL portal and the December reply names no source, so the pair is not a like-for-like series.",
        })
    return {"rows": rows, "conflict": conflict}


def compute_policy() -> dict:
    pol = pd.read_csv(SEED_POL)
    matrix = (
        pol.groupby(["state", "incentive_type"]).size().unstack(fill_value=0).astype(int)
    )
    return {
        "states": sorted(pol["state"].unique().tolist()),
        "status_counts": pol["status"].value_counts().to_dict(),
        "instrument_matrix": matrix.to_dict(orient="index"),
        "n_rows": int(len(pol)),
        "draft_rows": int(pol["status"].eq("draft").sum()),
    }


def compute_uptake() -> dict:
    """Incentive applications by segment. Reported figures, not a primary count."""
    up = pd.read_csv(SEED_UPTAKE)
    up["verified"] = up["verified"].astype(str).str.upper().eq("TRUE")
    return {
        "as_of": str(up["as_of"].iloc[0]) if len(up) else "unknown",
        "rows": up.to_dict(orient="records"),
        "verified_rows": int(up["verified"].sum()),
        "unverified_rows": int((~up["verified"]).sum()),
        "source_id": str(up["source_id"].iloc[0]) if len(up) else "UNASSIGNED",
    }


# --- charts -----------------------------------------------------------------

def style(ax, title: str, subtitle: str | None = None) -> None:
    ax.set_title(title, loc="left", fontsize=13, color=INK, fontweight="bold", pad=36)
    if subtitle:
        ax.text(0, 1.015, subtitle, transform=ax.transAxes, fontsize=9, color=MUTED,
                va="bottom", ha="left")
    for side in ("top", "right"):
        ax.spines[side].set_visible(False)
    for side in ("left", "bottom"):
        ax.spines[side].set_color("#d0d0d0")
    ax.tick_params(colors=MUTED, labelsize=9)
    ax.grid(axis="y", color="#ececec", linewidth=0.8)
    ax.set_axisbelow(True)


STATE_DISPLAY = {"DL": "Delhi", "KA": "Karnataka", "MH": "Maharashtra"}


def display_state(state: str) -> str:
    """Readable label for a state, including a multi-state aggregate like DL+KA+MH."""
    if "+" not in str(state):
        return str(state)
    parts = [STATE_DISPLAY.get(p.strip().upper(), p.strip()) for p in str(state).split("+")]
    if len(parts) == 1:
        return parts[0]
    return ", ".join(parts[:-1]) + " and " + parts[-1] + " combined"


def chart_timeline(df: pd.DataFrame) -> Path:
    ev = df[df["fuel"].astype(str).str.upper().isin(sorted(EV_LABELS))].copy()
    ev["verified"] = ev["verified"].astype(str).str.upper().eq("TRUE")
    s = (ev.groupby(["state", "month"], as_index=False)
           .agg(count=("count", "sum"), verified=("verified", "all"))
           .sort_values(["state", "month"]))

    months = sorted(s["month"].unique().tolist())
    idx = {m: i for i, m in enumerate(months)}
    states = sorted(s["state"].unique().tolist())
    palette = [ACCENT, "#1f4e79", "#8a5a00", "#6b3fa0"]

    fig, ax = plt.subplots(figsize=(10, 5.2), dpi=200)
    has_markers = any(ev_state in states for ev_state, _, _ in POLICY_EVENTS)
    title = "Monthly electric vehicle registrations"
    if has_markers:
        title += ", with policy dates"
        subtitle = ("Policy markers are the dates an instrument took effect, not the date an "
                    "effect was observed")
    else:
        subtitle = ("Policy dates omitted: a movement after a date is not evidence that the "
                    "instrument caused it")
    style(ax, title, subtitle)

    ymax = float(s["count"].max()) if len(s) else 1.0

    for i, state in enumerate(states):
        g = s[s["state"] == state]
        xs = [idx[m] for m in g["month"]]
        ys = g["count"].tolist()
        colour = palette[i % len(palette)]
        ax.plot(xs, ys, linewidth=2, color=colour, label=display_state(state), zorder=2)
        for x, y, v in zip(xs, ys, g["verified"], strict=False):
            if v:
                ax.plot(x, y, "o", markersize=6, color=colour, zorder=3)
            else:
                ax.plot(x, y, "o", markersize=6, markerfacecolor="white",
                        markeredgecolor=colour, markeredgewidth=1.6, zorder=3)

        # A policy date belongs to one state. Drawing every marker on every line attributes a
        # Delhi instrument to Karnataka, which is the kind of unearned causal hint this
        # repository exists to avoid. A combined series matches no single state, so it gets none.
        gmax = float(g["count"].max()) if len(g) else 1.0
        for ev_state, d, label in POLICY_EVENTS:
            if ev_state != state:
                continue
            month = d[:7]
            if month not in idx:
                continue
            x = idx[month]
            ax.axvline(x, color=colour, linestyle=":", linewidth=1, alpha=0.7, zorder=1)
            left = x < len(months) - 1
            ax.text(x + (0.08 if left else -0.08), gmax * 1.12, label, fontsize=7.5,
                    color=colour, ha="left" if left else "right", va="top")

    step = 3 if len(months) > 18 else 1
    ticks = list(range(0, len(months), step))
    ax.set_xticks(ticks, [months[i] for i in ticks], rotation=45, ha="right")
    ax.set_xlim(-0.7, len(months) - 0.3)
    ax.set_ylim(0, ymax * 1.30)
    ax.yaxis.set_major_formatter(plt.FuncFormatter(lambda v, _: f"{int(v):,}"))
    ax.set_ylabel("Registrations", color=MUTED, fontsize=9)
    ax.legend(frameon=False, fontsize=9, loc="upper left")

    n_unver = int((~s["verified"]).sum())
    n_total = int(len(s))
    unit = "monthly points" if any("+" in str(x) for x in states) else "state-month points"
    caption = f"Source: VAHAN. {n_total} {unit}."
    if n_unver:
        caption += (f" {n_unver} of {n_total} are not verified against a primary pull and are "
                    "shown as open markers.")
    fig.text(0.01, 0.005, caption, fontsize=7, color=MUTED)
    fig.tight_layout()
    out = CHARTS / "chart1_registrations.png"
    fig.savefig(out, bbox_inches="tight")
    plt.close(fig)
    return out


def chart_instruments(policy: dict) -> Path:
    m = pd.DataFrame(policy["instrument_matrix"]).T.fillna(0).astype(int)
    m = m.reindex(["Delhi", "Maharashtra", "Karnataka"]).dropna(how="all")
    order = ["purchase", "scrapping", "road_tax", "mandate", "target", "charging", "manufacturing", "eligibility"]
    cols = [c for c in order if c in m.columns]
    if not cols:
        cols = list(m.columns)
    m = m[cols]

    fig, ax = plt.subplots(figsize=(9.5, 3.8), dpi=200)
    style(ax, "Three states, three different instruments",
          "Number of policy rows by instrument type. Count of measures, not of rupees.")
    ax.imshow(m.values, cmap="Greens", aspect="auto", vmin=0, vmax=max(1, m.values.max()))
    ax.set_xticks(range(len(cols)), [c.replace("_", " ") for c in cols], rotation=0)
    ax.set_yticks(range(len(m.index)), m.index)
    ax.grid(False)
    for i in range(m.shape[0]):
        for j in range(m.shape[1]):
            v = m.values[i, j]
            ax.text(j, i, str(v) if v else "-", ha="center", va="center",
                    color="white" if v > m.values.max() * 0.55 else INK, fontsize=10)
    fig.text(0.01, 0.01, "Source: policy documents, see data/seed/policy_seed.csv and sources.csv", fontsize=7, color=MUTED)
    fig.tight_layout()
    out = CHARTS / "chart2_policy_instruments.png"
    fig.savefig(out, bbox_inches="tight")
    plt.close(fig)
    return out


def chart_charging(charging: dict) -> Path:
    df = pd.DataFrame(charging["rows"])
    ind = df[df["state"] == "India"].copy()

    ORDER = [
        ("public_charging_stations", "2025-03-31"),
        ("public_charging_stations", "2025-12-16"),
        ("public_charging_stations", "2026-07-29"),
        ("public_charging_stations_with_car_fast_charger", "2026-07-21"),
        ("ev_chargers", "2026-08-07"),
    ]
    rows = []
    for count_type, as_of in ORDER:
        hit = ind[(ind["count_type"] == count_type) & (ind["as_of"].astype(str) == as_of)]
        if len(hit):
            rows.append(hit.iloc[0])

    SHORT = {
        "public_charging_stations": "stations",
        "public_charging_stations_with_car_fast_charger": "stations,\ncar fast charger",
        "ev_chargers": "EV\nchargers",
    }
    COLOUR = {
        "public_charging_stations": ACCENT,
        "public_charging_stations_with_car_fast_charger": "#c98a00",
        "ev_chargers": MUTED,
    }

    fig, ax = plt.subplots(figsize=(9.5, 4.8), dpi=200)
    style(ax, "India's public charging count does not reconcile",
          "Green bars are station counts. Yellow is a station subset. Grey counts chargers.")

    labels, values, colours = [], [], []
    for r in rows:
        labels.append(f"{str(r['as_of'])[:7]}\n{SHORT.get(r['count_type'], r['count_type'])}")
        values.append(int(r["count"]))
        colours.append(COLOUR.get(r["count_type"], MUTED))

    bars = ax.bar(range(len(values)), values, color=colours, width=0.5)
    ax.set_xticks(range(len(labels)), labels, fontsize=8.5)
    ax.bar_label(bars, fmt="{:,.0f}", fontsize=10, color=INK, padding=4, fontweight="bold")
    ax.set_ylim(0, max(values) * 1.32)
    ax.set_yticks([])
    ax.grid(False)
    ax.spines["left"].set_visible(False)

    # The unreconciled pair is the December and July station bars, same unit.
    d0 = date.fromisoformat(str(rows[1]["as_of"])[:10])
    d1 = date.fromisoformat(str(rows[2]["as_of"])[:10])
    gap = (d1.year - d0.year) * 12 + (d1.month - d0.month)
    delta = values[2] - values[1]
    y_arrow = max(values) * 1.16
    ax.annotate("", xy=(2, y_arrow), xytext=(1, y_arrow),
                arrowprops=dict(arrowstyle="<->", color=WARN, linewidth=1.2))
    ax.text(1.5, y_arrow + max(values) * 0.03,
            f"+{delta:,} stations in {gap} months,\nlater reply cites the BHEL portal",
            ha="center", va="bottom", fontsize=8.5, color=WARN)
    fig.text(0.01, 0.01,
             "Source: Lok Sabha replies of 16 Dec 2025, 21 Jul 2026 and 11 Aug 2026; Rajya Sabha reply of 7 Aug 2026; BEE Annual Report 2024-25. See QA-004.",
             fontsize=7, color=MUTED)
    fig.tight_layout()
    out = CHARTS / "chart3_charging_count.png"
    fig.savefig(out, bbox_inches="tight")
    plt.close(fig)
    return out


def chart_uptake(uptake: dict) -> Path:
    df = pd.DataFrame(uptake["rows"])
    df = df[df["incentive_type"] == "purchase"].copy()
    if df.empty:
        raise ValueError("no purchase-incentive uptake rows to plot")

    LABEL = {"2W": "Two-wheelers", "3W_passenger": "Three-wheelers", "4W_goods": "Goods (N1)"}
    order = ["2W", "3W_passenger", "4W_goods"]
    df["order"] = df["segment"].map({s: i for i, s in enumerate(order)})
    df = df.sort_values("order")

    labels = [LABEL.get(s, s) for s in df["segment"]]
    values = [int(v) for v in df["applications"]]
    colours = [ACCENT if s == "2W" else WARN if v == 0 else "#1f4e79"
               for s, v in zip(df["segment"], values, strict=False)]

    fig, ax = plt.subplots(figsize=(9.5, 4.2), dpi=200)
    style(ax, "Delhi's three-wheeler incentive has had no applicants",
          f"Purchase-incentive applications by segment, as of {uptake['as_of']}")
    ax.grid(axis="x", color="#ececec", linewidth=0.8)
    ax.grid(axis="y", visible=False)
    bars = ax.barh(range(len(values)), values, color=colours, height=0.5)
    ax.set_yticks(range(len(labels)), labels)
    ax.invert_yaxis()
    ax.set_xlabel("Applications", color=MUTED, fontsize=9)
    ax.set_xlim(0, max(values) * 1.22 if max(values) else 1)
    ax.xaxis.set_major_formatter(matplotlib.ticker.StrMethodFormatter("{x:,.0f}"))

    for i, (_bar, v) in enumerate(zip(bars, values, strict=False)):
        ax.text(v + max(values) * 0.012, i, f"{v:,}", va="center", fontsize=11,
                color=WARN if v == 0 else INK, fontweight="bold")
    if 0 in values:
        zero_i = values.index(0)
        ax.text(max(values) * 0.09, zero_i,
                "Rs 50,000 on offer, deadline 1 Jan 2027",
                va="center", fontsize=8.5, color=WARN)

    fig.text(0.01, 0.01,
             f"Source: {uptake['source_id']}, reporting Transport Department figures. "
             "The underlying dashboard has not been located, so these are unverified. See QA-014.",
             fontsize=7, color=MUTED)
    fig.tight_layout()
    out = CHARTS / "chart4_incentive_uptake.png"
    fig.savefig(out, bbox_inches="tight")
    plt.close(fig)
    return out


def json_safe(obj):
    """Replace NaN and infinity with null so the file is valid JSON.

    pandas turns missing values into float NaN, and json.dumps writes that as the bare token
    NaN, which strict JSON parsers reject. A missing as-of date is a null, not a number.
    """
    if isinstance(obj, dict):
        return {k: json_safe(v) for k, v in obj.items()}
    if isinstance(obj, list):
        return [json_safe(v) for v in obj]
    if isinstance(obj, float) and (math.isnan(obj) or math.isinf(obj)):
        return None
    return obj


def main() -> int:
    CHARTS.mkdir(parents=True, exist_ok=True)
    df, origin = load_registrations()
    metrics = {
        "registrations": compute_metrics(df, origin),
        "charging": compute_charging(),
        "policy": compute_policy(),
        "uptake": compute_uptake(),
    }
    metrics["charts"] = [
        str(chart_timeline(df).relative_to(ROOT)).replace("\\", "/"),
        str(chart_instruments(metrics["policy"]).relative_to(ROOT)).replace("\\", "/"),
        str(chart_charging(metrics["charging"]).relative_to(ROOT)).replace("\\", "/"),
        str(chart_uptake(metrics["uptake"]).relative_to(ROOT)).replace("\\", "/"),
    ]
    (DATA / "metrics.json").write_text(
        json.dumps(json_safe(metrics), indent=2, allow_nan=False),
        encoding="utf-8",
        newline="\n",
    )

    reg = metrics["registrations"]
    print(f"[02_metrics] registrations from {origin}")
    print(
        "[02_metrics] states={} months={} verified_rows={} unverified_rows={}".format(
            reg["states_covered"], len(reg["months_covered"]),
            reg["verified_rows"], reg["unverified_rows"],
        )
    )
    print(f"[02_metrics] policy rows={metrics['policy']['n_rows']} draft={metrics['policy']['draft_rows']}")
    print(f"[02_metrics] wrote data/metrics.json and {len(metrics['charts'])} charts")
    return 0


if __name__ == "__main__":
    sys.exit(main())
