"""Reporting plugin: per-test outcome and evidence to reports/<platform>-<stamp>/results.json and summary.md;
reports/latest.txt names the last report folder (the report step reads it)."""

from __future__ import annotations

import json
import re
import shutil
import subprocess
import time
from datetime import datetime, timezone
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]


def _marker(item: pytest.Item, name: str) -> str:
    m = item.get_closest_marker(name)
    return m.args[0] if m and m.args else ""


def pytest_configure(config: pytest.Config) -> None:
    config._qa_started = time.time()  # type: ignore[attr-defined]
    config._qa_tests = []  # type: ignore[attr-defined]


@pytest.hookimpl(hookwrapper=True)
def pytest_runtest_makereport(item: pytest.Item, call: pytest.CallInfo):
    outcome = yield
    report = outcome.get_result()
    if report.when != "call" and not (report.when == "setup" and report.failed):
        return
    tests = getattr(item.config, "_qa_tests", None)
    if tests is None:
        return
    tests.append({
        "name": item.nodeid,
        "outcome": "blocked" if report.when == "setup" and report.failed else report.outcome,
        "drivers": ["web"] if "page" in getattr(item, "fixturenames", ()) else [],
        "area": _marker(item, "area"),
        "scenario": _marker(item, "scenario"),
        "title": _marker(item, "title"),
        "duration_s": getattr(report, "duration", 0),
        "evidence": next((v for k, v in item.user_properties if k == "evidence"), {}),
        "message": report.longreprtext[-2000:] if report.failed else "",
    })


def _summary(r: dict) -> str:
    c = r["counts"]
    verdict = (f"Pass. {c['passed']} of {c['total']} passed." if r["result"] == "pass"
               else f"Fail. {c['failed']} failed, {c['blocked']} blocked of {c['total']}.")
    lines = ["# Test run", "", f"Platform {r['platform']} · build {r['build'] or '-'} · {r['started_at']}", "", verdict, "",
             "| Test / check | Result |", "|---|---|"]
    for t in r["tests"]:
        lines.append(f"| **{t.get('scenario') or t['name'].split('::')[-1]}** | {t['outcome']} |")
        for ch in (t.get("evidence") or {}).get("checks") or []:
            obs = f": {ch['observed']}" if ch.get("outcome") == "failed" and ch.get("observed") else ""
            lines.append(f"| &nbsp;&nbsp;{ch.get('title') or '-'} | {ch.get('outcome')}{obs} |")
    return "\n".join(lines) + "\n"


def pytest_sessionfinish(session: pytest.Session, exitstatus: int) -> None:
    config = session.config
    if config.option.collectonly:
        return
    platform = config.getoption("--platform", default="") or ""
    tests = getattr(config, "_qa_tests", [])
    started = getattr(config, "_qa_started", time.time())
    out = ROOT / "reports" / f"{platform or 'unknown'}-{datetime.now(timezone.utc).strftime('%Y%m%dT%H%M%SZ')}"
    out.mkdir(parents=True, exist_ok=True)
    for t in tests:   # screenshots and traces exist only after fixture teardown, so they are collected here
        ev = t["evidence"]
        src = Path(ev.get("dir", ""))
        dst = out / "evidence" / re.sub(r"[^\w.-]+", "-", t["name"].split("::")[-1]).strip("-")
        dst.mkdir(parents=True, exist_ok=True)
        if ev.get("dir") and src.is_dir():
            for f in src.iterdir():
                if f.is_file():
                    shutil.copy2(f, dst / f.name)
        ev["dir"] = dst.relative_to(out).as_posix()
        ev["files"] = sorted(f"{ev['dir']}/{f.name}" for f in dst.iterdir())
    counts = {k: sum(1 for t in tests if t["outcome"] == k) for k in ("passed", "failed", "skipped", "blocked")}
    counts["total"] = len(tests)
    rev = subprocess.run(["git", "rev-parse", "--short", "HEAD"], cwd=ROOT, capture_output=True, text=True).stdout.strip()
    r = {"platform": platform, "build": config.getoption("--build", default="") or "",
         "started_at": datetime.fromtimestamp(started, tz=timezone.utc).isoformat(),
         "duration_s": round(time.time() - started, 3), "tests_revision": rev,
         "result": "fail" if counts["failed"] or (counts["blocked"] and not counts["passed"]) else "pass",
         "counts": counts, "tests": tests}
    (out / "results.json").write_text(json.dumps(r, indent=2), encoding="utf-8")
    (out / "summary.md").write_text(_summary(r), encoding="utf-8")
    (ROOT / "reports" / "latest.txt").write_text(out.name, encoding="utf-8")
