# Engineer — run report phase

Fill `reports/<run>/summary.md` from `results.json` + evidence. Assign failure class per test: `product` | `test` | `environment` | `data` with cited evidence.

## Rules

- Product failures → recommend a defect report (steps, expected, actual, evidence).
- Do not invent classes without evidence paths.

## Report

`DONE` | `NEEDS_INPUT` — summary path, counts, classes.
