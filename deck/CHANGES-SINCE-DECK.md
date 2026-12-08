# Changes since the deck

The first PowerPoint deck, `EV_Deck_Consulting_v1.pptx`, was built at v0.6.2 on 2 December 2026 in
commit `fc82e2f`. `EV_Deck_Consulting_v2.pptx` replaced it at v0.9.0 on 8 December 2026. This file
records what changed between the two builds. `deck/README.md` holds the rules and the slide map.

Version 2 was issued twice. The first build, in commit `bc139c1`, fixed slide 4. The second, at
v0.9.0, brought the remaining slides up to the repository.

## Why the deck was rebuilt

The repository moved thirteen releases after v0.6.2. The note gained per-state VAHAN pulls, the
clause-level policy matrix, the traced charging observations and a reworked TCO model. Three slide
defects also needed a decision.

- Slide 4 drew purchase claims and scrappage claims as one series, so the three-wheeler zero and the
  two-wheeler 237 were hard to tell apart.
- Slide 5 compared January to November 2026 with the same months of 2025. That window mixes six
  months before Delhi's policy date with four after it, so the direction of travel was hidden.
- Slide 6 printed an 81 percent increase between two station counts that do not share a definition.

## Slide by slide

| v1 | v2 |
|---|---|
| 1 Title and claim | 1 Title and claim, restated as reported applications |
| 2 Three states, three bets | 2 Three states, three bets, with 23 clause-level measures |
| 3 Approach and QA posture at v0.6.2 | 3 Delhi policy detail, with clause references and the policy timeline |
| 4 Delhi policy detail | 4 Incentive uptake, with purchase and scrappage as two labelled series |
| 5 Incentive uptake | 5 Registrations before and after the policy date, a new slide |
| 6 Charging does not reconcile | 6 Charging counts by release, with other units kept apart |
| 7 Unit economics | 7 Unit economics, values from v0.8.8 |
| 8 Implications | 8 Implications, redrawn from the new slides 3 to 6 |
| 9 Next release at v0.6.2 | 9 Evidence base and next release, at v0.9.0 |

## The corrections

**Slide 1.** The claim now reads "Delhi's three-wheeler mandate starts on 1 January 2027, and its
Rs 50,000 incentive has no reported applications". The counts are still the S015 figures and the
word "reported" does the work that "claimed none" was doing before.

**Slide 2.** The measure counts come from `data/seed/policy_seed.csv`. Karnataka's capital subsidy
is the zone and enterprise table, 20 to 35 percent of fixed assets, rather than a flat 25 percent.
Maharashtra's rows cite the Government Resolution of 23 May 2025.

**Slide 3.** New content. It carries the year-1 incentive, the scrappage amount, the electric-only
date and the clause for each segment, then a timeline from notification on 30 June 2026 to expiry on
31 March 2030.

**Slide 4.** Purchase claims and scrappage claims are separate series. The three-wheeler line reads
0 and 0 against 12,584 and 237 for two-wheelers, and the two series no longer share a bar. The
reasons between the offer and the operator are the approved-model list (S014 cl 10.3.2), the 4 kWh
battery floor (S013 cl 4.3.1) and the costs outside the sticker price.

**Slide 5.** New content, built from `policy_windows` in `data/metrics.json`. Delhi registered 9.1
percent fewer electric vehicles in January to June 2026 than a year earlier and 21.4 percent more in
July to October. Karnataka registered 51.9 and 53.2 percent more over the same windows, and
Maharashtra 35.7 and 60.9 percent. The slide says the decline sits before 1 July and that a movement
after a policy date is not evidence of cause.

**Slide 6.** The 81 percent line is gone. Three station counts appear with their dates: 26,367 at 31
March 2025 (S024), 29,151 at 16 December 2025 (S017) and 52,718 at 29 July 2026 (S021). Chargers
(67,657, S019) and battery-swapping stations (2,611, S022) sit in a separate panel, because they are
not stations.

**Slide 7.** The values are from `data/tco_results.csv` at v0.8.8: Rs 3.60 per km against Rs 4.47
for CNG, a five-year saving of Rs 1,30,191 and a break-even of 50 km a day with the Delhi incentive,
69 km a day without it.

**Slide 9.** The evidence slide now carries 23 policy measures, 3,570 registration rows, 16 charging
observations and 19 logged issues with 16 closed. The three open questions are named.

**Sources.** Business Today, Autocar Pro, The Pioneer, WRI India and Business Standard are no longer
named on any slide. Every citation now resolves to a row in `sources.csv`.

## What did not change

The headline claim is the same in substance. Delhi's e-auto purchase incentive opened with no
reported applications against 12,584 reported e-2W claims, and the rows behind that remain marked
unverified under QA-014.

The charging counts are the same figures as before, and the TCO direction and its 14 labelled
assumptions are unchanged.

## Where the deck still lags

Slide 7 cites v0.8.8 as the version behind `tco_results.csv`. No TCO value changed at v0.9.0, so the
string is accurate about the data even though the deck is released at v0.9.0.

Three questions stay open and are listed as upgrades in the README: QA-014 needs a segment-level
Delhi application count from a primary record, QA-018 needs a definition of the two battery-electric
fuel labels, and QA-019 needs a later state-wise battery-swapping table.
