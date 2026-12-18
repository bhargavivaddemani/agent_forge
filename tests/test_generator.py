import importlib.util
from pathlib import Path

import pytest

from forge.archetypes import classify
from forge.extractor import extract
from forge.generator import generate_agent

SAMPLES = Path(__file__).resolve().parent.parent / "samples"


def load_generated(tmp_path: Path, sample: str):
    task_map = extract((SAMPLES / f"{sample}.txt").read_text(encoding="utf-8"))
    source = generate_agent(task_map, classify(task_map).name)
    path = tmp_path / f"{task_map.name}.py"
    path.write_text(source, encoding="utf-8")
    spec = importlib.util.spec_from_file_location(task_map.name, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module, source


def test_generated_expense_agent_runs(tmp_path: Path):
    module, _ = load_generated(tmp_path, "expense_approval")
    out = module.app.invoke({"answers": {"check_2": "no", "check_3": "yes"}})
    assert out["result"] == "approve it"
    assert out["trace"] == ["do_1", "check_2", "check_3", "do_3"]


def test_checks_default_to_no(tmp_path: Path):
    module, _ = load_generated(tmp_path, "expense_approval")
    out = module.app.invoke({"answers": {}})
    assert out["trace"][-1] == "do_5"


def test_archetype_fields_are_in_state(tmp_path: Path):
    _, source = load_generated(tmp_path, "it_helpdesk_ticket")
    assert "category: str" in source and "assigned_to: str" in source


def invoke_hostel(tmp_path, state, setup=None):
    module, _ = load_generated(tmp_path, "hostel_leave_request")
    if setup:
        setup(module)
    return module.app.invoke(state)


def test_tool_down_ends_gracefully(tmp_path: Path):
    out = invoke_hostel(tmp_path, {"tools_down": ["leave_records"]})
    assert out["result"] == "tool failed: leave_records"
    assert out["trace"] == ["do_1"]
    assert "leave_records is down" in out["tool_error"]


def test_tool_is_retried_until_it_works(tmp_path: Path):
    calls = []

    def flaky(state):
        calls.append(1)
        if len(calls) < 3:
            raise ConnectionError("blip")
        return {"leave_days_left": 4}

    out = invoke_hostel(tmp_path, {"answers": {"check_5": "yes"}},
                        lambda m: m.TOOLS.update(leave_records=flaky))
    assert len(calls) == 3
    assert out["facts"]["leave_records"] == {"leave_days_left": 4}
    assert out["result"] == "approve the leave"


def test_tool_gives_up_after_three_attempts(tmp_path: Path):
    calls = []

    def always_down(state):
        calls.append(1)
        raise TimeoutError("slow")

    out = invoke_hostel(tmp_path, {}, lambda m: m.TOOLS.update(leave_records=always_down))
    assert len(calls) == 3 and out["result"] == "tool failed: leave_records"


def test_other_tool_errors_are_not_hidden(tmp_path: Path):
    def buggy(state):
        raise ValueError("bug in the tool")

    with pytest.raises(ValueError):
        invoke_hostel(tmp_path, {}, lambda m: m.TOOLS.update(leave_records=buggy))


def test_judge_hook_receives_the_question(tmp_path: Path):
    seen = []

    def judge(step_id, question, state):
        seen.append((step_id, question))
        return "yes"

    out = invoke_hostel(tmp_path, {}, lambda m: setattr(m, "JUDGE", judge))
    assert seen == [("check_5", "the reason sounds genuine")]
    assert out["result"] == "approve the leave"


def test_rules_hook_replaces_the_answer_lookup(tmp_path: Path):
    def setup(module):
        module.TOOLS["leave_records"] = lambda state: {"leave_days_left": 0}
        module.RULES["check_3"] = lambda s: s["facts"]["leave_records"]["leave_days_left"] <= 0

    out = invoke_hostel(tmp_path, {}, setup)
    assert out["result"] == "reject the leave request"
    assert out["trace"][-1] == "do_3"
