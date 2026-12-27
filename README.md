# csv-reconcile

Both exports total 60. Order 001 gained 5 and order 002 lost 5. This [sample report](examples/report.json) shows both changes.

## Try it

Python 3.10+ with the standard library. From this repository run:

```sh
python scripts/reconcile.py examples/shop.csv examples/warehouse.csv --key id --amount amount
```

For Codex, copy this folder as ~/.agents/skills/csv-reconcile and start a fresh session. Try “Use $csv-reconcile to compare shop.csv and warehouse.csv by id and total amount.”

## Comparison rules

- Repeat --key for composite IDs and --amount for multiple decimal columns. Other cells use exact string comparison. Row and column order do not matter.
- Supply comma-delimited UTF-8 files with distinct, identical header sets. A BOM is fine. Fully empty lines are skipped. Blank or whitespace-only key components and duplicate keys require review. Positions are one-based data record numbers per side.
- Amounts use Python Decimal syntax with up to 100 significant digits for exact calculations. Use plain decimal points without currency symbols or grouping. Totals cover all records. Delta is right minus left.
- Optional --tolerance 0.01 accepts absolute differences up to and including one cent per numeric cell. Those rows count as unchanged if other fields match. Inspect within_tolerance and totals even when match is true.
- JSON goes to stdout. Exit 0 means the comparison completed. Check match for the outcome. Invalid input exits 2. Reports can include sensitive values.
- Both files must fit in memory. The script reads local files only. Agent data handling depends on your host.

## Development

Run `python -m unittest discover -s tests` from the repository root. Use synthetic data when reporting issues. MIT licensed.
