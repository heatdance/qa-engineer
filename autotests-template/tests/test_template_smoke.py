"""Shows the shape of a test; delete it once your own tests are here. No browser, no stack: it only proves
the plugin and the evidence check work (`pytest --platform local`)."""

from reporting.evidence import check


def test_evidence_check_records(platform):
    ev: dict = {}
    check(ev, "the platform has a shop address", lambda: platform.get("shop", ""), shot=False)
    assert ev["checks"][0]["outcome"] == "passed"
