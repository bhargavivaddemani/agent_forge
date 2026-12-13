"""Markdown report: task map, archetype, where each fact should live, open questions."""
import re

from .archetypes import ArchetypeResult
from .models import TaskMap

ONTOLOGY_WORDS = ("classif", "categor", "type of", "kind of", "tickets")
RAG_WORDS = ("knowledge base", "policy", "document", "handbook", "guide")


def place_fact(text: str) -> tuple[str, str]:
    """Heuristic: should a fact live in an ontology, a RAG index, or the prompt?"""
    lower = text.lower()
    if any(word in lower for word in RAG_WORDS):
        return "RAG", "Large text that changes; retrieve it at run time instead of copying it into a prompt."
    if any(word in lower for word in ONTOLOGY_WORDS):
        return "ontology", "A fixed set of categories; model it once so every agent uses the same terms."
    if re.search(r"\d", lower):
        return "prompt", "A small rule with a number; keep it in the prompt or config so it is easy to change."
    return "prompt", "A short, stable instruction; the prompt is enough."


def build_report(task_map: TaskMap, archetype: ArchetypeResult) -> str:
    checks = [step for step in task_map.steps if step.kind == "check"]
    lines = [
        f"# Workflow report: {task_map.name}",
        "",
        f"- Steps: {len(task_map.steps)} ({len(checks)} decisions)",
        f"- Tools mentioned: {', '.join(task_map.tools) or 'none'}",
        f"- Archetype: **{archetype.name}**",
        "",
        "## Archetype scores",
        "",
        "| Archetype | Score |",
        "|---|---|",
    ]
    lines += [f"| {name} | {score} |" for name, score in archetype.scores.items()]
    lines += ["", "## Task map", "", "| Step | Kind | Description | Outcomes |", "|---|---|---|---|"]
    for step in task_map.steps:
        outcomes = ", ".join(f"{label} -> {target}" for label, target in step.outcomes.items())
        lines.append(f"| {step.id} | {step.kind} | {step.description} | {outcomes} |")
    lines += [
        "",
        "## Where each fact should live",
        "",
        "Heuristic suggestion, to be reviewed by a person.",
        "",
        "| Step | Place | Why |",
        "|---|---|---|",
    ]
    for step in task_map.steps:
        place, reason = place_fact(step.description)
        lines.append(f"| {step.id} | {place} | {reason} |")
    lines += ["", "## Open questions for the expert", ""]
    lines += [f"- {question}" for question in task_map.open_questions] or ["- none"]
    return "\n".join(lines) + "\n"
