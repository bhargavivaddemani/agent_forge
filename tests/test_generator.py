import importlib.util
from pathlib import Path

from forge.archetypes import classify
from forge.extractor import extract
from forge.generator import generate_agent

SAMPLES = Path(__file__).resolve().parent.parent / "samples"


def load_generated(tmp_path: Path, sample: str):
    task_map = extract((SAMPLES / f"{sample}.txt").read_text(encoding="utf-8"))
    source = generate_agent(task_map, classify(task_map).name)
    path = tmp_path / f"{task_map.name}.py"
    path.write_text(source, encoding="utf-8")
    spec = importlib.util.spec_from_file_location(task_map.name, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module, source


def test_generated_expense_agent_runs(tmp_path: Path):
    module, _ = load_generated(tmp_path, "expense_approval")
    out = module.app.invoke({"answers": {"check_2": "no", "check_3": "yes"}})
    assert out["result"] == "approve it"
    assert out["trace"] == ["do_1", "check_2", "check_3", "do_3"]


def test_checks_default_to_no(tmp_path: Path):
    module, _ = load_generated(tmp_path, "expense_approval")
    out = module.app.invoke({"answers": {}})
    assert out["trace"][-1] == "do_5"


def test_archetype_fields_are_in_state(tmp_path: Path):
    _, source = load_generated(tmp_path, "it_helpdesk_ticket")
    assert "category: str" in source and "assigned_to: str" in source
