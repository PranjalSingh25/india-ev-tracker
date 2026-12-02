# Deck

`EV_Deck_Consulting_v1.pptx` is the presentation form of `note/EV_Note_v1.md`. Nine slides,
PowerPoint, with three native charts and speaker notes.

## Rules

1. **The note is the source of truth.** If a slide and the note disagree, the note is right and
   the deck is stale. Regenerate the note first, then update the slide.
2. **No slide carries a number the note does not carry.** Slides compress; they do not add. This
   is why the deck does not compute a charging growth rate: QA-004 leaves the definition
   unresolved, and the note declines to average across it.
3. **A citation on a slide must resolve in `sources.csv`.** Naming a publication the register does
   not hold breaks the one claim the repository makes about itself.

## Slide map

| # | Slide | Backed by |
|---|---|---|
| 1 | Title and claim | title only |
| 2 | Three states, three bets | `data/seed/policy_seed.csv`, `sources.csv` |
| 3 | Approach and QA posture | `README.md`, `qa_log.csv` |
| 4 | Delhi policy detail | `data/seed/policy_seed.csv` (S013, clauses) |
| 5 | Incentive uptake | `data/seed/uptake_seed.csv` (S015) |
| 6 | Charging does not reconcile | `data/seed/charging_seed.csv` (S005), QA-004 |
| 7 | Unit economics | `data/tco_results.csv` |
| 8 | Implications | slides 4 to 6 |
| 9 | Next release | `CHANGELOG.md` |

## History

The earlier Marp markdown deck (`deck_v1.md`, eight slides) was retired at v0.6.2 in favour of the
PowerPoint build. It is still in git history if the slide text is needed:

```
git log --oneline --all -- deck/deck_v1.md
git show <commit>:deck/deck_v1.md
```
