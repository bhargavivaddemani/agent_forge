import json

import pytest

from forge.extractor import ExtractionError
from forge.llm_extractor import extract_with_llm

GOOD = json.dumps({
    "name": "demo",
    "steps": [
        {"id": "check_1", "description": "Is it ok?", "kind": "check",
         "outcomes": {"yes": "do_1", "no": "END"}},
        {"id": "do_1", "description": "Do it", "kind": "action", "outcomes": {"done": "END"}},
    ],
    "tools": [],
    "open_questions": [],
})


def test_valid_reply_is_accepted():
    assert extract_with_llm("notes", lambda prompt: GOOD).name == "demo"


def test_fenced_reply_is_accepted():
    assert extract_with_llm("notes", lambda prompt: f"```json\n{GOOD}\n```").name == "demo"


def test_bad_reply_is_retried_once_with_the_error():
    prompts: list[str] = []

    def fake(prompt: str) -> str:
        prompts.append(prompt)
        return "not json" if len(prompts) == 1 else GOOD

    assert extract_with_llm("notes", fake).name == "demo"
    assert len(prompts) == 2 and "rejected" in prompts[1]


def test_gives_up_after_retries():
    with pytest.raises(ExtractionError):
        extract_with_llm("notes", lambda prompt: "still not json")
