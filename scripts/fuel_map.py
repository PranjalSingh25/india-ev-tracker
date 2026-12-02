"""
fuel_map.py: the canonical VAHAN fuel-label map, shared by the cleaning and metrics steps.

Enumerated from the live filter on analytics.parivahan.gov.in on 2026-12-02. The filter
offers 34 labels. The register of what was seen is data/raw/fuel_filter_labels.csv, and
01_clean_vahan.py refuses to run if this map does not cover every label in that register.

Rules:
  * A label is added here only if it appeared in the live filter on the day of the pull.
  * Anything not in this map is UNCLASSIFIED and is retained, reported and flagged.
  * EV is BEV only. Plug-in hybrid and strong hybrid are OTHER, never EV.

The five classes:
  EV            battery electric, counted as the numerator
  COMPARATOR    petrol, diesel, gas; the fossil reference series
  OTHER         electric-adjacent or alternative fuel, excluded from both
  NOT_A_FUEL    recorded by VAHAN as not applicable, usually trailers
  UNCLASSIFIED  not in this map
"""

from __future__ import annotations

# --- battery electric ---------------------------------------------------------

EV_LABELS = {
    "ELECTRIC(BOV)",
    "PURE EV",
}

# Both report for the same state-month-category in some pulls. They may be additive,
# overlapping, or the same vehicles under two labels, and nothing published says which.
# Summing them silently could double the numerator, so the cell is flagged instead.
OVERLAP_PRONE_EV_LABELS = {"ELECTRIC(BOV)", "PURE EV"}

# --- fossil reference ---------------------------------------------------------

COMPARATOR_LABELS = {
    "CNG ONLY",
    "DIESEL",
    "DUAL DIESEL/BIO CNG",
    "DUAL DIESEL/CNG",
    "DUAL DIESEL/LNG",
    "LPG ONLY",
    "PETROL",
    "PETROL(E20)",
    "PETROL(E20)/CNG",
    "PETROL(E20)/LPG",
    "PETROL/CNG",
    "PETROL/LPG",
}

# --- electric-adjacent and alternative, excluded from both --------------------

OTHER_LABELS = {
    "BIO-CNG/BIO-GAS",
    "DI-METHYL ETHER",
    "DIESEL/HYBRID",
    "ETHANOL(E100)",
    "FLEX-FUEL(BIO-DIESEL)",
    "FLEX-FUEL(ETHANOL)",
    "FUEL CELL HYDROGEN",
    "HCNG",
    "HYDROGEN(ICE)",
    "LNG",
    "METHANOL",
    "PETROL(E20)/HYBRID",
    "PETROL(E20)/HYBRID/CNG",
    "PETROL/HYBRID",
    "PETROL/HYBRID/CNG",
    "PETROL/METHANOL",
    "PLUG-IN HYBRID EV",
    "SOLAR",
    "STRONG HYBRID EV",
}

# --- recorded as no fuel ------------------------------------------------------

NOT_A_FUEL_LABELS = {
    "NOT APPLICABLE",
}

DECLARED_LABELS: dict[str, str] = {
    **{k: "EV" for k in EV_LABELS},
    **{k: "COMPARATOR" for k in COMPARATOR_LABELS},
    **{k: "OTHER" for k in OTHER_LABELS},
    **{k: "NOT_A_FUEL" for k in NOT_A_FUEL_LABELS},
}


def classify(raw: object) -> tuple[str, str]:
    """Return (fuel_class, is_ev_flag) for a raw VAHAN fuel label."""
    f = str(raw or "").strip().upper()
    if f in EV_LABELS:
        return "EV", "TRUE"
    if f in COMPARATOR_LABELS:
        return "COMPARATOR", "FALSE"
    if f in OTHER_LABELS:
        return "OTHER", "FALSE"
    if f in NOT_A_FUEL_LABELS:
        return "NOT_A_FUEL", "FALSE"
    return "UNCLASSIFIED", "UNKNOWN"
