# Changes since the deck

The deck (`EV_Deck_Consulting_v1.pptx`) was built at v0.6.2 on 2 December 2026, in commit
`fc82e2f`. The file has not changed since. The repository is at v0.8.6 on 7 December 2026, nine
releases later.

`deck/README.md` holds the rules for the deck and the slide map. Where a slide and the note
disagree, the note is right.

## Releases since the build

| Version | Date | What landed | Slide affected |
|---|---|---|---|
| v0.7.0 | 3 December 2026 | First live VAHAN pull. 1,190 usable rows after cleaning, 34 fuel labels, January 2024 to December 2026. The scope is typed `Transport`, and December 2026 is dropped as a partial month. | 9 |
| v0.7.1 | 4 December 2026 | QA-013 closed on clause 3.1 and 4.7.1 of the gazette. The cleaning log is dated to the pull rather than to the run. The Delhi uptake rows are marked unverified. | 3, 5 |
| v0.7.2 | 4 December 2026 | Karnataka Government Order of 11 February 2025 retrieved and read. The capex row records the 20 to 35 percent zone table. The Rs 50,000 crore investment target is typed as a target rather than an incentive. | 2 |
| v0.8.0 | 4 December 2026 | Three single-state all-fuel pulls. EV share computed per state and month. The combined 2 December pull is superseded. | 2, 7, 9 |
| v0.8.1 | 5 December 2026 | Maharashtra Government Resolution of 23 May 2025 retrieved and read. All Maharashtra rows carry clause references. | 2 |
| v0.8.2 | 5 December 2026 | Parliament replies retrieved. Charging rows verified against dated annexures. QA-004 and QA-005 closed. | 6 |
| v0.8.3 | 6 December 2026 | State battery-swapping counts traced to the Ministry of Power reply. QA-015 closed and QA-019 opened. Test suite, linter and CI added. | 6 |
| v0.8.4 | 7 December 2026 | The two battery-electric labels reported as one category, with the additivity question left open under QA-018. | 3 |
| v0.8.5 | 7 December 2026 | BEE annual report adds a 26,367 station count. Delhi gazette stored. eDistrict and two annual reports checked. | 6 |

## Registrations

The deck was built against a seed table. The first live pull arrived at v0.7.0, and it was a
combined three-state export with the fuel filter on, so it supported no per-state figure and no
share.

v0.8.0 replaced it with three single-state pulls taken on 4 December 2026, one each for Delhi,
Karnataka and Maharashtra, with Status set to All and the Type and fuel filters left blank. The
cleaned table now holds 3,570 rows across 3 states and 35 months, from January 2024 to November
2026. Each state-month carries its own EV share where an all-fuel denominator exists, which gives
105 state-month shares.

`denominator_all_fuel` counts every fuelled registration in the state and month, with
`NOT APPLICABLE` excluded because it holds trailer registrations. Hybrids and plug-in hybrids stay
in the denominator, so a hybrid registration lowers the share. The share is battery-electric
registrations over all fuelled registrations.

The 2 December file is kept in `data/raw/superseded/` as the record of the first pull, and nothing
reads it.

## Policy

The matrix holds 23 measures across three states. Every row cites the instrument itself.

| State | Instrument | What the rows now rest on |
|---|---|---|
| Delhi | Gazette notification of June 2026 | S013, with clause numbers. The e-auto purchase incentive is clause 4.3.1. |
| Maharashtra | Government Resolution of 23 May 2025 | S016, 25 pages, Marathi and English. Demand incentives at 4.1 and Table 2, tax at 4.1(2) and (3), toll at 4.2(1), charging VGF at 4.3(1) and (2), targets at 3 and Table 1. |
| Karnataka | Government Order of 11 February 2025 | S003, with the policy annexure. The capex rate is a zone and enterprise table, from 20 to 35 percent of fixed assets. |

Two figures that circulated in secondary reporting do not appear in the instruments. The Maharashtra
total outlay is not stated in the GR, and Karnataka's capex rate is not a flat 25 percent.

## Charging

The deck's slide 6 rests on a news report about a parliamentary reply. The note now cites the
replies themselves. The seed holds 16 observations across 4 counting units, and all 16 are
verified.

| Figure | Unit | As of | Source |
|---|---|---|---|
| 26,367 | public charging stations | 31 March 2025 | S024, BEE Annual Report 2024-25, printed page 54 |
| 29,151 | public charging stations | 16 December 2025 | S017, Lok Sabha Unstarred Question 2567 |
| 52,718 | public charging stations | 29 July 2026 | S021, Rajya Sabha Unstarred Question 2333, attributed to BHEL |
| 16,561 | stations with a car fast charger | 21 July 2026 | S018, Lok Sabha Unstarred Question 453 |
| 67,657 | EV chargers | 7 August 2026 | S019, Lok Sabha Unstarred Question 3760, including 1,139 at battery swapping stations |
| 2,611 | battery swapping stations | 1 July 2025 | S022, Lok Sabha Unstarred Question 808 |

A PIB release of 1 August 2025 (S020) gives 29,277 stations on Ministry of Power inputs. The note
names it as context. It is not a seed row.

No growth rate is computed across any of these figures. The counts come from different collection
systems, and none of the replies defines a station. The battery swapping table in S022 is identical
to the one in S023 five months earlier, which QA-019 records.

## Incentive uptake

Six rows, all marked unverified, from a news report dated 26 November 2026 (S015). The figures on
slide 5 are those rows and they have not moved.

The eDistrict Delhi portal was checked on 7 December 2026. Its public statistics page reports
portal-wide totals, 13,797,404 applications across 455 services at that check, and does not break
applications down by service or segment. It cannot replace the news report. QA-014 stays open.

## The QA log

The deck's slide 3 states 16 issues, 9 closed and 7 open. The log now holds 19 issues, 16 closed and
3 open.

Seven closed after the build: QA-004, QA-005, QA-008, QA-010, QA-013, QA-015 and QA-017. The three
added were QA-017, QA-018 and QA-019, and the first of those has since closed.

Three remain open. QA-014 needs a segment-level Delhi count. QA-018 needs a VAHAN or MoRTH
fuel-label definition. QA-019 needs a later state-wise swapping table. No public document carrying
any of the three has been found, and no RTI is planned. They are listed as upgrades in the README.

## The slides

| Slide | What it asserts | Position at v0.8.6 |
|---|---|---|
| 1 Title and claim | Delhi attached Rs 50,000 to the e-auto switch and reported zero applicants five months later. | Holds. The uptake rows are still the S015 figures and still unverified. |
| 2 Three states, three bets | Three instruments, summarised. | Overtaken. The matrix is now 23 clause-level rows with the Maharashtra GR read. |
| 3 Approach and QA posture | 16 issues, 9 closed and 7 open, at v0.6.2. | Overtaken. The log is 19, 16 and 3, and the release is v0.8.6. |
| 4 Delhi policy detail | Clause references from the gazette. | Holds on clauses, including 4.3.1. Uses the older wording of the mandate in clause 8.1.1. |
| 5 Incentive uptake | Six application counts by segment. | Figures hold. Five publication names on the slide do not resolve in `sources.csv`. |
| 6 Charging does not reconcile | Station counts from a news report, and an 81 percent increase. | Overtaken on provenance and on count. The note cites the replies, adds the BEE count, and keeps station and charger counts in separate units. The 81 percent line is the recorded exception. |
| 7 Unit economics | TCO for an e-3W against a CNG 3W. | Holds. Three inputs were re-cited from the draft to S013 at v0.7.1. No value changed. |
| 8 Implications | Drawn from slides 4 to 6. | Inherits their lag. |
| 9 Next release | "3 states, 24 months", at v0.6.2. | Overtaken. The pulls cover three states and 35 months, and the release is v0.8.6. |

## What still holds

The headline claim is unchanged. Delhi's e-auto purchase incentive opened with zero applications
against 12,584 e-2W claims, and the rows behind that remain marked unverified.

The TCO values are unchanged. The three inputs whose citation changed at v0.7.1 kept their amounts.

The arithmetic on slide 6 is right for the two stations it uses. 29,151 to 52,718 is an increase of
23,567, or 81 percent. The note declines to state a rate because the definitions differ, and
`deck/README.md` records that disagreement.

The charging chart annotation carried a typed increase and month gap on 2 December. Both are now
computed from the seed rows.

## Recorded exceptions

`deck/README.md` lists these in full.

- Slides 5 and 6 name Business Today, Autocar Pro, The Pioneer, WRI India and Business Standard.
  `sources.csv` does not hold any of them. The figures those slides use are carried by S015 and S005.
- Slide 6 dates the PM E-DRIVE charger figure to 22 July. S005 dates the reply to August.
- Slide 4 describes the mandate as an end to petrol and CNG three-wheeler registrations. Clause
  8.1.1 allows only electric three-wheelers from 1 January 2027.

None of these were corrected in the deck. The decision was to leave the file as built and keep the
record here.
