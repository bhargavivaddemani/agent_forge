"""Ties the stages together: notes -> task map -> archetype -> agent + report."""
from collections.abc import Callable
from pathlib import Path

from .archetypes import classify
from .extractor import extract
from .generator import generate_agent
from .models import TaskMap
from .report import build_report


def build(
    text: str,
    out_dir: Path,
    extractor: Callable[[str], TaskMap] = extract,
) -> dict[str, Path]:
    task_map = extractor(text)
    archetype = classify(task_map)
    out_dir.mkdir(parents=True, exist_ok=True)
    paths = {
        "taskmap": out_dir / f"{task_map.name}.taskmap.json",
        "agent": out_dir / f"{task_map.name}.py",
        "report": out_dir / f"{task_map.name}.report.md",
    }
    paths["taskmap"].write_text(task_map.to_json() + "\n", encoding="utf-8")
    paths["agent"].write_text(generate_agent(task_map, archetype.name), encoding="utf-8")
    paths["report"].write_text(build_report(task_map, archetype), encoding="utf-8")
    return paths
