# csv-reconcile

[![Tests](https://github.com/Quasarier/csv-reconcile/actions/workflows/test.yml/badge.svg)](https://github.com/Quasarier/csv-reconcile/actions/workflows/test.yml)
![Agent Skills](https://img.shields.io/badge/Agent_Skills-SKILL.md-275D51)
![Codex](https://img.shields.io/badge/Codex-demo_passed-267054)
![Copilot](https://img.shields.io/badge/Copilot_CLI-demo_passed-267054)
![OpenCode](https://img.shields.io/badge/OpenCode-demo_passed-267054)
![MIT](https://img.shields.io/badge/license-MIT-5A4678)

Compare two CSV files by ID or composite key. Find missing rows, duplicate keys and changed values, and reconcile numeric totals even when differences cancel out. [View csv-reconcile on skills.sh](https://skills.sh/quasarier/agent-skills/csv-reconcile)

Both exports total 60. Order 001 gained 5 and order 002 lost 5. This [sample report](examples/report.json) shows both changes.

## Try it

Python 3.10+ with the standard library. From this repository run:

```sh
python scripts/reconcile.py examples/shop.csv examples/warehouse.csv --key id --amount amount
```

## Install

Run this from a project root with Git, Node.js 22+ and npm. It copies this skill into the project. Remove agent names you do not use. Review existing same-name folders before updating.

```sh
npx --yes skills@1.12.2 add Quasarier/agent-skills --skill csv-reconcile --agent codex claude-code github-copilot opencode --copy -y
```

For manual installation, copy the whole skill folder into the parent directory below. Start a new session in the project.

| Agent | Project directory | How to use |
| --- | --- | --- |
| Codex | `.agents/skills/` | Type `$` and choose the skill. |
| Claude Code | `.claude/skills/` | Enter `/csv-reconcile` followed by the task. |
| GitHub Copilot CLI | `.agents/skills/` | Check `copilot skill list` and request the skill by name. |
| OpenCode | `.agents/skills/` | Ask the agent to load the skill by name. |

## Demo

From the skill directory, ask “Compare shop and warehouse exports by id and explain why the totals agree.”

**Sample result** · Order 001 gains 5 and 002 loses 5.

[View all six skills and compatibility details](https://github.com/Quasarier/agent-skills#compatibility)

## Comparison rules

- Repeat --key for composite IDs and --amount for multiple decimal columns. Other cells use exact string comparison. Row and column order do not matter.
- Supply comma-delimited UTF-8 files with distinct, identical header sets. A BOM is fine. Fully empty lines are skipped. Blank or whitespace-only key components and duplicate keys require review. Positions are one-based data record numbers per side.
- Amounts use Python Decimal syntax with up to 100 significant digits for exact calculations. Use plain decimal points without currency symbols or grouping. Totals cover all records. Delta is right minus left.
- Optional --tolerance 0.01 accepts absolute differences up to and including one cent per numeric cell. Those rows count as unchanged if other fields match. Inspect within_tolerance and totals even when match is true.
- JSON goes to stdout. Exit 0 means the comparison completed. Check match for the outcome. Invalid input exits 2. Reports can include sensitive values.
- Both files must fit in memory. The script reads local files only. Agent data handling depends on your host.

## Development

Run `python -m unittest discover -s tests` from the repository root. Use synthetic data when reporting issues. MIT licensed.
