"""Data models for Agent Forge.

A TaskMap is the structured form of a workflow that a domain expert described
in plain text. Every later stage (archetype classifier, code generator,
decision log) reads this one structure, so it is validated strictly.
"""
from __future__ import annotations

import json
from dataclasses import asdict, dataclass, field

END = "END"
STEP_KINDS = {"check", "judge", "action", "tool"}


class TaskMapError(ValueError):
    """Raised when a task map is inconsistent."""


@dataclass
class Step:
    """One step of a workflow.

    kind="check":  a rule looks at the data and picks one of several outcomes.
    kind="judge":  like a check, but a language model answers yes or no.
    kind="action": does something, then moves on (single outcome, "done").
    kind="tool":   calls a tool; outcomes are "done" and optionally "failed".
    outcomes maps an outcome label to the next step id, or to END.
    """

    id: str
    description: str
    kind: str
    outcomes: dict[str, str] = field(default_factory=dict)
    tool: str = ""


@dataclass
class TaskMap:
    name: str
    steps: list[Step]
    tools: list[str] = field(default_factory=list)
    open_questions: list[str] = field(default_factory=list)

    def validate(self) -> None:
        if not self.steps:
            raise TaskMapError("task map has no steps")
        ids = [step.id for step in self.steps]
        if len(ids) != len(set(ids)):
            raise TaskMapError("duplicate step ids")
        known = set(ids) | {END}
        for step in self.steps:
            if step.kind not in STEP_KINDS:
                raise TaskMapError(f"step {step.id}: unknown kind {step.kind!r}")
            if not step.outcomes:
                raise TaskMapError(f"step {step.id}: no outcomes")
            if step.kind in ("check", "judge") and len(step.outcomes) < 2:
                raise TaskMapError(f"step {step.id}: a {step.kind} needs at least 2 outcomes")
            if step.kind == "tool":
                if not step.tool:
                    raise TaskMapError(f"step {step.id}: a tool step needs a tool name")
                if "done" not in step.outcomes:
                    raise TaskMapError(f"step {step.id}: a tool step needs a 'done' outcome")
            for label, target in step.outcomes.items():
                if target not in known:
                    raise TaskMapError(
                        f"step {step.id}: outcome {label!r} points to unknown step {target!r}"
                    )
        unreachable = set(ids) - self._reachable_ids()
        if unreachable:
            raise TaskMapError(f"unreachable steps: {sorted(unreachable)}")

    def _reachable_ids(self) -> set[str]:
        by_id = {step.id: step for step in self.steps}
        seen: set[str] = set()
        stack = [self.steps[0].id]
        while stack:
            current = stack.pop()
            if current in seen or current == END:
                continue
            seen.add(current)
            stack.extend(by_id[current].outcomes.values())
        return seen

    def to_json(self) -> str:
        return json.dumps(asdict(self), indent=2)

    @classmethod
    def from_json(cls, text: str) -> TaskMap:
        data = json.loads(text)
        task_map = cls(
            name=data["name"],
            steps=[Step(**raw) for raw in data["steps"]],
            tools=data.get("tools", []),
            open_questions=data.get("open_questions", []),
        )
        task_map.validate()
        return task_map
