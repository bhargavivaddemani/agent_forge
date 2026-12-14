"""Live app: type a workflow in plain English, get a working agent, and try it.

Run locally:  streamlit run webapp/app.py
"""
import json
import sys
import tempfile
from pathlib import Path

import streamlit as st

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from forge.archetypes import classify  # noqa: E402
from forge.extractor import ExtractionError, extract  # noqa: E402
from forge.generator import generate_agent  # noqa: E402
from forge.live import load_module  # noqa: E402
from forge.report import build_report  # noqa: E402

MAX_CHARS = 5000
SAMPLES = ROOT / "samples"


@st.cache_resource
def load_agent(source: str):
    path = Path(tempfile.mkdtemp()) / "agent.py"
    path.write_text(source, encoding="utf-8")
    return load_module(path)


st.set_page_config(page_title="Agent Forge", layout="wide")
st.title("Agent Forge")
st.write("Write how a process works in plain English. Get a working AI helper, then try it.")

names = sorted(p.stem for p in SAMPLES.glob("*.txt"))
choice = st.selectbox("Start from an example", names)
notes = st.text_area(
    "Workflow notes (edit them or write your own)",
    value=(SAMPLES / f"{choice}.txt").read_text(encoding="utf-8"),
    height=260,
    key=f"notes_{choice}",
)
if len(notes) > MAX_CHARS:
    st.warning(f"Only the first {MAX_CHARS} characters are used.")
    notes = notes[:MAX_CHARS]
st.caption(
    "Sentence shapes it understands: “If …, …”, “For …, …”, “X go to Y”, "
    "“Look up … in the …”, and “(ask the model)” after a condition."
)

try:
    task_map = extract(notes)
except ExtractionError as error:
    st.error(f"I could not find any steps: {error}. Try a sentence like “If the amount is under 5000, approve it.”")
    st.stop()

archetype = classify(task_map)
source = generate_agent(task_map, archetype.name)
steps_tab, code_tab, try_tab = st.tabs(["1. Steps found", "2. The agent it wrote", "3. Try the agent"])

with steps_tab:
    st.write(f"Workflow **{task_map.name}**, shape: **{archetype.name}**. Tools mentioned: "
             f"{', '.join(task_map.tools) or 'none'}.")
    st.table([
        {"Step": s.id, "Kind": s.kind, "What it does": s.description,
         "Next": ", ".join(f"{k}: {v}" for k, v in s.outcomes.items())}
        for s in task_map.steps
    ])
    if task_map.open_questions:
        st.write("Questions to ask the expert:")
        for question in task_map.open_questions:
            st.write(f"- {question}")
    with st.expander("Full report"):
        st.markdown(build_report(task_map, archetype))

with code_tab:
    st.code(source, language="python")
    left, middle, right = st.columns(3)
    left.download_button("Download agent.py", source, file_name=f"{task_map.name}.py")
    middle.download_button("Download task map", task_map.to_json(), file_name=f"{task_map.name}.taskmap.json")
    right.download_button("Download report", build_report(task_map, archetype), file_name=f"{task_map.name}.report.md")

with try_tab:
    st.write("Answer each question. The agent follows the first rule that says yes. "
             "Questions marked “model” would go to an AI model; here you answer them yourself.")
    answers: dict[str, str] = {}
    for step in task_map.steps:
        if step.kind in ("check", "judge"):
            label = step.description.split(": ", 1)[-1]
            suffix = " (model)" if step.kind == "judge" else ""
            yes = st.toggle(f"{label}{suffix}", key=f"{task_map.name}-{step.id}")
            answers[step.id] = "yes" if yes else "no"
    tools_down = [
        step.tool for step in task_map.steps
        if step.kind == "tool" and st.checkbox(f"Pretend {step.tool} is down", key=f"down-{task_map.name}-{step.tool}")
    ]
    state = {"answers": answers}
    if tools_down:
        state["tools_down"] = tools_down
    out = load_agent(source).app.invoke(state)

    st.subheader("What the agent did")
    st.success(out["result"])
    st.table([{"Step": s.description, "Ran": "yes" if s.id in out["trace"] else ""} for s in task_map.steps])

    case = {"id": "my-case", "input": state, "expect": {"result": out["result"], "trace": out["trace"]}}
    golden = {"agent": f"../examples/{task_map.name}.py", "cases": [case]}
    st.download_button("Download as a test case for Agent Guard", json.dumps(golden, indent=2),
                       file_name=f"{task_map.name}.json")
    st.caption("This records what the agent does now. Change the expected result to what the expert "
               "says should happen before you trust it as a test.")
