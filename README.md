# QA engineer

A demonstration of one idea: **an autotest is written from what was verified, and broken by a different model than the one that wrote it**. It is an illustration of the approach, not a product to install.

## The idea

Agents write plausible tests quickly. The usual failures are a locator invented from a document, an oracle that passes for the wrong reason, and a test that its own author declares good. One session of `/engineer` is built against those three.

| Phase | Who | What happens |
|---|---|---|
| 1. Spec | person and agent | They walk the flow in the browser together. Each step that worked is written down: the action, the locator, the oracle. The person says when the spec is final. |
| 2. Cycles | agents, unattended | write → break → fix → harden → report, one subagent per step. |
| 3. Write-back | agent | What the cycles learned (changed locators, waits, weak oracles) goes back into the spec. |
| 4. Gate | person | One review at the end: the test, the run's evidence, a headed walkthrough. |

## The rules that carry it

- **Only verified steps.** A step or an oracle the spec does not mark as verified stops the cycle with `MAP_GAP` and goes back to the person for that step only.
- **Break runs on another model family than write.** It flips the expectation to see the test go red, repeats the run to measure flakiness, and judges whether the oracle is strong enough.
- **Fix applies the break report and nothing else.** Two fix loops at most, then back to write.
- **Evidence for pass and for fail.** Every check records what was expected, what was observed and a screenshot taken at the moment of the check, not at teardown.
- **A failure has a class.** `product`, `test`, `environment` or `data`, each with its evidence. A product failure becomes a draft defect report.
- **One test per chat.**

## What is here

| Path | What |
|---|---|
| [.cursor/commands/engineer.md](.cursor/commands/engineer.md) | The command: phases, statuses, the model table |
| [.cursor/agents/](.cursor/agents/) | One brief per step: write, break, fix, harden, report |
| [.cursor/skills/](.cursor/skills/) | Test design (umbrella and leaf, evidence, failure classes) and Playwright with pytest |
| [autotests-template/](autotests-template/) | A start for the tests repository: platforms, secrets outside git, evidence per check, a reporting plugin |
| [autotests-template/specs/EXAMPLE-spec.md](autotests-template/specs/EXAMPLE-spec.md) | A synthetic spec |

```text
cd autotests-template
pip install -r requirements.txt
pytest --platform local
```

The smoke test needs no browser and no stack: it shows that a check is recorded with its evidence.

## Related

- [qa-assistant](https://github.com/heatdance/qa-assistant): explores a system and keeps a map of verified flows; a spec can start from them.
- [qa-factory](https://github.com/heatdance/qa-factory): runs the whole delivery cycle and uses these phases for its QA steps.
