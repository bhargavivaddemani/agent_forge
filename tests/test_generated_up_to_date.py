from pathlib import Path

import pytest

from forge.pipeline import build

ROOT = Path(__file__).resolve().parent.parent


@pytest.mark.parametrize("sample", ["expense_approval", "it_helpdesk_ticket", "vendor_onboarding", "hostel_leave_request"])
def test_committed_generated_files_match_the_tool(sample: str, tmp_path: Path):
    text = (ROOT / "samples" / f"{sample}.txt").read_text(encoding="utf-8")
    for path in build(text, tmp_path).values():
        committed = ROOT / "generated" / path.name
        assert committed.read_text(encoding="utf-8") == path.read_text(encoding="utf-8"), (
            f"{path.name} is out of date: run python -m forge samples/{sample}.txt"
        )
