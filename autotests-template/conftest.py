"""Root conftest of the autotests: platforms, secrets, suites and packs, evidence. The pipeline relies on it
(see README.md, "What the pipeline relies on")."""

from __future__ import annotations

import json
import os
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent
PLATFORMS_PATH = ROOT / "platforms.json"
SECRETS_PATH = ROOT / "secrets.json"
REGRESSION_ROOT = ROOT / "tests" / "regression"


def pytest_addoption(parser: pytest.Parser) -> None:
    parser.addoption("--platform", default=None, help="a key of platforms.json, e.g. local (required)")
    parser.addoption("--build", default="", help="optional build/version label for the report")
    parser.addoption("--suite", default="smoke", choices=("smoke", "regression"),
                     help="smoke (default): everything except regression packs; regression: only promoted packs")
    parser.addoption("--pack", action="append", default=[],
                     help="with --suite regression: only the pack of this KEY (repeat or comma-separate)")


def pytest_configure(config: pytest.Config) -> None:
    config.addinivalue_line("markers", "local_only: runs only on --platform local")
    config.addinivalue_line("markers", "regression: a promoted pack test; only with --suite regression")
    config.addinivalue_line("markers", "pack(key): the KEY of the piece of work the regression test came from")


def _pack_key(item: pytest.Item) -> str | None:
    """A test under tests/regression/<folder>/ belongs to the pack named in <folder>/pack.json (written on promotion)."""
    try:
        rel = Path(str(item.path)).resolve().relative_to(REGRESSION_ROOT)
    except ValueError:
        return None
    meta = REGRESSION_ROOT / rel.parts[0] / "pack.json"
    return json.loads(meta.read_text(encoding="utf-8")).get("key") if meta.is_file() else None


def pytest_collection_modifyitems(config: pytest.Config, items: list[pytest.Item]) -> None:
    suite = config.getoption("--suite")
    packs = {p.strip().lower() for raw in config.getoption("--pack") for p in raw.split(",") if p.strip()}
    if packs and suite != "regression":
        raise pytest.UsageError("--pack goes with --suite regression")
    keep, dropped = [], []
    for item in items:
        key = _pack_key(item)
        if key:
            item.add_marker(pytest.mark.regression)
            item.add_marker(pytest.mark.pack(key))
        ok = bool(key) and (not packs or key.lower() in packs) if suite == "regression" else not key
        (keep if ok else dropped).append(item)
    if dropped:
        config.hook.pytest_deselected(items=dropped)
        items[:] = keep
    if (config.getoption("--platform") or "") != "local":
        skip = pytest.mark.skip(reason="local_only: use --platform local")
        for item in items:
            if item.get_closest_marker("local_only"):
                item.add_marker(skip)


@pytest.fixture(scope="session")
def platform(request: pytest.FixtureRequest) -> dict:
    key = request.config.getoption("--platform")
    platforms = json.loads(PLATFORMS_PATH.read_text(encoding="utf-8"))
    if not key or key not in platforms:
        pytest.fail(f"Pass --platform with one of {list(platforms)}")
    return {**platforms[key], "id": key, "build": request.config.getoption("--build") or ""}


@pytest.fixture(scope="session")
def secrets(platform: dict) -> dict:
    """The platform's users from secrets.json (gitignored). A password comes from the env variable the user names
    (password_env) or from the file itself; it never goes to git or to a report."""
    if not SECRETS_PATH.is_file():
        pytest.fail(f"Missing {SECRETS_PATH}: copy secrets.example.json and fill the users")
    site = dict(json.loads(SECRETS_PATH.read_text(encoding="utf-8")).get(platform["id"]) or {})
    for role, user in list(site.items()):
        if isinstance(user, dict) and not user.get("password") and user.get("password_env"):
            site[role] = {**user, "password": os.environ.get(user["password_env"], "")}
    return site


@pytest.fixture
def evidence(request: pytest.FixtureRequest, output_path: str, page) -> dict:
    """Per-test evidence; the reporting plugin copies it to results.json. Each `reporting.evidence.check` takes its own
    screenshot when the page shows something; the end state (outcome.png) is kept too, unless no page was opened."""
    from reporting import evidence as evm

    ev: dict = {"dir": str(output_path)}
    request.node.user_properties.append(("evidence", ev))
    evm.bind(ev, page)
    yield ev
    evm.unbind(ev)
    if not evm.shows_something(page):
        ev["outcome_shot"] = "none: the test opened no page"
        return
    try:
        Path(output_path).mkdir(parents=True, exist_ok=True)
        page.screenshot(path=str(Path(output_path) / "outcome.png"))
    except Exception as e:  # a screenshot never hides the test result
        ev["screenshot_error"] = str(e)[:200]
