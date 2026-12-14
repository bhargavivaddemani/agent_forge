import pytest

from forge.models import END, Step, TaskMap, TaskMapError


def expense_map() -> TaskMap:
    return TaskMap(
        name="expense_approval",
        steps=[
            Step("check_receipt", "Is a receipt attached?", "check",
                 {"yes": "check_amount", "no": END}),
            Step("check_amount", "Is the amount under 5000?", "check",
                 {"yes": END, "no": "notify_manager"}),
            Step("notify_manager", "Send the claim to the manager", "action",
                 {"done": END}),
        ],
        tools=["email"],
        open_questions=["Who approves when the manager is on leave?"],
    )


def test_valid_map_passes():
    expense_map().validate()


def test_duplicate_ids_rejected():
    task_map = expense_map()
    task_map.steps.append(Step("check_receipt", "dup", "action", {"done": END}))
    with pytest.raises(TaskMapError, match="duplicate"):
        task_map.validate()


def test_dangling_outcome_rejected():
    task_map = expense_map()
    task_map.steps[2].outcomes = {"done": "nowhere"}
    with pytest.raises(TaskMapError, match="unknown step"):
        task_map.validate()


def test_unreachable_step_rejected():
    task_map = expense_map()
    task_map.steps.append(Step("orphan", "Never reached", "action", {"done": END}))
    with pytest.raises(TaskMapError, match="unreachable"):
        task_map.validate()


def test_check_needs_two_outcomes():
    task_map = expense_map()
    task_map.steps[0].outcomes = {"yes": "check_amount"}
    with pytest.raises(TaskMapError, match="at least 2"):
        task_map.validate()


def test_unknown_kind_rejected():
    task_map = expense_map()
    task_map.steps[2].kind = "dance"
    with pytest.raises(TaskMapError, match="unknown kind"):
        task_map.validate()


def test_json_round_trip():
    original = expense_map()
    restored = TaskMap.from_json(original.to_json())
    assert restored == original


def test_judge_needs_two_outcomes():
    task_map = expense_map()
    task_map.steps[0].kind = "judge"
    task_map.steps[0].outcomes = {"yes": "check_amount"}
    with pytest.raises(TaskMapError, match="judge needs at least 2"):
        task_map.validate()


def test_tool_step_needs_name_and_done_outcome():
    task_map = expense_map()
    task_map.steps[2] = Step("notify_manager", "Look up", "tool", {"done": END})
    with pytest.raises(TaskMapError, match="tool name"):
        task_map.validate()
    task_map.steps[2] = Step("notify_manager", "Look up", "tool", {"failed": END}, tool="records")
    with pytest.raises(TaskMapError, match="'done'"):
        task_map.validate()
