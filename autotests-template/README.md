# Autotests (template)

A start for an autotests repository. Copy it to `auto-tests/` and give it its own git.

```powershell
pip install -r requirements.txt
python -m playwright install chromium
copy secrets.example.json secrets.json      # then fill the users; passwords from env variables
pytest --platform local
```

## What the pipeline relies on

A repo of another shape works as long as it keeps these:

| The pipeline does | The repo gives |
|---|---|
| runs `pytest --platform local <files>` from the repo root | a `--platform` option; `local` = the local stack (`platforms.json`) |
| writes the tests of a piece of work to `tests/experiments/<key>/test_<story>_*.py`, marked `local_only` | the marker `local_only`: run only with `--platform local` |
| checks each test records its expectations with `reporting.evidence.check` | `reporting/evidence.py` and the `evidence` fixture (a screenshot at each UI check) |
| reads `reports/latest.txt`, then `results.json` and `summary.md` of that folder | the reporting plugin (`pytest.ini` loads it); `summary.md` has a line that starts with `Pass` or `Fail` |
| moves a pack to `tests/regression/<key>/` with `pack.json` | `--suite smoke|regression` and `--pack KEY` (`conftest.py` reads `pack.json`) |

Secrets stay in `secrets.json` (gitignored) or env variables; never in git, never in a report.

## Layout

- `conftest.py`: platforms, secrets, suites and packs, evidence.
- `reporting/`: `evidence.check` and the plugin that writes `reports/<platform>-<stamp>/`.
- `pages/`: page objects (role + visible text locators).
- `specs/`: the specs `/engineer` agrees with you.
- `tests/experiments/`: the tests of a piece of work while it is written; `tests/regression/`: promoted packs.
