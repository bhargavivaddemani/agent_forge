"""Archetypes: the common shapes a workflow can have.

The archetype is chosen by counting keywords. It decides which extra fields the
generated agent's state gets (see generator.py).
"""
from typing import NamedTuple

from .models import TaskMap

GENERIC = "generic-flow"

ARCHETYPES: dict[str, dict] = {
    "approval-flow": {
        "keywords": ("approve", "reject", "escalate", "manager"),
        "state": {"decision": "str", "reason": "str"},
        "summary": "Something is submitted, rules decide approve, reject or escalate.",
    },
    "triage-and-route": {
        "keywords": ("classif", "route", "assign", "queue", "ticket"),
        "state": {"category": "str", "assigned_to": "str"},
        "summary": "Items arrive, get a category, and are sent to the right owner.",
    },
    "intake-validate-record": {
        "keywords": ("submit", "resubmit", "regist", "create", "onboard", "welcome", "document"),
        "state": {"record": "dict[str, str]", "issues": "list[str]"},
        "summary": "Data comes in, is validated, and is stored as a new record.",
    },
}


class ArchetypeResult(NamedTuple):
    name: str
    scores: dict[str, int]


def classify(task_map: TaskMap) -> ArchetypeResult:
    text = " ".join([task_map.name] + [step.description for step in task_map.steps]).lower()
    scores = {
        name: sum(text.count(word) for word in info["keywords"])
        for name, info in ARCHETYPES.items()
    }
    best = max(scores.values())
    if best == 0:
        return ArchetypeResult(GENERIC, scores)
    winner = next(name for name, score in scores.items() if score == best)
    return ArchetypeResult(winner, scores)
