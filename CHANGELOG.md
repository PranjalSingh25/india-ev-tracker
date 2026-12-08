# Changelog

All notable changes to the tracker. Format follows Keep a Changelog.
Every data refresh gets an entry here even when nothing else changes, because the commit history is
the evidence that the tracker is maintained.

## [0.9.0]: 2026-12-08

The registrations comparison is now split at Delhi's policy date, because the year-to-date figure
mixed six months before the policy with four after it.

### Added
- `compute_policy_windows()` in `02_metrics.py`: EV registrations and share for the same calendar
  months of 2025 and 2026, January to June and July to October, for every state. The newest month
  is left out because VAHAN revises it.
- A "Before and after Delhi's policy date" section in the note, generated from those windows.
- An "At a glance" table at the top of the note with the registration growth, the Delhi split, the
  incentive uptake, the charging counts and the TCO break-even, all computed from the same inputs
  as the sections below.
- Tests for the window arithmetic, for the new note section and for the summary block.

### Changed
- `chart1_registrations.png` now marks the three effective dates, read from S013, S016 and S003.
  QA-010 closed at v0.8.1, which was the condition for switching the markers on.
- The README now reports Delhi's January to June and July to October changes, so the year-to-date
  figure no longer carries the whole story on its own.
- `deck/EV_Deck_Consulting_v2.pptx` is rebuilt at v0.9.0. Slide 4 draws purchase and scrappage
  claims as two labelled series, slide 5 reports the two policy windows, slide 6 drops the 81
  percent increase across two station definitions, and the unregistered publication names are gone.
  `deck/README.md` and `deck/CHANGES-SINCE-DECK.md` are rewritten for this build.
- The README ends with an author line again.

## [0.8.8]: 2026-12-07

The three build gates now have negative tests, and a battery that outlasts the horizon is charged
for the share of its life the horizon uses.

### Added
- `tests/test_build_note_gates.py` feeds each gate a bad input: an unfilled `{{TOKEN}}`, a cited
  source id that is not in `sources.csv`, and unverified rows with no `[UNVERIFIED]` marker. Each
  must raise `BuildError`, and the passing cases must return the cited ids.
- `battery_charge()` in `03_tco.py`, which returns the battery cost charged in a given year.
- A test that the out-of-horizon sensitivity sits near the year-5 case instead of dropping to the
  no-replacement bound.

### Changed
- `04_build_note.py` moves template rendering and the three gate checks out of `main()`, so both can
  be tested without rebuilding the note. The note is unchanged apart from its version line.
- A pack whose replacement falls after the horizon is charged for the share of its life the horizon
  consumes, which is the full cost less a salvage credit for the life still left. The year-6
  sensitivity break-even moves from 15.2 to 43.8 km a day. The published scenarios are unchanged.

## [0.8.7]: 2026-12-07

The TCO model now reads its scenario incentives from `tco_inputs.csv`, so the policy figures behind
its cash flows have one home. Two modules that had no direct tests, the VAHAN cleaner and the TCO
model, are covered. The README leads with the findings and the numbers, and carries the charts.

### Fixed
- `03_tco.py` carried a second copy of the Delhi and Maharashtra purchase incentives in a
  `SCENARIOS` dictionary, against its own docstring. It now reads them from `tco_inputs.csv`, where
  each row already carries a source id. No result changes.
- The battery sensitivity row for year 6, on a five-year horizon, is labelled as the no-replacement
  case. It was labelled as a year, which reads as a replacement that never happens inside the
  horizon. The figure is unchanged.

### Added
- `tests/test_clean_vahan.py`, covering portal grid parsing in both orientations, the trailer
  exclusion from the denominator, and the de-duplication rule that stops on two same-day answers.
- `tests/test_tco.py`, covering discounting, scenario incentives, the battery year, the
  out-of-horizon case and the break-even search.

### Changed
- README rewritten around the findings: the registration table, the two charts, the uptake counts,
  the TCO result and the charging conflict come before the method. The release log is gone from it,
  because `CHANGELOG.md` already holds it.
- `docs/CHANGES.md` is removed. It was a second, longer narration of the same releases, and the
  figures it validated are now pinned by tests and listed in `docs/TESTING.md`.
- The README testing test checks that the document points at `docs/TESTING.md` and `check.py`,
  rather than pinning a section heading.
- `.gitignore` lists `data/Req data/` once. `tests/test_hygiene.py` no longer defines an unused
  constant.

## [0.8.6]: 2026-12-07

Documentation release. The deck has been frozen at v0.6.2 since 2 December 2026 and nine releases
have landed since, so the repository now carries a single factual record of what moved and what it
means for each slide. No data, figure or chart changed.

### Added
- `deck/CHANGES-SINCE-DECK.md`: the nine releases since the build, the registration, policy,
  charging and uptake changes they carried, the movement in the QA log from 16 issues to 19, and a
  status row for every slide.

### Changed
- `deck/README.md` records the repository at v0.8.6 and links the new record. The rules and the
  recorded exceptions are unchanged.
- README links the new record from the "Start here" line and from the deck paragraph in section 6.

## [0.8.5]: 2026-12-07

A BEE annual report supplies an earlier national station count, 26,367 as on 31 March 2025, which
sits alongside the Parliament replies without reconciling with them. The Delhi policy gazette is
stored locally and settles the e-auto incentive clause as 4.3.1. The eDistrict portal and two annual
reports were checked for the open data gaps and carry neither figure, so QA-014 and QA-019 move to
the upgrade list.

### Added
- **S024, Bureau of Energy Efficiency Annual Report 2024-25.** 26,367 public EV charging stations as
  on 31 March 2025, printed page 54.
- A national charging row for that count, dated 2025-03-31.
- The Delhi policy gazette in `data/raw/delhi_ev_policy_20260630.pdf`, with a manifest row.

### Changed
- The Delhi e-auto purchase incentive cites clause 4.3.1, the clause that carries the year-wise
  table. The earlier 4.3 was the section heading.
- The note's charging finding names the BEE count and keeps it out of any growth calculation.
- QA-004 records the third station count. QA-014 and QA-019 record what was checked and are listed
  as upgrades.
- The README section is now "Upgrades" and says no RTI is planned.
- `data/Req data/` is ignored as a working inbox.

## [0.8.4]: 2026-12-07

The two battery-electric fuel labels are reported as one category. VAHAN lists `ELECTRIC(BOV)` and
`PURE EV` separately, and a split would show a collapse in one and a boom in the other when the fleet
may have moved between labels. The note states the decision, and QA-018 stays open because additivity
is still unproven.

### Changed
- The note's registration section names both labels, states that the tracker treats them as one
  battery-electric category, and keeps the caveat that additivity is unproven.
- `definitions.md` records the same decision against both labels.
- QA-018's resolution text records the reporting decision without closing the additivity question.
- The README status line, known limits and update log reflect the decision.

## [0.8.3]: 2026-12-06

The three state battery-swapping rows are traced to a Ministry of Power reply, closing the last
untraced charging rows. The same reply table appears five months earlier with identical counts, so
QA-019 records the duplication rather than treating it as a second observation. The repository also
gains a test suite, a linter configuration and a CI workflow.

### Added
- **S022, Lok Sabha Unstarred Question 808 of 24 July 2025.** 2,611 battery swapping stations as on
  1 July 2025, per Bureau of Energy Efficiency data, with a state annexure: Delhi 878, Karnataka 347,
  Maharashtra 24.
- **S023, Lok Sabha Unstarred Question 669 of 6 February 2025.** The same 2,611 total and the same
  state table, dated as on 27 January 2025. Kept as evidence for QA-019, not as an observation.
- The two reply PDFs in `data/raw/parliament/`, each with a manifest row.
- A national battery-swapping row of 2,611 and three state rows dated 2025-07-01, all verified
  against S022.
- `tests/` with six modules covering sources, seeds, metrics, the note, hygiene and pure functions.
- `pyproject.toml` with the ruff and pytest configuration, and `requirements-dev.txt` with pinned
  development versions.
- `check.py`, which runs lint, the pipeline and the tests, with an optional generated-file sync check.
- `.github/workflows/ci.yml`, running the same gates on Python 3.11 and 3.12.
- `.gitattributes` and `.editorconfig` for UTF-8 and LF text, and `docs/TESTING.md`.

### Changed
- `charging_seed.csv` holds 15 observations across 4 units, all 15 verified.
- The charging finding in the note now names the battery-swapping total and the three state counts,
  and keeps swapping out of the station totals.
- The note template no longer says the PM E-DRIVE status is the one hand-quoted exception. No such
  exception remains.
- Runtime dependencies are pinned to the versions used to generate the committed metrics and note.
- The README carries a CI badge and a testing section, and the update log records this release.

### Fixed
- Removed an unused `csv` import and two unused loop variables, and made every `zip` explicit about
  whether lengths may differ.
- An f-string with no placeholders in the cleaner's failure message.
- Generated CSV, JSON and Markdown now use LF on every platform, so a Windows run and a Linux run
  produce the same bytes.

### Closed
- **QA-015.** The state battery-swapping counts are in the annexure to the Ministry of Power reply
  of 24 July 2025. They cite S022, carry the 1 July 2025 date and are verified.

### Opened
- **QA-019.** The same 2,611 stations and the same state values appear in S023 as on 27 January 2025
  and in S022 as on 1 July 2025. A network that did not change at all in five months suggests the
  BEE table was carried between replies. The tracker records both and computes no growth rate.

---

## [0.8.2]: 2026-12-05

The charging section now rests on the Parliament replies rather than on a news report about them.
Two QA issues close, one narrows, and the state rows are rebuilt against two dated annexures.

### Added
- **S017, Lok Sabha Unstarred Question 2567 of 16 December 2025.** 29,151 stations, of which 8,805
  fast and 20,346 slow, with a state annexure. Delhi 1,957, Karnataka 6,096, Maharashtra 4,166.
- **S018, Lok Sabha Unstarred Question 453 of 21 July 2026.** 52,718 stations and 16,561 with a car
  fast charger, attributed in the reply to the BHEL portal.
- **S019, Lok Sabha Unstarred Question 3760 of 11 August 2026.** 67,657 EV chargers as of 7 August
  2026, including 1,139 at battery swapping stations.
- **S020, PIB release of 1 August 2025.** 29,277 stations on Ministry of Power inputs, with a state
  annexure. It documents why the earlier state rows did not match the December reply.
- **S021, Rajya Sabha Unstarred Question 2333 of 7 August 2026.** 52,718 stations as of 29 July
  2026, per BHEL, with a state annexure: Delhi 2,370, Karnataka 6,805, Maharashtra 6,985.
- The four reply PDFs in `data/raw/parliament/`, each with a manifest row.

### Fixed
- **The state rows were from two different releases.** Delhi 1,967 and Maharashtra 4,155 came from
  the August 2025 PIB annexure, while the national row came from the December 2025 reply. The
  December snapshot now uses the 16 December 2025 annexure: Delhi 1,957, Karnataka 6,096,
  Maharashtra 4,166.
- **Karnataka 6,805 was misdated and mis-sourced.** The row said 31 March 2026 and cited a news
  page that does not carry it. The figure is from the Rajya Sabha reply of 7 August 2026, as on 29
  July 2026, and is now verified against S021.
- **67,657 is dated and named.** It is as of 7 August 2026, and the reply calls the unit EV
  chargers, including 1,139 swapping station chargers. The row previously showed a month-end date.

### Changed
- `charging_seed.csv` holds 14 observations across 4 units, 11 verified. Every national and state
  station row cites the reply that carries it.
- Each of the three states now has two dated station counts, one from the December 2025 annexure
  and one from the July 2026 annexure.
- The charging finding in the note says what the replies establish: the December count covers five
  years of installations, the July reply dates its BHEL figure to 29 July 2026, and neither defines
  a station. The growth rate stays uncomputed.
- The charging chart uses the real as-of dates and says the later reply cites the BHEL portal.
- `scripts/04_build_note.py` no longer quotes the PM E-DRIVE sanctioned charger figure, which came
  from the news report and was not needed once the replies were in hand.

### Closed
- **QA-004.** All station replies were retrieved. They are not a like-for-like series because they
  rest on different collection systems, and the national count also fell between August and
  December 2025. No growth rate is computed.
- **QA-005.** Three dated Karnataka station counts are now traced to primary documents: 5,403 in
  February 2025, 6,096 in December 2025 and 6,805 on 29 July 2026. The 6,805 row is verified.

### Narrowed
- **QA-015.** The state charger rows are now traced and verified. The three state battery-swapping
  counts (878, 347, 24) still have no reply, and the national swapping figure of 1,139 has no state
  split.

## [0.8.1]: 2026-12-05

The Maharashtra policy rows now rest on the Government Resolution rather than on a summary of
it. That was the last instrument in the policy matrix that had not been read.

### Added
- **S016, the Maharashtra GR.** Government Resolution No. MVR-0125/C.R.13/Tra-2 of 23 May 2025,
  retrieved from the Transport Department site and read on 5 December 2026. It is 25 pages,
  Marathi and English, and sets the policy period as 1 April 2025 to 31 March 2030.
- **Clause references for every Maharashtra row.** Demand incentives at 4.1 and Table 2, motor
  vehicle tax and registration fee at 4.1(2) and (3), toll at 4.2(1), charging VGF at 4.3(1) and
  (2) with Table 3, and targets at 3 with Table 1. The rows previously carried no clause number.
- **`data/raw/maharashtra_ev_policy_20250523.pdf`**, with a manifest row, so the instrument is in
  the repository rather than only on the department's site.

### Fixed
- **The 4W row no longer calls the bands a price split.** The GR sets Rs 1.5 lakh for
  non-transport cars at 10 percent of ex-factory cost and Rs 2 lakh for transport cars at 15
  percent. The row said "Rs 1.5 lakh to Rs 2 lakh" and the note said "bands by price", which is
  the wrong variable.
- **The charging row carries the VGF terms.** Up to 15 percent, capped at Rs 5 lakh for 50 to
  250 kW stations and Rs 10 lakh for high-power stations, for 1,000 and 500 stations.
- **The target row matches Table 1.** The row now lists the segment targets rather than a
  general 30 percent headline.
- **S002 is secondary.** The MahaPreit summary remains as a cross-check. No row cites it.

### Closed
- **QA-010.** The GR states the retrospective effective date in terms, so that question is
  settled. It states no total outlay: neither Rs 1,993 crore nor Rs 1,995 crore appears in it.
  The two figures come from secondary reports of the April 2025 cabinet decision, so the issue
  closes as "record as not stated" rather than by choosing one.

## [0.8.0]: 2026-12-04

The registrations are now per state and carry a denominator, so the tracker can compute an EV
share. That is the change this version exists for.

### Added
- **Three single-state all-fuel pulls.** Delhi, Karnataka and Maharashtra were each exported
  separately on 4 December 2026 with Status = All, Fuel and EV Type blank and Type blank. Each
  carries 34 fuel labels for 2024-01 to 2026-12. December 2026 is four days long and is dropped as
  a partial month, leaving 2024-01 to 2026-11.
- **`denominator_all_fuel`.** The cleaner writes the state-month total across every fuelled row
  except `NOT APPLICABLE`, which is trailer registrations. Hybrids and PHEVs stay in the
  denominator. `02_metrics.py` computes EV share only where this column is present, producing 105
  state-month shares.
- **A Fuel x Vehicle Class diagnostic for Delhi.** It has no month axis and is not read by the
  pipeline. It exists to test whether the two battery-electric labels split by vehicle class, which
  they do not. See QA-018.

### Changed
- **The cleaner accepts either grid orientation.** The 4 December pulls came back with months down
  and fuels across, the transpose of the 2 December file. `01_clean_vahan.py` detects the
  orientation and normalises both to the same long table. It also parses `2024-Jan` and `2024-01`
  month labels.
- **The export title no longer names a Type.** The 4 December title format omits it, so the cleaner
  records `type = "not stated"` and the scope is read from the data rather than the title.
- **The note reports each state separately.** Jan-Nov 2026 registrations and EV share are given per
  state. The chart caption names three states rather than one combined series. Policy dates are
  still not drawn, and the subtitle now says that a movement after a date is not evidence that the
  instrument caused it.

### Fixed
- **QA-008 closed.** The Delhi all-fuel pull gives 10,724 PURE EV registrations for July 2026
  against S008's 10,719. The label and the vehicle scope both match, so S008 is the VAHAN PURE EV
  label on an all-vehicle Delhi base. The outlet's filter is still inferred rather than published.
- **QA-017 closed.** The state dimension is recovered from the filename, the fuel filter is off and
  a share is computed per state and month. The combined transport-only pull of 2 December 2026
  moves to `data/raw/superseded/` and is kept as the record of the first pull.
- **QA-018 narrowed.** The diagnostic shows ELECTRIC(BOV) and PURE EV across the same vehicle
  classes, so the split is not by class. Whether the labels overlap remains unproven, so the summed
  series is still the one reported.

### Superseded
- `data/raw/vahan_dl-ka-mh_20261202.csv` is no longer read. It combined three states, was scoped to
  transport vehicles and was filtered to electric fuel types, so it supported no per-state figure
  and no share.

## [0.7.2]: 2026-12-04

No new registration data. The Karnataka Government Order was retrieved and read, so the
three Karnataka rows now rest on the instrument rather than on a press note about it.

### Fixed
- **S003 retrieved.** The order at the registered URL is Government Order CI 117 SPI 2024(e) of
  11 February 2025, with the policy annexure. It came back on 4 December 2026 after an earlier
  attempt failed on the site's certificate chain. `sources.csv` now records the retrieval, the
  access date and what the order contains.
- **The capex row matches the order.** It said "up to 25 percent", which is the press note's
  summary. The order sets a table by zone and enterprise size, from 20 percent to 35 percent of
  fixed assets, with Bengaluru Urban and Rural in Zone 3. The row now says that and keeps the press
  note's summary in its note field. The note's prose does not quote the rate, so the change is in
  the seed and the source register.
- **The investment target is no longer counted as an incentive.** The Rs 50,000 crore row was typed
  `manufacturing`, so Finding 1 counted a target as a manufacturing incentive and reported two for
  Karnataka. It is now typed `target`. Karnataka has one manufacturing incentive and two other
  instruments, and the table still sums to three.
- **The charging row carries the order's terms.** Capital subsidy of 25 percent up to Rs 10 lakh per
  fast charging station for 500 stations, plus the battery-swapping rates. The 2,600-station figure
  in the press note is 2,500 under PPP and 100 through ESCOMs in the order.
- **S004 is secondary.** It remains in the register for the cluster descriptions and as a cross-check
  on the February 2025 baseline counts. It is no longer the source of any policy-matrix row.

## [0.7.1]: 2026-12-04

No new data. A bookkeeping and provenance pass, so the log, the source register and the cleaner say
what the documents actually say.

### Fixed
- **QA-013 closed.** Clause 3.1 of S013 defines an electric vehicle as a battery operated vehicle
  powered exclusively by an electric motor whose traction energy is supplied exclusively by a
  traction battery, and clause 4.7.1 grants the road tax and registration fee exemption to electric
  vehicles, with clauses 4.7.2 and 4.7.3 narrowing it by car price only. The word hybrid appears
  zero times in the 18-page gazette and zero times in the 44-page operational guidelines, so the
  draft's 50 percent hybrid concession did not survive notification.
- **QA-018 opened.** `ELECTRIC(BOV)` and `PURE EV` both carry a count in 33 of the 35 months in the
  live pull. The summed series rests on an assumption that has never been tested, so the log now
  records it. The note, README and `definitions.md` pointed this question at QA-003, which is the
  Delhi outlay row; all three now point at QA-018.
- **QA-003 re-read.** A full-text pass over S013 finds no total outlay and no crore figure. Clause 11
  creates an EV Fund and lists its sources without a corpus. The row stays closed as "not stated",
  now with that evidence written down.
- **Cleaning log is deterministic.** Rows are dated to the pull they came from, not to the day the
  script ran. A rerun on another day used to rewrite all four committed rows and imply that the
  same findings had just been discovered.
- **S008 read in full.** The page carries a Delhi-only monthly series from January to July 2026 and
  dates itself 4 August, not 1 August. It calls the count pure EV and never names the VAHAN fuel
  labels or the vehicle-type filter, so QA-008's attribution question is closed and what remains is
  definitional. QA-017 now says the benchmark is a Delhi-only city total rather than leaving that
  open. No figure in the note changes.
- **S005 read in full.** The page says plainly that no published note reconciles the December 2025
  and July 2026 station counts, and lists the unit behind 52,718 as still open. It also shows that
  the 29,151 figure is second-hand, from an industry note citing ministry data rather than a
  parliamentary reply. QA-004 keeps its open status with that provenance written down. The note now
  says both figures carry the station label instead of asserting they share a unit.
- **Seed rows and chart names match the record.** All four Delhi seed rows now say the figure is
  reported by S008, a secondary source whose definition is unnamed, so July joins the other three as
  unverified. `chart1_policy_timeline.png` is now `chart1_registrations.png` because that is what it
  draws. `definitions.md` no longer calls `ELECTRIC(BOV)` the main series, since the note reports the
  sum of both battery-electric labels.
- **One unsourced superlative removed.** The note said the 23,567 increase would be the fastest
  build-out the network had seen. The repository holds no series to support that comparison, so the
  sentence now states the increase and the period without the superlative.
- **The scheme status behind that gap is now quoted.** S005 records that PM E-DRIVE had sanctioned
  6,562 chargers by August 2026 and installed none. The note names the scheme and the source, and
  the closing provenance line is corrected to say that this one fact is quoted rather than computed.
- **A dead per-capita metric removed.** `02_metrics.py` computed EVs per 1,000 population from a
  population table, but the pull carries no state dimension, so the metric always came out empty.
  It is gone from the script, `metrics.json` and `definitions.md`, which now says why a per-capita
  rate is not defined here.
- **Mandate stated as written.** The note and README said the Delhi policy ends petrol and CNG
  three-wheeler registrations. Clause 8.1.1 allows only electric three-wheelers, so both now say
  that, and the note heading no longer narrows the change to petrol.
- **A false zero corrected.** The manifest, the raw-folder note and QA-017 said every non-electric
  fuel in the pull is zero. `STRONG HYBRID EV` carries 2,783 registrations and is not electric, so
  the claim was wrong. They now say every fossil fuel is zero and strong hybrid is the only
  non-electric label with a count.
- **Field names and the manifest match the data.** The README and `definitions.md` referred to a
  `fuel_other` field that does not exist; non-EV fuels are carried as `fuel_class = OTHER`. The
  category section now names the low-speed and `ALL` buckets instead of implying six is the full
  set. The manifest gains a row for `fuel_filter_labels.csv`, which the cleaner reads.
- **The cleaning log records the trailer rows.** The 35 `NOT APPLICABLE` rows were counted on the
  console but missing from the committed log, so one retained class had no record.
- **"Barely overlap" replaced.** Delhi and Maharashtra both run purchase incentives, so the claim
  that the three states' instruments barely overlap was too strong. The note now says the mixes
  differ sharply, which the table supports.
- **Re-pulls no longer double-count.** The cleaner keeps one row per state, month, category and
  fuel, preferring the newest access date, and logs how many rows a later pull superseded. Two
  files dated the same day that disagree stop the build, because that is what an EV-filtered export
  and an all-fuel export of one state look like together.
- **A bad raw file stops the build.** A file that cannot be read used to be skipped with a printed
  note while the pipeline carried on, so the note could be built from fewer states than the folder
  held without saying so. The run now lists every unreadable file and writes nothing.
- **Two typed values removed from the note.** The manufacturing-incentive column in Finding 1's
  table now comes from the policy matrix, and Delhi's effective date is printed from the data rather
  than described as "the next day". The note's claim that no value is typed into the script now
  holds for that table too.
- **The policy table now sums.** Finding 1 showed each state's measure count next to three
  instrument types, so a reader could not see where the rest of Delhi's 13 measures sat. An "Other
  instruments" column makes each row add up, and the footnote names what sits in it.
- **`metrics.json` is valid JSON.** pandas wrote missing as-of dates and the first month's growth
  rate as the bare token `NaN`, which strict parsers reject. The writer now converts NaN and
  infinity to `null` and refuses to emit them.
- **The charging chart annotation is computed.** It printed a typed "+23,567 stations in seven
  months". The delta and the month gap now come from the two seed rows the bars are drawn from.
- **The ecosystem map names series, not tabs.** It referred to a charging tab and a bus tab that do
  not exist in a repository with no dashboard. It now says charging data and bus series, and two
  inflated sentences about trucks and a universal blind spot are gone.
- **The deadline sentence is anchored.** "The deadline is five weeks away" read as if written on the
  day of reading, when it was measured from the 26 November uptake count. It now says "As of that
  date".
- **Deck README corrected on PM E-DRIVE.** It said the 6,562 figure rested on one unregistered
  citation. The note now carries it from S005, and the README records that the slide's 22 July date
  does not match S005's August reply.
- **The scope line matches the evidence.** It said all 23 measures were read from a gazette, GR or
  policy document; Karnataka's figures come from a press note because the notification PDF was not
  retrieved. It also said every figure was generated by script, which the quoted PM E-DRIVE status
  contradicts.
- **The TCO seed no longer cites the draft.** Three inputs (the Delhi 3W incentive, road tax and
  registration fee) carried `source_id = S001`, the April draft, while the repository's own rule
  says the draft must not be cited for an incentive amount. They now cite S013, which is where the
  policy seed and the note already take those figures from. No value changes.

### Changed
- Version strings to 0.7.1. The log stands at 18 issues, 10 closed and 8 open.
- **Source framing matches the evidence.** The README and the note called this a primary-document
  tracker, and the source hierarchy said secondary reporting was used only to locate the primary or
  record a conflict. The charging and uptake counts come from secondary reporting, so the hierarchy
  now allows a marked stand-in and the note subtitle drops the primary-document claim.
- **The ecosystem map stands on its own.** It opened by listing four workstreams as gaps without
  explaining why they sit outside the tracker. It now introduces them as a scope boundary first.
- **Deck README count corrected.** It said two version strings would need to change on a rebuild.
  The deck carries v0.6.2 on slides 3, 7 and 9.
- **Pipeline diagram names both TCO outputs.** `03_tco.py` writes `tco_results.csv` and
  `tco_results.json`, and the note reads the JSON. The diagram and reproduce block now show both.
- `deck/README.md` and README section 6 record the deck decision: it stays at v0.6.2, final, and the
  lag is named on disk instead of carried as an open question. README section 6 is now five items.
  `deck/README.md` also records the one slide number the note does not carry: the 81 percent
  charging increase on slide 6.

## [0.7.0]: 2026-12-03

First live registration data. The pipeline still runs end to end with no arguments; what changed is
that `data/clean/registrations.csv` now holds a real VAHAN pull instead of the seed.

### Added
- **`data/raw/vahan_dl-ka-mh_20261202.csv`**, pulled from the public report form. A Fuel x Month
  grid for 2024-01 to 2026-12, 34 fuel rows, 1,190 usable rows after cleaning. Stored byte for byte
  as the portal produced it, including the quoted metadata block and the literal `\n\n` separator.
- `read_portal_matrix()` in `01_clean_vahan.py`. The portal does not emit a normal CSV, so the
  cleaner now detects that shape and melts it to the five-column table the rest of the pipeline
  expects. A long-format file is still accepted for transcribed figures.
- `portal_title()`, which reads the report title out of the metadata block and logs the vehicle
  Type. The block otherwise lists every option in every dropdown, which is the full domain rather
  than the selection, and cannot be read as a record of what was chosen.
- `ALL` as a real category value. The Fuel x Month grid has no category dimension, so every row is
  `ALL`; before this it would have been reported as unclassified residue.
- A partial-month rule. The month equal to the pull month is dropped and logged, never
  extrapolated. December 2026 held two days of registrations when the file was taken.
- A "What the registrations show" section in the note: a like-for-like Jan-Nov comparison across
  the years in the pull, the peak month, and an explicit statement of what the series cannot say.
- https://github.com/PranjalSingh25/india-ev-tracker: `data/raw/vahan_*.csv` is now committed rather
  than gitignored, because a 7 KB file is the only record of what the portal said on the day.

### Changed
- The registration chart draws one line for the combined series and omits the policy markers. An
  instrument belongs to a state, and the export has no state dimension, so a marker on this line
  would attribute the Delhi notification to Karnataka registrations. The chart says so in its
  subtitle.
- `build_reg_status()` reports a multi-state aggregate as an aggregate, names the states, and says
  that no per-state figure was derived from it. It no longer says the series is "not yet populated".
- The two battery-electric labels are reported as a swap, with the years and counts in the data,
  rather than as a single number. `ELECTRIC(BOV)` runs 70,075 in 2024 and 9,840 in 2026 to November;
  `PURE EV` runs 8,846 and 76,856. A series built on either label alone would show a collapse or a
  boom that belongs to the label.
- The limits section no longer reads a Delhi policy date against the series, and no longer claims an
  RTO coverage line that this export does not carry.
- `data/raw/README.md` now documents the real form: ten fields, two axes, X-Axis = Fuel and
  Y-Axis = Month Wise, one export per state, plus a second all-fuel export for the denominator. The
  previous table described fields the form does not have.
- Version strings in the note, README and this changelog to 0.7.0.

### Fixed
- The cleaner was reading the portal's `Total` row and `Total` column as data. Both are dropped
  before anything is summed. The portal's total counts `STRONG HYBRID EV`, which this tracker
  excludes, so its total is not the numerator even when every row is BEV.
- `normalise()` dropped the `source_id` and `verified` columns that `read_portal_matrix()` sets, so
  every portal row came out `UNASSIGNED` and unverified. The portal is the primary record, so its
  rows are now `S009` and verified; what is not verified is the scope, which is QA-017.
- `04_build_note.py` imported `n_states` into a scope string that also repeated the same sentence.
  Both now come from one helper.

### Open
- **QA-017**: the pull is titled for three states and `Type (Transport)`, and reports 9,178 BEV
  registrations for July 2026 against a published Delhi figure of 10,719 for the same month. A
  transport-only three-state count is a smaller population than an all-Delhi count, which explains
  most of the gap, but the S008 definition is still unknown. The next pull is one state at a time,
  with an all-fuel export.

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
