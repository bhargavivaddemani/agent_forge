from pathlib import Path

import pytest

from forge.archetypes import GENERIC, classify
from forge.extractor import extract
from forge.models import END, Step, TaskMap

SAMPLES = Path(__file__).resolve().parent.parent / "samples"


@pytest.mark.parametrize(
    "name, expected",
    [
        ("expense_approval", "approval-flow"),
        ("it_helpdesk_ticket", "triage-and-route"),
        ("vendor_onboarding", "intake-validate-record"),
        ("hostel_leave_request", "approval-flow"),
    ],
)
def test_samples_get_expected_archetype(name: str, expected: str):
    task_map = extract((SAMPLES / f"{name}.txt").read_text(encoding="utf-8"))
    assert classify(task_map).name == expected


def test_unknown_workflow_is_generic():
    task_map = TaskMap("water_plants", [Step("do_1", "Water the plants", "action", {"done": END})])
    assert classify(task_map).name == GENERIC
