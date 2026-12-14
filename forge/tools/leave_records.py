"""Leave records tool: how many leave days does a student have left?

Reads a JSON file. If the file is missing or broken it raises ConnectionError, the same
signal a real service outage would give, so the agent's retry and failure handling apply.
"""
import json
import os
from pathlib import Path

DEFAULT_PATH = Path(__file__).resolve().parents[2] / "data" / "leave_records.json"


def get_leave_days(student_id: str, path: Path | None = None) -> dict:
    source = Path(path or os.environ.get("LEAVE_RECORDS", DEFAULT_PATH))
    try:
        records = json.loads(source.read_text(encoding="utf-8"))
    except (FileNotFoundError, json.JSONDecodeError) as error:
        raise ConnectionError(f"leave records unavailable: {error}") from error
    record = records.get(student_id)
    if record is None:
        return {"known": False, "leave_days_left": 0}
    return {"known": True, **record}
