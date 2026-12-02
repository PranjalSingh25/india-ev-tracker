# Changelog

All notable changes to the tracker. Format follows Keep a Changelog.
Every data refresh gets an entry here even when nothing else changes, because the commit history is
the evidence that the tracker is maintained.

## [0.6.2]: 2026-12-02

### Fixed
- **The fuel map was built from memory and was wrong.** Enumerating the live VAHAN filter returned
  34 labels. Eight in the map did not exist (`ELECTRIC`, `HYBRID`, `PLUG-IN HYBRID`,
  `STRONG HYBRID`, `MILD HYBRID`, `FUEL CELL`, `CNG`, `LPG`) and 22 real labels were missing. The
  phantom labels were harmless. The missing ones were not: two hybrid labels and `NOT APPLICABLE`
  would have been reported as unclassified residue, which inflates the residue figure with trailers
  and hides real hybrids. See QA-016.
- The map now lives in `scripts/fuel_map.py` and is imported by both `01_clean_vahan.py` and
  `02_metrics.py`, which had already drifted apart. `02_metrics.py` was still counting a fuel called
  `ELECTRIC` that the filter has never offered.
- `NOT APPLICABLE` has its own class, reported as a count rather than as residue.
- `definitions.md` section 3 said `E-RICKSHAW WITH CART (G)` maps to passenger three-wheelers while
  the prose below it and the script both map it to goods. The table now says goods.
- **Column shift in `policy_seed.csv`.** Five Maharashtra and Karnataka rows carried the source id in
  `page_or_clause` and a prose note in `source_id`, so those five had no usable citation at all. All
  23 rows now carry a source id that resolves in `sources.csv`, and the five notes sit in `note`. The
  honest count of clause-cited rows is 13, all Delhi, not the 18 the file implied.
- QA-010 extended: the matrix records a Maharashtra effective date of 1 April 2025 against a GR
  dated 23 May 2025, which would make the policy retrospective. The GR has not been read.

### Added
- `data/raw/fuel_filter_labels.csv` populated: 34 labels, enumerated from the live filter on
  2 December 2026, each with its class and a note.
- A build gate. `01_clean_vahan.py` stops if the register names a label the map does not cover, and
  prints the label. Tested against a synthetic two-row register.
- `data/raw/README.md` now documents the pull: which source, why it is manual, and the per-state
  filter settings. The portal requires a solved CAPTCHA before the report renders, so the export is
  a browser step, not a scripted one.

### Changed
- The note reports "data and mapping issues" rather than "data conflicts", which is what the log
  now contains. 16 logged, 7 open.
- `definitions.md` section 2 rewritten against the verified 34 labels, replacing the assumed list.
- **The deck is now `deck/EV_Deck_Consulting_v1.pptx`**, nine slides with three native charts and
  speaker notes. The Marp markdown deck was retired; it remains in git history. Version references,
  the issue count and the log label inside the PowerPoint were corrected to match this release.
- `deck/README.md` now maps each slide to the clause or file behind it, and names the one remaining
  citation gap: five publications on slides 5 and 6 are not in `sources.csv`.
- `data/raw/README.md` states the five columns a VAHAN export must carry and how the portal's own
  headers map onto them, so the manual pull step has a defined output rather than a hoped-for one.

## [0.6.1]: 2026-12-01

### Fixed
- The note reads every figure from `data/` at build time. The four national charger counts, the
  Delhi incentive amounts, the mandate dates and the registration months were typed into
  `04_build_note.py`; they now come from `charging_seed.csv`, `policy_seed.csv` and `metrics.json`.
- Corrected three arithmetic errors: the three-wheeler deadline is five weeks from the uptake date,
  not thirteen months; the August reference is five months from the deadline, not fourteen; and
  only one registration month (July 2026) falls after the policy took effect, not four.
- The note and the repository no longer say every policy row carries a clause reference. Five of
  23 rows have none.

### Changed
- **Source register.** S005 and S012 pointed at the same ThatsmyEV article. They are merged into
  S005, labelled as secondary and dated to the article (13 September 2026). Rows in
  `charging_seed.csv` that cited S012 now cite S005.
- Subtitle version corrected from 0.5 to 0.6, then to 0.6.1.
- `data/seed/README.md` no longer says the Karnataka rows are verified against a PDF that was never
  retrieved.

### Added
- `LICENSE` (MIT) and `requirements.txt`.
- QA-015: state-level and battery-swapping counts cite S005, but that page reports national totals
  only.
- README entry point linking the note, deck, QA log and source register.

## [0.6.0]: 2026-11-30

### Added
- **Delhi gazette notification (S013)**, F.No. JC/EV/TPT/2026/02/281, Cabinet Decision 3349 of
  29 June 2026, notified 30 June, effective 1 July 2026. Closes QA-001 and QA-006.
- `data/seed/uptake_seed.csv`: six incentive-application rows by segment and instrument, as of
  26 November 2026 (S015).
- `charts/chart4_incentive_uptake.png`: purchase applications by segment.
- **Fuel-label enumeration.** `data/raw/fuel_filter_labels.csv` is filled from the live VAHAN
  dropdown before any export. `01_clean_vahan.py` writes the labels that actually appeared to
  `data/clean/fuel_labels_observed.csv`, prints unmapped labels, and logs any cell where
  `ELECTRIC(BOV)` and `PURE EV` both report a count.
- `run_all.py`, which runs the four steps in order and stops at the first failure.

### Changed
- **Finding 2 rewritten.** It previously rested on the draft text. It now rests on the notified
  clauses and on uptake: 12,584 e-2W purchase claims against zero e-3W claims five months after
  a Rs 50,000 incentive opened.
- Delhi's school bus row reclassified from `mandate` to `target`. A fleet target is not a
  registration mandate, and counting it as one overstated Delhi's mandates by one.
- All 23 policy rows now carry `status = active`. The draft (S001) is retained for clause-level
  comparison and is no longer cited for any live figure.
- Note and deck prose edited to remove rhetorical framing; no figure changed in the edit.

### Known
- The uptake counts come from a news report, not the Transport Department dashboard. They are
  marked `verified = FALSE` and printed with an `[UNVERIFIED]` marker.
- S013 is bilingual with English clauses interleaved. Two extractions of the same clause can differ
  in wording without differing in meaning; quote the clause number, not the sentence.

## [0.5.0]: 2026-11-30

### Added
- Repository scaffold, definitions fixed **before** data collection (`definitions.md`).
- `sources.csv`: 12 sources, primary-first, each with publisher, document date and access date.
- `qa_log.csv`: 12 seeded conflicts, 6 open. Includes the charger counting-definition problem
  (QA-004), the Delhi draft-versus-notified problem (QA-001), and the three-wheeler mandate that
  secondary coverage omits (QA-006).
- Policy matrix for three states, 21 measures, every row traced to a clause in a primary document.
- `scripts/01_clean_vahan.py`: flags unknown fuel and category rather than dropping; checks month
  continuity; writes a cleaning log.
- `scripts/02_metrics.py`: EV share, monthly growth, EVs per 1,000, charging ratios; three charts.
- `scripts/03_tco.py`: five-year TCO for e-3W vs CNG 3W, three policy scenarios, break-even daily
  kilometres by bisection, three sensitivity tests.
- `scripts/04_build_note.py`: generates the note from data and **fails the build** if a
  placeholder is unfilled, a cited source is missing, or an unverified figure is printed without a
  marker.
- `note/EV_Note_v1.md`: generated one-pager.
- `deck/deck_v1.md`: eight slides, Marp markdown.
- `docs/ecosystem_map.md`: ZET, battery circularity, bus electrification and state TA, mapped to
  the three states with the data gap named for each.

### Changed
- Government artifact (RTI request / public comment) **removed from scope**. Response times are not
  controllable and a filed-but-unanswered request is a weak artefact. Replaced by the deck, which
  is inside the author's control and directly matches the "present quantitative information in a
  clear, visual format" requirement.

### Known
- Registration series is seeded with four Delhi months, three of them unverified. The note says so.
- Charging tab carries 11 observations across 4 counting units. Only 1 is verified.
- Karnataka policy PDF could not be fetched through the proxy on 2026-11-30; figures taken from the
  Invest Karnataka press note (S004) pending a successful pull of S003.

## [Unreleased]: v1.0

- VAHAN pull, 3 states × 24 months (Nov 2024 to Oct 2026), with RTO coverage per pull.
- Reconcile against the Delhi April to July 2026 benchmarks; log every gap.
- Charging and bus tabs filled from Parliament replies.
- Charger field check, 20 sites across 4 Delhi zones.
- 3 to 5 stakeholder interviews.
