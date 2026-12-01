# Deck

`deck_v1.md` is the presentation form of `note/EV_Note_v1.md`. Eight slides, Marp markdown.

## Render

```bash
npx @marp-team/marp-cli deck/deck_v1.md --pdf -o deck/EV_Deck_v1.pdf
npx @marp-team/marp-cli deck/deck_v1.md --pptx -o deck/EV_Deck_v1.pptx
```

Or install the **Marp for VS Code** extension and use the preview pane.

## Rules

1. **The note is the source of truth.** If a slide and the note disagree, the note is right and
   the deck is stale. Re-render the note first, then update the slide.
2. **No slide carries a number the note does not carry.** Slides compress; they do not add.
3. Speaker notes live in HTML comments under each slide and say what the number means, not what
   to say out loud.

## Slide map

| # | Slide | Backed by |
|---|---|---|
| 1 | Title and claim | title only |
| 2 | The question | title only |
| 3 | Method | `README.md`, `definitions.md` |
| 4 | Three instruments | `charts/chart2_policy_instruments.png` |
| 5 | Mandate and zero uptake | `charts/chart4_incentive_uptake.png`, `data/seed/uptake_seed.csv` |
| 6 | Charging does not reconcile | `charts/chart3_charging_count.png` |
| 7 | Cost of a three-wheeler | `data/tco_results.csv` |
| 8 | Unverified and next | `qa_log.csv` |
