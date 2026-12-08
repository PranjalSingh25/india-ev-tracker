# Testing, CI and hygiene

The suite protects the contracts that make the tracker auditable: the seed schemas, the
source register, the unit separation in the charging section, and the note's claim that
every figure comes from a row the repository can defend.

It does not prove that a published figure is correct. Only reading the reply does that.

## Run the checks

```bash
pip install -r requirements-dev.txt
python check.py
```

`check.py` runs the linter, rebuilds every figure, and runs the tests. Add `--sync` to
fail when the rebuild changes a committed generated file:

```bash
python check.py --sync
```

The individual commands are:

```bash
python -m ruff check .
python run_all.py
python -m pytest -q
```

## What each file covers

| File | What it asserts |
|---|---|
| `tests/test_sources.py` | Source IDs are unique and well formed, dates are ISO and ordered, types are primary or secondary, URLs are unique, every manifest row resolves |
| `tests/test_seed_data.py` | Charging, policy and uptake schemas, unit vocabulary, dated state snapshots, traceable swapping rows, unique QA IDs, QA-015 closed and QA-019 open |
| `tests/test_metrics.py` | Chart files exist, the monthly series has 105 state-months, EV shares match numerator over denominator, unreconciled pairs stay within one unit |
| `tests/test_note.py` | No placeholders, no em or en dashes, every cited source resolves, open issues are named and closed ones are not, counts match the seed, version strings agree |
| `tests/test_hygiene.py` | Relative links resolve, UTF-8 without BOM, consistent line endings, manifest covers every raw file, no local absolute paths, CI and dependency files are present |
| `tests/test_functions.py` | The fuel map covers all 34 observed labels, classes are disjoint, Indian digit grouping is correct, charging lookups fail rather than guess |
| `tests/test_clean_vahan.py` | Portal grids parse in both orientations and agree, trailer rows stay out of the denominator, a same-day disagreement raises instead of choosing |
| `tests/test_tco.py` | Discounting, scenario incentives read from the seed, the battery year, the prorated out-of-horizon case and the break-even search |
| `tests/test_build_note_gates.py` | Each note gate refuses a bad input: an unfilled placeholder, a dangling source id and unmarked unverified rows |

The tests read committed files. They do not call the network, parse a PDF or run the
pipeline, so a red test points at the repository rather than at a slow rebuild.

## What the current data checks out at

These are the shapes the suite now pins. A pipeline change that moves one of them fails a test.

| Check | Value |
|---|---|
| Clean registration rows | 3,570 |
| Months | 35, January 2024 to November 2026 |
| States | Delhi, Karnataka, Maharashtra |
| EV share records | 105, one per state-month |
| Fuel labels observed | 34, all classified |
| `NOT APPLICABLE` rows | 105, retained and excluded from every total |
| `denominator_all_fuel` mismatches | 0 |
| Manifest coverage | Every raw file carries a row |

## Continuous integration

GitHub Actions runs `.github/workflows/ci.yml` on every push to `main` and on every pull
request, on Python 3.11 and 3.12. Each job:

1. installs the pinned dependencies,
2. runs `ruff check .`,
3. runs `run_all.py`,
4. runs `pytest`,
5. fails if the rebuild changed a committed note, metric, TCO or clean-data file.

Charts are excluded from the sync check because PNG bytes can differ across platforms
while the data behind them does not. The workflow has read-only repository permission.

## Hygiene rules

| Rule | Enforced by |
|---|---|
| Text is UTF-8, LF, with a final newline | `.editorconfig`, `.gitattributes` |
| Python and config carry no trailing whitespace | `test_hygiene.py` |
| One line-ending style per file | `test_hygiene.py` |
| Runtime and dev dependencies are pinned | `requirements.txt`, `requirements-dev.txt` |
| Every raw download has a manifest row | `test_hygiene.py` |
| Caches and virtual environments stay untracked | `.gitignore` |
| No `C:\Users` style path in a tracked document | `test_hygiene.py` |
| Markdown links resolve inside the repository | `test_hygiene.py` |

## When a source or figure changes

Add or edit the seed row, add the manifest row if a file is new, and update the note
builder if the published sentence changes. Then run `python check.py`. A pinned figure
that moves will fail a test on purpose, so the change and the test move together.

The deck is out of scope for the pipeline. A hygiene test confirms that
`deck/EV_Deck_Consulting_v2.pptx` still has nine slides. The slide text and chart values are checked
by hand against the note whenever the deck is rebuilt.
