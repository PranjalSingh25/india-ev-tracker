# Deck

`EV_Deck_Consulting_v2.pptx` is the presentation form of `note/EV_Note_v1.md`. Nine slides,
PowerPoint, four native charts and speaker notes. Built at v0.9.0 on 8 December 2026.

## Rules

1. **The note is the source of truth.** If a slide and the note disagree, the note is right and the
   deck is stale. Regenerate the note first, then update the slide.
2. **No slide carries a number the note does not carry.** Slides compress; they do not add.
3. **A citation on a slide must resolve in `sources.csv`.** Naming a publication the register does
   not hold breaks the one claim the repository makes about itself.
4. **Units stay apart.** Stations, chargers and battery-swapping units are never summed or drawn on
   one axis, and no growth rate is computed across a definition change.

## Slide map

| # | Slide | Backed by |
|---|---|---|
| 1 | Title and claim | `data/seed/uptake_seed.csv`, S013 cl 8.1.1 |
| 2 | Three states, three bets | `data/seed/policy_seed.csv`, `sources.csv` |
| 3 | Delhi policy detail | S013 cl 4.2.2, 4.3.1 (year-2 and year-3 taper), 4.4, 4.6.1 to 4.6.4, 8.1.1, 8.1.2, 8.2.1 |
| 4 | Incentive uptake | `data/seed/uptake_seed.csv` (S015); 4 kWh battery floor S013 cl 4.3.1; PM E-DRIVE approved-list condition S014 cl 10.3.2 |
| 5 | Registrations before and after the policy date | `data/metrics.json` `policy_windows`, from the VAHAN pulls of 4 December 2026 |
| 6 | Charging does not reconcile | `data/seed/charging_seed.csv`, S017, S021, S024, S018, S019, S022 |
| 7 | Unit economics | `data/tco_results.csv` |
| 8 | Implications | slides 3 to 6 |
| 9 | Evidence base and next release | `README.md`, `qa_log.csv`, `CHANGELOG.md` |

Clause references above were read in the notified gazette and the operational guidelines, both of
which are registered as S013 and S014.

## What v2 changes

Version 2 replaced the first build of this deck and fixed four things. The full record is in
[`CHANGES-SINCE-DECK.md`](CHANGES-SINCE-DECK.md).

- Slide 4 now draws purchase claims and scrappage claims as two labelled series, so the zero
  three-wheeler line cannot be read as a total.
- Slide 5 is retitled and rebuilt around the two policy windows. It reports the January to June
  change, the July to October change and the share for each, with the caveat that a movement after
  a policy date is not evidence of cause.
- Slide 6 drops the 81 percent increase. It shows the three station counts with their dates and a
  separate panel for chargers and swapping stations.
- Slides 2, 3, 7 and 9 carry the clause-level policy matrix, the v0.9.0 release string and the TCO
  values from v0.8.8. The publication names that did not resolve in `sources.csv` are gone.

## Open points

- Slide 7 cites v0.8.8 as the version behind `tco_results.csv`. That is the release the values were
  computed at, and no TCO input or result changed at v0.9.0.
- Slide 4 carries the Delhi application counts as reported figures, because QA-014 is still open.
- Slide 5 cannot say which incentive applied in Delhi during January to June 2026. The tracker holds
  no policy row for that period.

## History

The Marp markdown deck (`deck_v1.md`, eight slides) was retired at v0.6.2. The first PowerPoint
build, `EV_Deck_Consulting_v1.pptx`, was replaced at v0.9.0. Both are in git history:

```
git log --oneline --all -- deck/deck_v1.md deck/EV_Deck_Consulting_v1.pptx
git show <commit>:deck/EV_Deck_Consulting_v1.pptx
```
