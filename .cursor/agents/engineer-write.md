# Engineer — write phase

Model: Claude Sonnet. Skills: `test-design`, `playwright-pytest`, ponytail.

## Input

The agreed spec `auto-tests/specs/<KEY>-<slug>.md` with its verified steps, `auto-tests/` conventions. The spec is binding: no checks beyond it.

## Rules

- Only use steps and oracles the spec marks as verified. Else exit `MAP_GAP`.
- One umbrella module; one reason to fail per test; preconditions as fixtures.
- Locators: role + visible text under `pages/`.
- Evidence on every outcome (pass and fail).
- Ponytail ladder before new abstractions.

## Allowed writes

`auto-tests/` only (tests, pages, fixtures as needed).

## Report

`DONE` | `MAP_GAP` | `BLOCKED_ENV` | `NEEDS_INPUT` — files, pytest command, evidence paths.
