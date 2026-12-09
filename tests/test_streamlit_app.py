"""Streamlit interaction checks without external services."""

import json
from pathlib import Path

from langsmith import get_tracing_context
from streamlit.testing.v1 import AppTest

from recallready.demo import runner

APP = Path(__file__).resolve().parents[1] / "streamlit_app.py"


def test_offline_demo_presents_routes_and_keeps_review_boundary(monkeypatch):
    calls = []

    def fake_demo(package, output, *, enable_a3, enable_a4):
        assert get_tracing_context()["enabled"] is False
        calls.append((package, enable_a3, enable_a4))
        output.mkdir()
        cases = []
        for route, recall in runner.DEMO_CASES.items():
            filename = route + ".json"
            (output / filename).write_text(json.dumps({
                "event_id": "12345",
                "status": "human_review",
                "a1": {"status": "validated", "result": {"base": {"facts": {
                    "uncertainties": ["Needs human review."]
                }}}},
                "a2": None if route == "human_review" else {"status": route},
                "a3": None if route == "human_review" else {"status": "planned"},
                "a4": None if route == "human_review" else {"verdict": "human_review"},
            }), encoding="utf-8")
            cases.append({
                "route": route, "recall_number": recall, "case_id": "CASE-001",
                "state_file": filename, "case_status": "human_review",
                "a1_status": "validated",
                "a2_status": "not_run_requires_A1_review" if route == "human_review" else route,
                "a3_status": "not_run" if route == "human_review" else "planned",
                "a4_verdict": "not_run" if route == "human_review" else "human_review",
            })
        return {"cases": cases}

    monkeypatch.setenv("RECALLREADY_DEVELOPMENT_PACKAGE", "/tmp/approved-demo-package")
    monkeypatch.setattr(runner, "create_demo", fake_demo)
    app = AppTest.from_file(str(APP), default_timeout=120).run()
    assert not app.exception
    assert any("offline demonstration" in item.value.lower() for item in app.info)

    app.button[0].click().run()
    assert not app.exception
    assert len(calls) == 1 and calls[0] == (Path("/tmp/approved-demo-package"), True, True)
    assert app.selectbox[0].options == [
        "H-0011-2027", "F-0818-2023", "H-1388-2026"
    ]
    assert any("human review required" in item.value.lower() for item in app.warning)
    assert len(app.tabs) == 4

    app.selectbox[0].set_value(runner.DEMO_CASES["human_review"]).run()
    assert not app.exception
    assert any("stopped before inventory matching" in item.value.lower() for item in app.markdown)
    assert len(calls) == 1


def test_failed_rerun_clears_previous_results(monkeypatch):
    def fail(*args, **kwargs):
        raise ValueError("fixture unavailable")

    monkeypatch.setattr(runner, "create_demo", fail)
    app = AppTest.from_file(str(APP), default_timeout=120).run()
    app.session_state["demo_result"] = ({"cases": []}, {})
    app.button[0].click().run()
    assert not app.exception
    assert "fixture unavailable" in app.error[0].value
    assert not app.selectbox
