from pathlib import Path

import pytest

pytest.importorskip("streamlit")
from streamlit.testing.v1 import AppTest  # noqa: E402

APP = str(Path(__file__).resolve().parent.parent / "webapp" / "app.py")


def run_app() -> AppTest:
    return AppTest.from_file(APP, default_timeout=30).run()


def test_app_starts_without_errors():
    at = run_app()
    assert not at.exception
    assert [t.label for t in at.tabs] == ["1. Steps found", "2. The agent it wrote", "3. Try the agent"]


def test_toggling_an_answer_changes_the_result():
    at = run_app()
    first = at.success[0].value
    at.toggle[0].set_value(True).run()
    assert not at.exception
    assert at.success[0].value != first


def test_notes_with_no_steps_show_a_friendly_error():
    at = run_app()
    at.text_area[0].set_value("Expert: nobody").run()
    assert not at.exception
    assert "could not find any steps" in at.error[0].value


def test_choosing_another_example_works():
    at = run_app()
    at.selectbox[0].select("hostel_leave_request").run()
    assert not at.exception
    labels = [t.label for t in at.toggle]
    assert any("exam week" in label for label in labels)
    assert any(c.label.startswith("Pretend leave_records") for c in at.checkbox)
