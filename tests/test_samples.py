from pathlib import Path

import pytest

SAMPLES = Path(__file__).resolve().parent.parent / "samples"
NAMES = ["expense_approval", "it_helpdesk_ticket", "vendor_onboarding", "hostel_leave_request"]


@pytest.mark.parametrize("name", NAMES)
def test_sample_exists_and_has_content(name: str):
    path = SAMPLES / f"{name}.txt"
    assert path.exists()
    lines = [line for line in path.read_text(encoding="utf-8").splitlines() if line.strip()]
    assert len(lines) >= 6
