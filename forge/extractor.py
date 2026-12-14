"""Rule-based extractor: reads expert notes and builds a TaskMap.

It reads the notes as a "decision list": rules are tried top to bottom, and the
first rule that applies decides what happens. It understands these sentence shapes:

    If <condition>, <action>.
    For <thing>, <action>.
    <Thing> go(es) to <place>.
    Look up <what> in the <tool>.

A condition ending in "(ask the model)" is answered by a language model instead of a rule.
Everything else becomes a plain action step. Lines about tools or doubts are
collected separately. See DECISIONS.md (Decisions 7 and 8).
"""
import re
from dataclasses import dataclass

from .models import END, Step, TaskMap

KNOWN_TOOLS = ("email", "finance system", "ticketing system", "knowledge base", "leave records")
JUDGE_MARK = re.compile(r"\s*\(ask the model\)", re.IGNORECASE)
TERMINAL_WORDS = ("approve", "reject", "close", "assign", "create", "resubmit", "route")
DOUBT_PREFIXES = ("not sure", "not clear", "open question")

IF_RE = re.compile(r"^if (?P<cond>.+?), (?P<act>.+)$", re.IGNORECASE)
FOR_RE = re.compile(r"^for (?P<cond>.+?), (?P<act>.+)$", re.IGNORECASE)
GO_RE = re.compile(r"^(?P<cond>.+?) (?:always )?go(?:es)? to (?P<place>.+)$", re.IGNORECASE)
LOOK_RE = re.compile(r"^look up (?P<what>.+?) (?:in|using|from) (?:the )?(?P<tool>.+)$", re.IGNORECASE)


class ExtractionError(ValueError):
    """Raised when the notes cannot be turned into a task map."""


@dataclass
class _Item:
    condition: str | None
    action: str
    judge: bool = False
    tool: str = ""


def _slug(text: str) -> str:
    return re.sub(r"[^a-z0-9]+", "_", text.lower()).strip("_") or "workflow"


def _strip_parens(text: str) -> str:
    return re.sub(r"\s*\([^)]*\)", "", text).strip()


def _clean_question(line: str) -> str:
    cleaned = re.sub(r"^open question:\s*", "", line, flags=re.IGNORECASE).strip()
    return cleaned[0].upper() + cleaned[1:]


def _condition(raw: str) -> tuple[str, bool]:
    judge = bool(JUDGE_MARK.search(raw))
    return _strip_parens(JUDGE_MARK.sub("", raw)), judge


def _parse_item(line: str) -> _Item:
    sentence = line.strip().rstrip(".")
    match = LOOK_RE.match(sentence)
    if match:
        return _Item(None, f"Look up {match['what'].strip()}", tool=_slug(match["tool"]))
    for pattern in (IF_RE, FOR_RE):
        match = pattern.match(sentence)
        if match:
            condition, judge = _condition(match["cond"])
            return _Item(condition, match["act"].strip(), judge=judge)
    match = GO_RE.match(sentence)
    if match:
        return _Item(_strip_parens(match["cond"]), f"route to {match['place'].strip()}")
    return _Item(None, sentence)


def _parse_lines(text: str) -> tuple[str, list[_Item], list[str]]:
    name = "workflow"
    items: list[_Item] = []
    questions: list[str] = []
    for raw in text.splitlines():
        line = raw.strip()
        lower = line.lower()
        if not line or lower.startswith(("expert:", "we use")):
            continue
        if lower.startswith("discovery session:"):
            name = _slug(line.split(":", 1)[1])
        elif lower.startswith(DOUBT_PREFIXES):
            questions.append(_clean_question(line))
        else:
            items.append(_parse_item(line))
    return name, items, questions


def _is_terminal(action: str) -> bool:
    lower = action.lower()
    return any(word in lower for word in TERMINAL_WORDS)


def _entry(items: list[_Item], index: int) -> str:
    """Id of the first step of item `index` (0-based), or END after the last item."""
    if index >= len(items):
        return END
    prefix = "check" if items[index].condition else "do"
    return f"{prefix}_{index + 1}"


def extract(text: str) -> TaskMap:
    name, items, questions = _parse_lines(text)
    if not items:
        raise ExtractionError("no workflow steps found in the notes")
    steps: list[Step] = []
    for index, item in enumerate(items):
        number = index + 1
        after = _entry(items, index + 1)
        if item.condition:
            kind, label = ("judge", "Judge") if item.judge else ("check", "Check")
            steps.append(Step(f"check_{number}", f"{label}: {item.condition}", kind,
                              {"yes": f"do_{number}", "no": after}))
            target = END if _is_terminal(item.action) else after
            steps.append(Step(f"do_{number}", item.action, "action", {"done": target}))
        elif item.tool:
            steps.append(Step(f"do_{number}", item.action, "tool",
                              {"done": after, "failed": END}, tool=item.tool))
        else:
            steps.append(Step(f"do_{number}", item.action, "action", {"done": after}))
    lowered = text.lower()
    tools = [tool for tool in KNOWN_TOOLS if tool in lowered]
    task_map = TaskMap(name=name, steps=steps, tools=tools, open_questions=questions)
    task_map.validate()
    return task_map
