---
name: playwright-pytest
description: >
  Playwright + pytest-playwright for auto-tests: role+text locators,
  auto-wait, no sleeps, secrets out of traces, fresh context per test.
---

# Playwright + pytest

## Locators

- Prefer accessible **role** + **visible name/text** (`get_by_role`, `get_by_text`).
- Locators live under `auto-tests/pages/`. The verified locator is written in the spec; the code copy lives in `pages/`. Break flags drift.

## Waiting

- Use Playwright auto-wait / expect. **No** `time.sleep` for UI sync.

## Context

- Each test: fresh browser context (pytest-playwright default).
- Traces and screenshots on failure; **mask** typed passwords. Never log secrets.

## Drivers

- Web: Playwright.
- Oracles may also read the database or the server console when the auto-tests repo has a driver for it. Prefer a backend check when cheaper than UI.

## Command shape

```text
pytest --platform local --build <optional> -k <umbrella>
pytest --headed --platform local -k <umbrella>
```
