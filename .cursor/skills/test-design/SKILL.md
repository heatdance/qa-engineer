---
name: test-design
description: >
  Auto-tests design: umbrella scenarios, fixtures as preconditions,
  statistical view of E2E, evidence for pass and fail, failure classes.
  Use with /engineer write, break, and report.
---

# Test design

## Umbrella vs leaf

- **Umbrella** = one pytest module (or class) for one user scenario (e.g. login, market order).
- **Leaf** = one test with **one** reason to fail.
- Preconditions are **fixtures**. Fixture failure → setup **error** / blocked dependents, not a leaf product fail.

## Statistical tool

A single red E2E is weak evidence. Prefer:

- Narrow leaves (credentials accepted, session issued, landing loaded, username shown).
- Flake rate across N runs in break.
- Map each leaf to a coverage `check_id` via marker when available.

## Evidence

Every outcome (pass or fail) records: expected, observed, source (`ui`|`db`|`console`), trace/screenshot paths. False positives need pass evidence; false negatives need fail evidence.

## Failure classes

`product` | `test` | `environment` | `data` — each cites evidence. Product → a defect report draft.

## Data

Created activity carries marker `AQA-<run_id>`. Clearing is not expected.
