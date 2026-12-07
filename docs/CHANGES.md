# Detailed change record

This file is the engineering record for the changes that took the tracker from v0.7.2 to v0.8.6.
`CHANGELOG.md` holds the short, dated entries. This file holds the detail that would otherwise sit
in commit messages and chat: what was pulled, what the parser does, which figures moved, and what
was checked before the changes were pushed.

It covers seven releases.

| Release | Date | Main change |
|---|---|---|
| v0.8.0 | 2026-12-04 | Three single-state all-fuel VAHAN pulls, a real per-state EV share, and the parser work that made them load |
| v0.8.1 | 2026-12-05 | The Maharashtra Government Resolution retrieved and read, closing the last unread instrument in the policy matrix |
| v0.8.2 | 2026-12-05 | The Parliament replies behind the charging counts retrieved and read, with the state rows corrected and two QA issues closed |
| v0.8.3 | 2026-12-06 | The state battery-swapping counts traced, QA-015 closed and QA-019 opened, and a test suite with CI added |
| v0.8.4 | 2026-12-07 | The two battery-electric labels reported as one category, with the decision stated in the note and definitions |
| v0.8.5 | 2026-12-07 | A BEE annual report adds an earlier station count, the Delhi gazette settles the e-auto clause, and the eDistrict check leaves QA-014 and QA-019 as upgrades |
| v0.8.6 | 2026-12-07 | A documentation release that records what the nine releases since the deck build changed, slide by slide |

The deck did not change. It stays at v0.6.2 by the author's decision.

---

## v0.8.6: the deck, and what moved after it

The deck was built at v0.6.2 on 2 December 2026 and has not been touched since. Nine releases landed
after it, which left the repository with its history in two places, the changelog and this file.
Neither is organised by slide, so a reader who opened the deck had no way to tell which of its
numbers still held.

`deck/CHANGES-SINCE-DECK.md` closes that gap. It has a row per release, a summary of the
registration, policy, charging and uptake changes, the movement in the QA log from 16 issues to 19,
and a status row for each of the nine slides. The slide rows separate the ones that hold from the
ones a rebuild would change.

No data changed. The deck file is byte-identical, and `test_deck_is_unchanged` still enforces that.

---

## v0.8.5: an earlier station count, and two checks that did not close

### The BEE annual report

The Bureau of Energy Efficiency Annual Report 2024-25, in its e-mobility section, states that 26,367
public EV charging stations were installed as on 31 March 2025. The report is a scanned PDF, so the
figure was read from page 54 as an image, because the page carries no text layer.

It is a third national station count, earlier than both Parliament replies. The December 2025 reply
gives 29,151 and the July 2026 reply gives 52,718. A PIB release of August 2025 gives 29,277. The
figures come from different sources and none of them defines a station the same way, so the note
adds the earlier count and keeps the no-growth-rate rule.

### The Delhi gazette

The notified Delhi policy was already cited as S013 but had not been stored. It is now in
`data/raw/`, and reading it settled a clause-reference disagreement: the e-auto purchase incentive
sits in clause 4.3.1, while 4.3 is the section heading. `policy_seed.csv` and the TCO input note now
agree on 4.3.1.

### The eDistrict portal

The portal at edistrict.delhi.gov.in publishes portal-wide statistics: departments onboarded,
services onboarded, registered users, applications received, certificates downloaded and users
online. On 7 December 2026 the page reported 13,797,404 applications across 455 services. It does
not break applications down by service, segment or stage on the public page, so it cannot replace
the news report behind the incentive-uptake table. QA-014 stays open.

### The two annual reports

The BEE Annual Report 2024-25 and the Ministry of Power Annual Report 2025-26 were checked for a
state-wise battery swapping table. Neither carries one. The BEE report mentions the swapping
guidelines of 10 January 2025 without a count. QA-019 therefore keeps the 1 July 2025 observation
and stays open.

No RTI is planned. QA-014, QA-018 and QA-019 are listed as upgrades in the README.

---

## v0.8.4: one battery-electric category

VAHAN's fuel list carries `ELECTRIC(BOV)` and `PURE EV` as separate labels. Both appear in the same
months and the same vehicle classes, and their counts move in opposite directions across the series.
Splitting the electric total by label would therefore produce a collapse and a boom that may describe
a change in labelling, with the fleet unchanged.

The tracker keeps both labels in one battery-electric series and says so. The note names the two
labels, reports the combined figure, and states that a split would mislead. `definitions.md` carries
the same decision. QA-018 remains open because nothing published establishes whether the labels are
additive. The combined series is the defensible number, and the flag stays visible in
`data/clean/cleaning_log.csv`.

No figure moved. The release changes how an existing figure is explained.

---

## v0.8.3: the swapping reply, and tests that hold the line

### The last untraced rows

QA-015 had been narrowed at v0.8.2 to the three state battery-swapping counts. A search of the
Ministry of Power replies found them in the annexure to Lok Sabha Unstarred Question 808, answered
24 July 2025. The annexure gives 2,611 stations nationally as on 1 July 2025, with Delhi 878,
Karnataka 347 and Maharashtra 24. The table lists 15 states and leaves the rest blank.

A second reply, Unstarred Question 669 of 6 February 2025, carries the same 2,611 total and the same
state values, dated as on 27 January 2025. The two replies are five months apart and the counts did
not move at all. That is possible for a small and slow-moving network, and it is also what a stale
table looks like when it is carried between answers. Neither reply explains it, so the tracker keeps
both and opens QA-019 rather than choosing one explanation.

The 1 July reply is the observation. The February reply is evidence, not a second data point, and no
growth rate is computed between them.

### Why swapping stays separate

A battery-swapping station is not a charging station and not a charger. The v0.8.2 note already said
this in the unit table. The seed now carries four state swapping rows and one national row, all with
`count_type = battery_swapping_stations`, and the chart does not plot them. The national 1,139
swapping station chargers in the 11 August reply remain a charger figure and are not added to the
2,611.

### Testing, CI and hygiene

The repository had a 22-check audit script outside the repository. It was useful but invisible to a
reader and easy to let drift. It is replaced by a pytest suite that lives with the code:

| Module | Focus |
|---|---|
| `test_sources.py` | Register schema, unique IDs, ISO dates, type vocabulary, manifest resolution |
| `test_seed_data.py` | Charging, policy and uptake schemas, unit vocabulary, dated snapshots, QA log shape |
| `test_metrics.py` | Series length, EV share arithmetic, chart files, unreconciled pairs within one unit |
| `test_note.py` | No placeholders or dashes, sources resolve, open and closed issues are separated, versions agree |
| `test_hygiene.py` | Links, UTF-8, line endings, manifest coverage, dependency pins, workflow wiring |
| `test_functions.py` | Fuel map completeness, class disjointness, Indian digit grouping, charging lookups |

The suite reads committed files and makes no network calls. A failure points at the repository, not
at a slow rebuild.

`check.py` runs the same three gates as CI: ruff, `run_all.py`, and pytest. `--sync` adds a
`git diff --exit-code` check over the generated note, metrics, TCO and clean data. Charts are left
out because PNG bytes can differ across platforms while the data behind them is unchanged.

`requirements.txt` now pins pandas, numpy and matplotlib to the versions used for the committed
outputs. Without that, the CI sync check would fail whenever a runner resolved a newer release.
Python itself is pinned to 3.11 and 3.12 in the workflow matrix.

The pipeline writers now request LF explicitly, so a Windows run and a Linux run produce the same
bytes. Before this, Windows writes carried CRLF while the repository stored LF, which made every
local sync check noisy.

The text rules are now enforced rather than remembered: `.gitattributes` normalises text to LF,
`.editorconfig` fixes UTF-8 and final newlines, and the hygiene tests reject a BOM, mixed line
endings, trailing whitespace in code, a broken relative link and a raw file without a manifest row.

### Verification

| Check | Result |
|---|---|
| `python run_all.py` | All four stages pass |
| `python check.py` | Lint, pipeline and tests pass |
| `python -m ruff check .` | Clean under E, F, W, I, B, UP and SIM |
| Generated-file sync | Note, metrics, TCO and clean data regenerate without a diff |
| Charging rows | 15 observations across 4 units, all 15 verified |
| QA log | 19 issues, 16 closed, 3 open (QA-014, QA-018, QA-019) |

---

## v0.8.2: the Parliament replies

### What was retrieved

Four Parliament replies, all answered by the Minister of State for Heavy Industries. The PDFs are in
`data/raw/parliament/`, and each has a register row.

| Source | House | Question | Answered | What it carries |
|---|---|---|---|---|
| S017 | Lok Sabha | 2567 | 16 Dec 2025 | 29,151 stations, 8,805 fast and 20,346 slow, with a state annexure |
| S018 | Lok Sabha | 453 | 21 Jul 2026 | 52,718 stations and 16,561 with a car fast charger, attributed to the BHEL portal |
| S019 | Lok Sabha | 3760 | 11 Aug 2026 | 67,657 EV chargers as of 7 Aug 2026, including 1,139 at battery swapping stations |
| S021 | Rajya Sabha | 2333 | 7 Aug 2026 | 52,718 stations as of 29 Jul 2026, per BHEL, with a state annexure |

A fifth source, S020, is the PIB release of 1 August 2025. It gives 29,277 stations on Ministry of
Power inputs and a state annexure of its own. It is kept because it explains a discrepancy rather
than adding a series.

### What the replies establish

| Question | Answer |
|---|---|
| Are the counts traceable? | Yes. Every national station and charger figure now cites the reply that carries it. |
| Do 29,151 and 52,718 form a series? | No. The December reply counts installations over five years and names no source. The July reply points at a live BHEL portal and dates its figure to 29 July 2026. Neither defines a station, and the two rest on different collection systems. |
| Is the jump evidence of construction? | No. The national count also fell from 29,277 in August 2025 to 29,151 in December 2025. The figure moves with the instrument, so a growth rate across the gap would attribute buildings to a change of source. |
| Is 67,657 stations? | No. The reply calls the unit EV chargers and says 1,139 are at battery swapping stations. It stays in its own unit. |

### State rows corrected

The seed had three state figures dated 2025-12-16 in name only. In fact they mixed two releases.

| State | Old row | Dec 2025 (S017) | Jul 2026 (S021) |
|---|---|---|---|
| Delhi | 1,967, undated | 1,957 | 2,370 |
| Maharashtra | 4,155, undated | 4,166 | 6,985 |
| Karnataka | 6,805 dated 2026-03-31 | 6,096 | 6,805 |

The old Delhi and Maharashtra values came from the PIB annexure of 1 August 2025. The old Karnataka
date was wrong: the 6,805 figure is from the 7 August 2026 reply, as on 29 July 2026.

Each state now has two dated station counts, one from the December 2025 annexure and one from the
July 2026 annexure. The 6,805 row is verified against S021 and no longer carries a flag. The seed
does not compute a growth rate between the two annexures, because the December reply names no
source while the July reply says BHEL.

### QA changes

| Issue | Before | After |
|---|---|---|
| QA-004 | Open, both station replies unretrieved | Closed. All replies retrieved, different collection systems, no growth rate computed |
| QA-005 | Open, 5,403 against a misdated 6,805 | Closed. Three dated Karnataka counts traced: 5,403 in February 2025, 6,096 in December 2025 and 6,805 on 29 July 2026 |
| QA-015 | Open, state charger and swapping rows both untraced | Narrowed. Charger rows verified against S017 and S021; the three swapping rows still have no reply |

The log moves from 18 issues, 13 closed and 5 open to 18 issues, 15 closed and 3 open.

### Note and chart

The charging finding no longer says the difference is unexplained. It says what the two replies
establish and why they are not a series. The third figure is described as EV chargers rather than
charging points, because that is the word the reply uses. The chart uses the real as-of dates and
its annotation names the BHEL portal.

The verification sentence in the note changed from one of eleven rows to eleven of fourteen. The
remaining three are the battery-swapping counts.

---

## v0.8.1: the Maharashtra Government Resolution

### What was retrieved

The Transport Department site lists three documents under the 2025 EV policy. The one that matters
for the policy matrix is the Government Resolution itself:

| Field | Value |
|---|---|
| Source ID | S016 |
| Title | Maharashtra Electric Vehicle Policy-2025, Government Resolution No. MVR-0125/C.R.13/Tra-2 |
| Publisher | Home Department, Government of Maharashtra |
| Document date | 23 May 2025 |
| Access date | 5 December 2026 |
| File | `data/raw/maharashtra_ev_policy_20250523.pdf` |
| URL | https://transport.maharashtra.gov.in/Site/Upload/GR/EV%20Policy%202025%20dated%2023-05-2025.pdf |

The PDF is 25 pages, with Marathi and English versions of the same resolution. The English text
was extracted and read in full.

### What the GR settles

| Question | The GR says | Consequence |
|---|---|---|
| Policy period | 1 April 2025 to 31 March 2030 | The 1 April 2025 effective date is in the instrument, so it is retrospective on purpose rather than by inference |
| Notification date | 23 May 2025 | Unchanged from the date already recorded |
| Total outlay | No total is stated | Neither Rs 1,993 crore nor Rs 1,995 crore appears in the document |
| Demand incentives | Table 2 under clause 4.1 | Amounts and caps can now be quoted with a clause |
| Tax treatment | Motor vehicle tax exemption and registration fee exemption under 4.1(2) and (3) | The row can cite the operative paragraphs |
| Toll waiver | 4.2(1), naming the Mumbai-Pune Expressway, Samruddhi Mahamarg and Atal Setu | The row now names the roads rather than saying "key expressways" |
| Charging support | 4.3(1) and (2) with Table 3 | VGF rates and caps can be stated precisely |
| Targets | Table 1 under clause 3 | Segment targets can replace the headline number |

### What changed in the policy matrix

All seven Maharashtra rows moved from S002, a MahaPreit summary, to S016, the GR. Each row now
carries a clause reference. Three rows also changed their content.

| Row | Before | After |
|---|---|---|
| 2W purchase | Up to Rs 10,000, no clause | S016, 4.1 Table 2, with the 10 percent rate, 1 lakh vehicle cap and Rs 10,000 cap |
| 3W passenger purchase | Up to Rs 30,000, no clause | S016, 4.1 Table 2, with the 10 percent rate and 15,000 vehicle cap |
| 4W car purchase | "Rs 1.5 lakh to Rs 2 lakh", note said "bands by price" | S016, 4.1 Table 2. Rs 1.5 lakh for non-transport cars at 10 percent and Rs 2 lakh for transport cars at 15 percent |
| Bus purchase | Up to Rs 20 lakh, no clause | S016, 4.1 Table 2, with the STU and non-STU split |
| Road tax | 100 percent exemption, no clause | S016, 4.1(2) and (3) for tax and registration fee, 4.2(1) for toll |
| Target | 30 percent headline, no clause | S016, 3 and Table 1, with the segment targets |
| Charging | 25 km interval and "VGF up to 15 percent", no clause | S016, 4.3(1) and (2) with Table 3, including the Rs 5 lakh and Rs 10 lakh caps and the station counts |

The 4W correction matters because the old note attached the two amounts to a price band. The GR
attaches them to the transport category. A reader using the old row would have applied the wrong
incentive to a private car.

### QA-010

The issue had two parts.

1. An outlay reported as Rs 1,993 crore in one outlet and Rs 1,995 crore in another.
2. An effective date of 1 April 2025, seven weeks before the 23 May 2025 GR.

The GR closes the second part directly: it states the period as 1 April 2025 to 31 March 2030. For
the first part, a full-text search finds no total outlay, no crore figure and no budget line. The
two outlay figures are secondary reports of the April 2025 cabinet decision, and the instrument is
silent on them.

QA-010 is closed as "record as not stated". That is the same treatment QA-003 received when the
Delhi gazette was found to contain no total. Choosing one of the two secondary figures would
attribute a number to a document that does not contain it.

### Related updates

- S002 is now typed secondary and is used only as a cross-check. Its notes point to S016.
- `data/seed/tco_inputs.csv` cites S016 for the Maharashtra 3W purchase incentive.
- `docs/ecosystem_map.md` cites S016 for every Maharashtra policy hook.
- `data/raw/MANIFEST.csv` has a row for the PDF, with the source ID, document date and access date.
- The note builder prints S016 in the policy section and records the 5 December 2026 access in the
  source sentence.

---

## v0.8.0: per-state VAHAN pulls and EV share

### Why the old data could not support a share

The first live pull, taken 2 December 2026, had three defects that no parser could fix:

1. It combined Delhi, Karnataka and Maharashtra in one table with no state column.
2. It was titled Type (Transport), so private vehicles were outside it.
3. Every fossil fuel was zero, so it contained no denominator.

The old note could plot 35 months of registrations, but it could not say what share of new
vehicles were electric in any state. A share computed from that file would have divided electric
rows by electric rows and produced a meaningless number.

### What was pulled

Three single-state exports were taken on 4 December 2026, one per state, with the filters set as
follows.

| Field | Setting |
|---|---|
| State | one state per export |
| Status | All |
| Fuel | blank |
| EV Type | blank |
| Type | blank |
| X-Axis | Month Wise |
| Y-Axis | Fuel |

The three files are:

| File | State | Rows after cleaning |
|---|---|---|
| `data/raw/vahan_delhi_20261204_allfuel.csv` | Delhi | part of 3,570 |
| `data/raw/vahan_karnataka_20261204_allfuel.csv` | Karnataka | part of 3,570 |
| `data/raw/vahan_maharashtra_20261204_allfuel.csv` | Maharashtra | part of 3,570 |

Each file carries 34 fuel labels for 2024-01 to 2026-12. Every fossil fuel is non-zero. December
2026 is four days long and is dropped as a partial month, leaving 35 months.

Two filters in the portal do not offer the obvious option. Status has no "Registered" value, so
All is used: a vehicle then counts in its registration month instead of shrinking the history
when it is scrapped. Type has no "All" value, so it is left blank to cover Transport and
Non-Transport.

### A fourth file, for one question

`data/raw/diagnostics/vahan_delhi_20261204_byclass_allfuel.csv` is a Fuel x Vehicle Class grid
for Delhi. It has no month axis, so the cleaner does not read it. It exists to test whether
ELECTRIC(BOV) and PURE EV divide by vehicle class. They do not. Both labels appear in e-rickshaws,
two-wheelers, cars and buses.

That rules out a class partition. It does not prove the two labels are additive, so the tracker
still sums them and keeps QA-018 open.

### What moved out of the way

The 2 December combined pull is now at `data/raw/superseded/vahan_dl-ka-mh_20261202.csv`. The
cleaner does not read that folder. The manifest records what replaced it and why.

The earlier EV-only per-state files in `data/Req data/` are duplicates of the all-fuel pulls. They
are kept on disk and excluded from git through `.gitignore`. No pipeline reads them.

### Parser changes

`scripts/01_clean_vahan.py` needed four changes.

| Change | Reason |
|---|---|
| Detect both grid orientations | The 4 December pulls came back with months down and fuels across, the transpose of the 2 December file |
| Parse both month labels | The portal emitted `2024-Jan` in one pull and `2024-01` in another |
| Treat a missing Type as "not stated" | The new export title no longer names a Type, so the cleaner cannot read the scope from the title |
| Write `denominator_all_fuel` | The all-fuel pulls now carry fossil rows, so a state-month denominator can be computed |

The denominator is the sum of every fuelled row for the state and month, excluding
`NOT APPLICABLE`, which is trailer registrations. Strong hybrids and plug-in hybrids stay in the
denominator because they are fuelled vehicles. They remain outside the EV numerator.

The cleaner also keeps its earlier behaviour: it matches labels against
`fuel_filter_labels.csv`, flags cells where both battery-electric labels are non-zero, drops the
portal Total row and column, and dates the cleaning log to the pull rather than the run.

### Metrics and note

`scripts/02_metrics.py` now reads `denominator_all_fuel` when it is present and leaves the share
blank when it is not. The result is 105 state-month share records, one for each of the three
states across 35 months.

The note gained a per-state table and prose. The 35-month combined total is no longer reported as
a single series. Policy dates stay off the chart, and the subtitle says that a movement after a
date is not evidence that the instrument caused it.

### Registration figures

These are electric registrations, not all registrations. The share column is electric
registrations divided by all fuelled registrations for the same state and months.

| State | Jan to Nov 2025 | Jan to Nov 2026 | Change | EV share 2025 | EV share 2026 |
|---|---|---|---|---|---|
| Delhi | 1,06,527 | 1,13,233 | +6.3% | 13.9% | 13.1% |
| Karnataka | 1,88,902 | 2,88,080 | +52.5% | 10.7% | 13.7% |
| Maharashtra | 2,47,332 | 3,71,213 | +50.1% | 8.2% | 11.0% |

Across the three states, January to November 2026 is 7,72,526 electric registrations. The busiest
month in the series is October 2026 at 85,192.

### QA changes

| Issue | Before v0.8.0 | After v0.8.0 |
|---|---|---|
| QA-008 | Open: S008's pure EV definition and vehicle scope unnamed | Closed: the Delhi all-fuel pull gives 10,724 PURE EV for July 2026 against S008's 10,719, so the label and vehicle scope match. The outlet's filter is inferred from the count, not read from the page |
| QA-017 | Open: one combined transport-only pull | Closed: three single-state all-fuel pulls, state recovered from the filename, petrol and diesel non-zero, share computed per state and month |
| QA-018 | Open: two labels may overlap | Narrowed: the Delhi vehicle-class diagnostic rules out a split by class. Additivity is still unproven, so the sum stands |

The QA log moved from 18 issues, 10 closed and 8 open at v0.7.2 to 18 issues, 12 closed and 6
open at v0.8.0, then to 18 issues, 13 closed and 5 open at v0.8.1. It stood at 18 issues, 15 closed
and 3 open after v0.8.2, and at 19 issues, 16 closed and 3 open at v0.8.3.

---

## Validation

The following were checked before each push.

### Data shape

| Check | Result |
|---|---|
| Clean rows | 3,570 |
| Fuel labels | 34 |
| Months | 35, from 2024-01 to 2026-11 |
| States | Delhi, Karnataka, Maharashtra |
| Unclassified fuels | 0 |
| `NOT APPLICABLE` rows | 105, retained and excluded from every total |
| Overlap-flagged cells | 99 |
| EV share records | 105 |
| `denominator_all_fuel` consistency | For every row, the field equals the sum of that state-month's fuelled rows excluding `NOT APPLICABLE`. Zero mismatches |

### Provenance

| Check | Result |
|---|---|
| Fossil fuels present in every all-fuel pull | Yes, so each state-month has a denominator |
| EV-only pull rows match all-fuel rows for shared months | Yes, for example Delhi PURE EV and ELECTRIC(BOV) match exactly, confirming the filter was the only change |
| S008 match | Delhi PURE EV July 2026 is 10,724 against 10,719 |
| Manifest coverage | Every raw VAHAN file, the Maharashtra PDF and the six Parliament PDFs have a row |
| Superseded file | Moved, not deleted, and excluded from the cleaner's input |

### Gates and tests

| Check | Result |
|---|---|
| `python run_all.py` | All four stages pass |
| Note source gate | Every cited S ID resolves in `sources.csv` |
| Note verification gate | No unverified row appears without a marker |
| `python check.py` | Lint, pipeline and tests pass |
| `pytest` | Source, seed, metrics, note, hygiene and function tests pass |
| Generated-file sync | Note, metrics, TCO and clean data regenerate without a diff |
| CI workflow | Lint, rebuild, test and sync on Python 3.11 and 3.12 |
| Em and en dashes | 0 files |
| Relative links | 0 broken |

The suite replaced the earlier 22-check audit script, which lived outside the repository. Its v0.7.2
expectations (1,190 rows, 18 issues with 10 closed, the old combined totals) would have failed on the
new data for the right reason, which is why the checks now live beside the data they describe.

---

## Inferences and limits

These are recorded so a later reader does not mistake them for direct observations.

1. **The all-vehicle scope is inferred.** The 4 December export title does not name a Type. The
   inference rests on the S008 count match and on non-transport fuels being present. The QA log
   says so.
2. **The two battery-electric labels are summed.** The Delhi diagnostic shows they are not split
   by vehicle class. It does not show they are disjoint. Dropping either label would undercount,
   so the sum is used and the flag stays visible.
3. **The outlay is not stated.** The Maharashtra GR carries no total. The two secondary figures
   remain in conflict and no figure is attributed to the GR.
4. **The newest months are provisional.** VAHAN revises backwards. November 2026 is short of its
   final count and the size of the revision is not published.
5. **Registration is not sale and not vehicle on road.** A vehicle registered in Delhi may
   operate in Haryana. The pull carries no RTO coverage line.
6. **Policy dates are not causal.** A movement after a date is not evidence that the instrument
   caused the movement. The note says this where the chart is introduced.
7. **The charging counts are not a time series.** The December 2025 and July 2026 station figures
   come from replies that rest on different collection systems and define neither their unit nor
   their scope. The July reply dates its figure to 29 July 2026; the December reply gives no count
   date. The tracker keeps both dates and refuses the growth rate.

---

## Files changed in these three releases

### Added

- `data/raw/vahan_delhi_20261204_allfuel.csv`
- `data/raw/vahan_karnataka_20261204_allfuel.csv`
- `data/raw/vahan_maharashtra_20261204_allfuel.csv`
- `data/raw/diagnostics/vahan_delhi_20261204_byclass_allfuel.csv`
- `data/raw/maharashtra_ev_policy_20250523.pdf`
- `data/raw/parliament/lsauq_2567_20251216.pdf`
- `data/raw/parliament/lsauq_453_20260721.pdf`
- `data/raw/parliament/lsauq_3760_20260811.pdf`
- `data/raw/parliament/rsauq_2333_20260807.pdf`
- `docs/CHANGES.md`, this file

### Moved

- `data/raw/vahan_dl-ka-mh_20261202.csv` to `data/raw/superseded/vahan_dl-ka-mh_20261202.csv`

### Changed

- `scripts/01_clean_vahan.py`
- `scripts/02_metrics.py`
- `scripts/04_build_note.py`
- `data/clean/registrations.csv`
- `data/clean/cleaning_log.csv`
- `data/clean/fuel_labels_observed.csv`
- `data/metrics.json`
- `data/seed/policy_seed.csv`
- `data/seed/charging_seed.csv`
- `data/seed/tco_inputs.csv`
- `data/seed/README.md`
- `data/raw/MANIFEST.csv`
- `data/raw/README.md`
- `sources.csv`
- `qa_log.csv`
- `definitions.md`
- `README.md`
- `CHANGELOG.md`
- `deck/README.md`
- `docs/ecosystem_map.md`
- `charts/chart1_registrations.png`
- `note/EV_Note_v1.md`
- `.gitignore`

The deck binary is unchanged.

---

## What remains

Three QA issues stay open after v0.8.3.

| Issue | Subject | Blocked on |
|---|---|---|
| QA-014 | Delhi incentive uptake reported as zero | The Transport Department dashboard |
| QA-018 | Additivity of the two battery-electric labels | A VAHAN definition or a vehicle-level extract |
| QA-019 | The same battery-swapping table in two replies, five months apart | A later Ministry of Power reply |

The next action in the README is the Delhi incentive dashboard. A later swapping reply and a field
check of public chargers in Delhi are the other two.
