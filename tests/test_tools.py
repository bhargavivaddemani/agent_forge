import json
from pathlib import Path

import pytest

from forge.demo_hostel import AGENT, main, run
from forge.judge import make_judge
from forge.tools.leave_records import get_leave_days


def test_known_student():
    assert get_leave_days("S101")["leave_days_left"] == 5


def test_unknown_student_has_no_leave():
    assert get_leave_days("S999") == {"known": False, "leave_days_left": 0}


def test_missing_file_is_a_connection_error(tmp_path: Path):
    with pytest.raises(ConnectionError):
        get_leave_days("S101", path=tmp_path / "nope.json")


def test_broken_file_is_a_connection_error(tmp_path: Path):
    bad = tmp_path / "bad.json"
    bad.write_text("{oops")
    with pytest.raises(ConnectionError):
        get_leave_days("S101", path=bad)


def tool(state):
    return get_leave_days(state["request"]["student_id"])


def request(**overrides):
    base = {"student_id": "S101", "days": 2, "reason": "wedding", "exam_week": False}
    return {**base, **overrides}


def test_demo_approves_genuine_short_leave():
    out = run(request(), make_judge(lambda p: "yes"), tool)
    assert out["result"] == "approve the leave"


def test_demo_rejects_in_exam_week():
    out = run(request(exam_week=True), make_judge(lambda p: "yes"), tool)
    assert out["result"] == "reject the leave request"


def test_demo_rejects_when_no_leave_left():
    out = run(request(student_id="S102"), make_judge(lambda p: "yes"), tool)
    assert out["trace"][-1] == "do_3"


def test_demo_calls_parents_for_long_leave():
    out = run(request(days=5), make_judge(lambda p: "yes"), tool)
    assert "do_4" in out["trace"] and out["result"] == "approve the leave"


def test_demo_sends_doubtful_reason_to_warden():
    out = run(request(reason="bored"), make_judge(lambda p: "no"), tool)
    assert out["result"].startswith("Otherwise send the request to the warden")


def test_demo_survives_a_dead_tool():
    def dead(state):
        raise ConnectionError("down")

    out = run(request(), make_judge(lambda p: "yes"), dead)
    assert out["result"] == "tool failed: leave_records"


def test_demo_cli_prints_json(capsys):
    assert main(["--student", "S101", "--days", "2", "--reason", "x", "--fake-model"]) == 0
    assert json.loads(capsys.readouterr().out)["result"] == "approve the leave"


def test_mcp_round_trip():
    pytest.importorskip("mcp")
    from forge.tools.mcp_client import mcp_leave_records

    assert mcp_leave_records({"request": {"student_id": "S103"}})["leave_days_left"] == 2


def test_missing_mcp_package_is_a_clear_setup_error(monkeypatch):
    import sys

    from forge.tools.mcp_client import mcp_leave_records

    monkeypatch.setitem(sys.modules, "mcp", None)
    with pytest.raises(RuntimeError, match="pip install -r requirements.txt"):
        mcp_leave_records({"request": {"student_id": "S101"}})
