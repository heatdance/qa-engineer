"""Evidence of a check at the moment it is made.

`check(evidence, title, fn)` runs one leaf check and records it under evidence['checks']: its outcome, what was
observed (the text `fn` returns, e.g. a console reply or an API response, or the failure) and, when the test's page
shows something, a screenshot taken right after the check (`check-NN.png`). A console or API check gives no
screenshot: its evidence is the observed text (`shot=False` forces that in a UI test too).

The `evidence` fixture binds the test's page here, so the tests do not pass it. Why: one screenshot at teardown shows
the screen after the cleanup (or a blank page for a test that never opened one), not what was checked.
"""

from __future__ import annotations

from pathlib import Path

_pages: dict[int, object] = {}


def bind(evidence: dict, page) -> None:
    _pages[id(evidence)] = page


def unbind(evidence: dict) -> None:
    _pages.pop(id(evidence), None)


def shows_something(page) -> bool:
    try:
        return bool(page) and page.url not in ("", "about:blank")
    except Exception:  # a closed page
        return False


def check(evidence: dict, title: str, fn, failures: list | None = None, shot: bool | None = None):
    """One leaf check; soft when a failures list is given, hard otherwise. Returns what fn returned."""
    rec = {"title": title, "outcome": "passed", "observed": ""}
    evidence.setdefault("checks", []).append(rec)
    err = None
    try:
        got = fn()
        if isinstance(got, str) and got.strip():
            rec["observed"] = got.strip()[-400:]
    except Exception as exc:  # noqa: BLE001 - recorded, then raised or collected
        err, got = exc, None
        rec["outcome"] = "failed"
        rec["observed"] = (str(exc).strip().splitlines() or [repr(exc)])[-1][:300]
    page = _pages.get(id(evidence))
    if shot is not False and shows_something(page) and evidence.get("dir"):
        name = f"check-{len(evidence['checks']):02d}.png"
        try:
            Path(evidence["dir"]).mkdir(parents=True, exist_ok=True)
            page.screenshot(path=str(Path(evidence["dir"]) / name))
            rec["shot"] = name
        except Exception as e:  # a screenshot never hides the check
            rec["shot_error"] = str(e)[:200]
    if err is not None:
        if failures is None:
            raise err
        failures.append(f"{title}: {rec['observed']}")
    return got
