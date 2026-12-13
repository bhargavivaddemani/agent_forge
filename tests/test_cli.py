from pathlib import Path

from forge.cli import main

SAMPLES = Path(__file__).resolve().parent.parent / "samples"


def test_cli_writes_three_files(tmp_path: Path):
    code = main([str(SAMPLES / "expense_approval.txt"), "--out", str(tmp_path)])
    assert code == 0
    names = sorted(p.name for p in tmp_path.iterdir())
    assert names == [
        "expense_claim_approval.py",
        "expense_claim_approval.report.md",
        "expense_claim_approval.taskmap.json",
    ]


def test_cli_fails_cleanly_on_empty_notes(tmp_path: Path):
    notes = tmp_path / "empty.txt"
    notes.write_text("Expert: nobody\n", encoding="utf-8")
    assert main([str(notes), "--out", str(tmp_path / "out")]) == 1
