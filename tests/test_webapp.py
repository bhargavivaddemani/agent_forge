import json
from pathlib import Path

import pytest

pytest.importorskip("streamlit")
from streamlit.testing.v1 import AppTest  # noqa: E402

APP = str(Path(__file__).resolve().parent.parent / "webapp" / "app.py")
EXPENSE_REPLY = json.dumps({
    "check_2": {"answer": "no", "reason": "A receipt is attached."},
    "check_3": {"answer": "yes", "reason": "3,200 is under 5000."},
    "check_4": {"answer": "no", "reason": "The amount is not 5000 or more."},
})


@pytest.fixture(autouse=True)
def no_key(monkeypatch):
    monkeypatch.delenv("GEMINI_API_KEY", raising=False)
    monkeypatch.setattr("time.sleep", lambda s: None)


def run_app() -> AppTest:
    return AppTest.from_file(APP, default_timeout=120).run()


def button(at: AppTest, start: str):
    return next(b for b in at.button if b.label.startswith(start))


def metric(at: AppTest, label: str) -> str:
    return next(m for m in at.metric if m.label == label).value


def toggle(at: AppTest, text: str):
    return next(t for t in at.toggle if text in t.label)


def test_app_starts_without_errors():
    at = run_app()
    assert not at.exception
    assert [t.label for t in at.tabs] == ["Check a request", "Rules (Agent Forge)", "Quality checks (Agent Guard)"]


def test_manual_answers_give_a_decision_with_analysis_and_next_steps():
    at = run_app()
    toggle(at, "under 5000").set_value(True).run()
    assert not at.exception
    assert "Approved" in at.success[0].value
    assert [s.value for s in at.subheader if s.value in ("Analysis: why", "Further steps")] == ["Analysis: why", "Further steps"]


def test_ai_reads_the_description(monkeypatch):
    monkeypatch.setenv("GEMINI_API_KEY", "test")
    monkeypatch.setattr("forge.gemini.gemini_complete", lambda api_key=None: (lambda prompt: EXPENSE_REPLY))
    at = run_app()
    button(at, "Check this request").click().run()
    assert not at.exception
    assert "Approved" in at.success[0].value
    assert any("3,200 is under 5000." in str(t.value) for t in at.table)


def test_busy_ai_gives_a_friendly_message(monkeypatch):
    def busy(prompt):
        raise ConnectionError("HTTP Error 503")

    monkeypatch.setenv("GEMINI_API_KEY", "test")
    monkeypatch.setattr("forge.gemini.gemini_complete", lambda api_key=None: busy)
    at = run_app()
    button(at, "Check this request").click().run()
    assert not at.exception and "busy" in at.warning[0].value


def test_unreadable_ai_answer_gives_a_friendly_message(monkeypatch):
    monkeypatch.setenv("GEMINI_API_KEY", "test")
    monkeypatch.setattr("forge.gemini.gemini_complete", lambda api_key=None: (lambda prompt: "sorry, no json"))
    at = run_app()
    button(at, "Check this request").click().run()
    assert not at.exception and "could not read" in at.warning[0].value


def test_rules_with_no_steps_show_a_friendly_error():
    at = run_app()
    at.text_area(key="notes_expense_approval").set_value("Expert: nobody").run()
    assert not at.exception and "could not find any rules" in at.error[0].value


def test_other_process_works():
    at = run_app()
    at.sidebar.selectbox[0].select("hostel_leave_request").run()
    assert not at.exception
    assert any("exam week" in t.label for t in at.toggle)


def test_save_a_check_then_break_the_rules_and_see_a_regression():
    at = run_app()
    notes = at.text_area(key="notes_expense_approval").value
    toggle(at, "under 5000").set_value(True).run()
    button(at, "Save as a quality check").click().run()
    assert metric(at, "Passed") == "1" and metric(at, "Regressions") == "0"
    button(at, "Save results as baseline").click().run()
    broken = "\n".join(line for line in notes.splitlines() if "approve it" not in line)
    at.text_area(key="notes_expense_approval").set_value(broken).run()
    assert not at.exception
    assert metric(at, "Failed") == "1" and metric(at, "Regressions") == "1"
