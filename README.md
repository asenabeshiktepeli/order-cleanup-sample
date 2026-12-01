# Order list cleanup (Sample project)

**Sample project - fictional data only.** No real customers, orders or companies.

A messy e-commerce order list, cleaned with Python and OpenRefine. Every change is logged, and anything uncertain is flagged for a human decision instead of being guessed.

Demo video (45 s): https://youtu.be/8FqRMFTVAq8

## Result (on the fake sample data)

| Metric | Count |
|---|---|
| Rows in | 65 |
| Empty rows removed | 2 |
| Exact duplicates removed | 2 |
| Rows out | 61 |
| Changes logged | 339 |
| Items flagged for human review | 27 |

The 27 flagged items: 6 ambiguous slash dates, 19 amounts with no currency stated, 2 repeated order IDs with different data.

## What the cleanup does

- Trims and collapses extra spaces; names in Title Case
- Emails lowercased, " at " turned into "@"
- Country names standardised; status values lowercased (canceled -> cancelled)
- Quantity words turned into numbers ("one" -> 1)
- Amount split into a number and a `currency` column (GBP / EUR / USD, or blank if not stated)
- Dates converted to YYYY-MM-DD. Dotted dates are read day first. A slash date is converted only if it is clear; otherwise it is flagged
- Exact duplicate rows removed; the same order ID with different data is flagged, not merged

Nothing is guessed: unclear items go to `needs_review.csv`.

## Two ways, same job

- **Python:** all rules above, including dates and duplicates (`clean_orders.py`)
- **OpenRefine:** text cleanup, standardisation, currency and amount columns, and blank-row removal. The recorded steps are in `openrefine_history.json` (input: `orders_openrefine.csv`)

## Files

| File | What it is |
|---|---|
| `make_messy.py` | Generates the fake messy order list (seeded, repeatable) |
| `orders_messy.csv` | Input: messy data |
| `clean_orders.py` | The cleanup script |
| `orders_clean.csv` | Output: cleaned data |
| `change_log.csv` | Every change: row, order_id, column, old, new, rule |
| `needs_review.csv` | Items a person must decide: row, order_id, column, value, reason |
| `orders_openrefine.csv` | Input prepared for OpenRefine |
| `openrefine_history.json` | Exported OpenRefine operation history |
| `demo.ps1` | Scripted terminal demo used in the video |

## Run it

Requires Python 3 and pandas (`pip install pandas`).

    python make_messy.py
    python clean_orders.py

By Asena Beshiktepeli - https://asenabeshiktepeli.github.io/?ref=cleanup-repo