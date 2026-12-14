from pathlib import Path

import pytest

from forge.extractor import ExtractionError, extract

SAMPLES = Path(__file__).resolve().parent.parent / "samples"


def load(name: str) -> str:
    return (SAMPLES / f"{name}.txt").read_text(encoding="utf-8")


@pytest.mark.parametrize("name", ["expense_approval", "it_helpdesk_ticket", "vendor_onboarding", "hostel_leave_request"])
def test_samples_give_valid_task_maps(name: str):
    task_map = extract(load(name))
    task_map.validate()
    assert task_map.open_questions


def test_expense_details():
    task_map = extract(load("expense_approval"))
    assert task_map.name == "expense_claim_approval"
    assert [s.id for s in task_map.steps if s.kind == "check"] == ["check_2", "check_3", "check_4"]
    assert task_map.tools == ["email", "finance system"]
    assert task_map.open_questions == ["Not sure what happens when the manager is on leave."]
    by_id = {s.id: s for s in task_map.steps}
    assert by_id["do_3"].description == "approve it"
    assert by_id["do_3"].outcomes == {"done": "END"}          # approving ends the flow
    assert by_id["do_4"].outcomes == {"done": "do_5"}         # sending to manager continues


def test_go_to_sentence_becomes_route_step():
    task_map = extract(load("it_helpdesk_ticket"))
    by_id = {s.id: s for s in task_map.steps}
    assert by_id["check_2"].description == "Check: Access tickets"
    assert by_id["do_2"].description == "route to the identity team"


def test_open_question_prefix_is_cleaned():
    task_map = extract(load("vendor_onboarding"))
    assert task_map.open_questions == ["How long do we keep rejected vendor records?"]


def test_empty_notes_rejected():
    with pytest.raises(ExtractionError):
        extract("Discovery session: nothing\nExpert: nobody\n")


def test_hostel_has_tool_and_judge_steps():
    task_map = extract(load("hostel_leave_request"))
    by_id = {s.id: s for s in task_map.steps}
    assert by_id["do_1"].kind == "tool" and by_id["do_1"].tool == "leave_records"
    assert by_id["do_1"].outcomes == {"done": "check_2", "failed": "END"}
    assert by_id["check_5"].kind == "judge"
    assert by_id["check_5"].description == "Judge: the reason sounds genuine"
    assert "leave records" in task_map.tools
