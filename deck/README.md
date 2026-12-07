# Deck

`EV_Deck_Consulting_v2.pptx` is the presentation form of `note/EV_Note_v1.md`. Nine slides,
PowerPoint, with three native charts and speaker notes.

## Rules

1. **The note is the source of truth.** If a slide and the note disagree, the note is right and
   the deck is stale. Regenerate the note first, then update the slide.
2. **No slide carries a number the note does not carry.** Slides compress; they do not add. The one
   recorded exception is the 81 percent increase on slide 6, flagged under Outstanding below. The
   deck does not turn the charging series into a trend line, because QA-004 leaves the definition
   unresolved and the note declines to average across it.
3. **A citation on a slide must resolve in `sources.csv`.** Naming a publication the register does
   not hold breaks the one claim the repository makes about itself.

## Slide map

| # | Slide | Backed by |
|---|---|---|
| 1 | Title and claim | `uptake_seed.csv`, S013 cl 8.1.1 |
| 2 | Three states, three bets | `data/seed/policy_seed.csv`, `sources.csv` |
| 3 | Approach and QA posture | `README.md`, `qa_log.csv` |
| 4 | Delhi policy detail | S013 cl 4.2.2, 4.3.1 (year-2 and year-3 taper), 4.6.1 to 4.6.4, 8.1.1, 8.1.2, 8.2.1 |
| 5 | Incentive uptake | `data/seed/uptake_seed.csv` (S015); 4 kWh battery floor S013 cl 4.3.1; PM E-DRIVE approved-list condition S014 cl 10.3.2 |
| 6 | Charging does not reconcile | `data/seed/charging_seed.csv` (S005), QA-004 |
| 7 | Unit economics | `data/tco_results.csv` |
| 8 | Implications | slides 4 to 6 |
| 9 | Next release | `CHANGELOG.md` |

Clause references above were read in the notified gazette and the operational guidelines, both of
which are registered as S013 and S014.

## Outstanding on the deck

The release-by-release record, with a status row for each slide, is in
[`CHANGES-SINCE-DECK.md`](CHANGES-SINCE-DECK.md). This section covers the rules and the exceptions
that need a decision.

**Version lag, and it is deliberate.** The deck was built at v0.6.2 and says so on slides 3, 7 and
9. Slide 3 also states 16 issues logged, 9 closed and 7 open. The repository is at v0.8.6 with 19
issues, 16 closed and 3 open. Since the deck was built, QA-008 and QA-017 were closed by the
per-state all-fuel pulls, QA-010 was closed by the Maharashtra GR, QA-013 was closed against
clause 3.1 and 4.7.1 of the gazette, QA-004 and QA-005 were closed by the Parliament replies, QA-015
was closed by the Ministry of Power swapping reply, QA-019 was opened because the same swapping table
appears five months later, and QA-018 was narrowed by the Delhi vehicle-class diagnostic. Slide 6 is
also overtaken on provenance: the note now cites the replies themselves rather than a news report
about them.

The deck is final and is not regenerated. Its wording and citations stay as built, so its counts lag
the repository by design. The note is the source of truth; where the two differ, the note is right.
Anyone reading the deck should read this file with it.

**Slide 4 uses the older framing of the Delhi mandate.** It says new petrol and CNG three-wheelers
end on 1 January 2027. Clause 8.1.1 is written as a permission rule: only electric three-wheelers
may be registered from that date. The effect is the same, and the note states the clause as written.
The slide is left as built.

If it is ever rebuilt, those three figures and the version strings on slides 3, 7 and 9 are the only
numbers that need to change. Slide 9's "Next" line should say per-state EV share, since the
per-state pulls landed at v0.8.0 and "3 states, 24 months" is overtaken. The Maharashtra GR landed
at v0.8.1, so the deck's policy summary also lags the clause-level matrix.

Slides 5 and 6 name publications that `sources.csv` does not hold: Business Today (25 Nov 2026),
Autocar Pro, The Pioneer (2 Jul 2026), WRI India, and Business Standard (4 Aug 2026). The figures
those slides use are carried by registered sources (S015 for the application counts, S005 for the
charging series), but the names do not resolve. Either add a register row with publisher, date and
URL for each, or cut the names back to what the register holds. The PM E-DRIVE figure on slide 6
(6,562 chargers sanctioned, none installed by 22 July 2026) now appears in the note, sourced to
S005, which dates the reply to August 2026. The slide's 22 July date does not match S005 and is left
as built.

**One number the note does not carry.** Slide 6 prints an 81 percent increase between the December
2025 and July 2026 station counts. The arithmetic is right for those two figures (29,151 to 52,718),
and the slide says in the same breath that a wider definition is likelier than new build. The note
declines to compute a growth rate across that gap because QA-004 leaves the definition unresolved.
Rule 2 above therefore has this one exception, recorded here rather than quietly ignored. If the
deck is rebuilt, decide whether the percentage stays.

## History

The earlier Marp markdown deck (`deck_v1.md`, eight slides) was retired at v0.6.2 in favour of the
PowerPoint build. It is still in git history if the slide text is needed:

```
git log --oneline --all -- deck/deck_v1.md
git show <commit>:deck/deck_v1.md
```
