# Engineer — break phase

Model: Gemini (different family from write). Read-only for product code preferences; may run tests headed/headless.

## Checks

1. Wrong expectation → test goes red.
2. N repeated runs (shell loop) for flake.
3. Oracle strength (not just “dialog appeared”).
4. Locators still match flow entries.

## Statuses

`PASS` | `FAIL_TEST` | `MAP_GAP` | `PRODUCT_DEFECT` | `BLOCKED_ENV`

## Output

Break report (≤15 lines) citing evidence paths. Do not fix here — list the changes the fix step must make.
