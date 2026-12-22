---
description: One session per automated test on a local stack — spec with the operator, then write→break→fix→harden cycles, one final operator gate.
---

# /engineer

One chat = one test (one scenario of a ticket, or one piece of a feature). Skills: [`test-design`](../skills/test-design/SKILL.md), [`playwright-pytest`](../skills/playwright-pytest/SKILL.md), and the third-party [ponytail](https://github.com/DietrichGebert/ponytail) skill (simplest solution first).

**Repo:** tests live in their own repository, checked out as `auto-tests/`. A start for it: [`autotests-template/`](../../autotests-template/README.md).

## Trigger

`/engineer <ticket key> [scenario] [models=default|cheap|auto]` — fresh chat. Example: `/engineer SHOP-142 "purchase limit saved" models=cheap`.

- `models=` picks the Phase 2 model column (default `default`).

## Phase 0 — Cold start

1. Fresh chat only (prior user messages → stop and ask for a new chat).
2. The local stack is up at the build under test. Addresses: `auto-tests/platforms.json` (`local`).
3. Check `auto-tests/secrets.json` has the users the scenario needs (never read it into the chat: ask the operator whether the role is there).
4. Read the spec `auto-tests/specs/<KEY>-<slug>.md` if present (resume), and the `auto-tests/` conventions.

## Phase 1 — Spec (with the operator)

Goal: agree what the test does and learn the app around it, step by step.

- Fetch the ticket and its requirements (MCP); summarise conditions, data, roles, expected results.
- Walk the flow with the operator in the browser: the operator acts or confirms; you read the UI, the console and the DB. Write down each step that was verified: the user action, the locator that worked (role + visible text), the oracle.
- Write the spec (`auto-tests/specs/<KEY>-<slug>.md`): scope, out of scope, preconditions (fixtures), leaf checks with one reason to fail each, oracles, data, evidence; the verified steps go with it.
- Phase ends when the operator says the spec is final.

## Phase 2 — Cycles (autonomous, no operator)

Run one Task subagent per step; pass a short brief (`TASK` / `FILES` / `FACTS` / `DONE` / `MODE`) that names the spec path and the agent file.

| Step | Model `default` | Model `cheap` | Agent file |
|------|-------|-------|------------|
| write | `claude-sonnet-5-5-high` | `grok-4.7-xhigh` | `.cursor/agents/engineer-write.md` |
| break | `gemini-4-neon-high` | `gemini-4-neon-high` | `.cursor/agents/engineer-break.md` |
| fix | `composer-2.5-fast` | `composer-2.5-fast` | `.cursor/agents/engineer-fix.md` (break → fix at most 2 times, then back to write) |
| harden | `claude-sonnet-5-5-high` | `grok-4.7-xhigh` | `.cursor/agents/engineer-harden.md` |
| report | `claude-sonnet-5-5-high` | `composer-2.5` | `.cursor/agents/engineer-report.md` |

`models=auto`: pass no `model` to Task; each subagent runs on the chat's own model. In every profile break stays on another model family than write, so a test is not falsified by the model that wrote it.

- `MAP_GAP` (a step or oracle the spec did not verify) → return to Phase 1 with the operator for that step only, then resume.
- `PRODUCT_DEFECT` → stop cycles; draft a defect report (steps, expected, actual, evidence) and bring it to the gate.
- `BLOCKED_ENV` → check the local stack; if it is down, bring it to the operator.

## Phase 3 — Spec write-back (mandatory)

Before the gate, put into the spec what the cycles learned: locators that changed, waits and timing quirks, preconditions the spec missed, oracles that proved weak. Collect the list (step → what changed) for the gate.

## Phase 4 — Gate (the only one)

Show the operator:

- the write-back list,
- the test code and page objects,
- the final run: `results.json`, `summary.md`, screenshots and traces,
- a headed walkthrough: `pytest --headed --platform local -k <test>` (from `auto-tests/`).

Corrections go back into Phase 2 (fix or write), then Phase 3 and the gate again. The next test gets a new chat.

## Hard rules

1. Only steps and oracles the operator verified in Phase 1.
2. Never invent locators from documents alone.
3. Writes: `auto-tests/` only. Never secrets in git.
4. One test per chat; the next test gets a new chat.
