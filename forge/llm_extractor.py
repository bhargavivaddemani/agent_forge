"""Optional LLM extractor (experimental).

`extract_with_llm` takes any function `complete(prompt) -> str`, so tests can use a
fake model. `anthropic_complete` builds a real one (needs `pip install anthropic`
and the ANTHROPIC_API_KEY environment variable).
"""
import json
import os
import re
from collections.abc import Callable

from .extractor import ExtractionError
from .models import TaskMap

PROMPT = """You turn an expert's workflow notes into JSON.
Return ONLY JSON with this shape:
{"name": "snake_case_name",
 "steps": [{"id": "check_1", "description": "...", "kind": "check",
            "outcomes": {"yes": "<step id or END>", "no": "<step id or END>"}},
           {"id": "do_1", "description": "...", "kind": "action",
            "outcomes": {"done": "<step id or END>"}}],
 "tools": ["..."], "open_questions": ["..."]}
Step kinds: "check" (a rule decides), "judge" (a language model decides yes or no), "action",
and "tool" (add a "tool" field with a snake_case name; outcomes "done" and "failed").
Rules: a check or judge has at least two outcomes; an action has one outcome named "done";
every outcome points to a step id or END; the first step is the start of the workflow.

Notes:
{notes}
"""


def _strip_fences(reply: str) -> str:
    return re.sub(r"^```(?:json)?\s*|\s*```$", "", reply.strip())


def extract_with_llm(text: str, complete: Callable[[str], str], retries: int = 1) -> TaskMap:
    prompt = PROMPT.replace("{notes}", text)
    last_error: Exception | None = None
    for _ in range(retries + 1):
        reply = complete(prompt)
        try:
            return TaskMap.from_json(_strip_fences(reply))
        except (ValueError, KeyError, TypeError) as error:  # bad JSON or invalid task map
            last_error = error
            prompt += f"\n\nYour last answer was rejected: {error}. Return corrected JSON only."
    raise ExtractionError(f"model did not return a valid task map: {last_error}")


def anthropic_complete(model: str | None = None) -> Callable[[str], str]:
    try:
        import anthropic
    except ImportError as error:
        raise ExtractionError("install the SDK first: pip install anthropic") from error
    client = anthropic.Anthropic()
    model_name = model or os.environ.get("FORGE_MODEL", "claude-sonnet-5-5")

    def complete(prompt: str) -> str:
        message = client.messages.create(
            model=model_name, max_tokens=2000, messages=[{"role": "user", "content": prompt}]
        )
        return "".join(block.text for block in message.content if block.type == "text")

    return complete


def anthropic_extractor(model: str | None = None) -> Callable[[str], TaskMap]:
    complete = anthropic_complete(model)
    return lambda text: extract_with_llm(text, complete)
