# Agent Forge

## The problem
In most companies, the knowledge of how a task is done lives in an expert's head
("approve under 5000, escalate above, reject if there is no receipt"). Turning that
into an automated AI agent means writing the same kind of structure from scratch
every time, and nobody checks whether the agent still works after a change.

## What it does
Agent Forge reads an expert's notes about a workflow and produces:

| Output | What it is |
|---|---|
| `*.taskmap.json` | the workflow as structured steps, branches, tools and open questions |
| `*.py` | a runnable starter **LangGraph agent** for that workflow |
| `*.report.md` | archetype, task map table, where each fact should live (ontology / RAG / prompt), questions to ask the expert |

Its companion project, **agent-guard**, tests agents like these and reports regressions.

## How it works
```
notes.txt -> extractor -> TaskMap -> archetype -> generator -> agent.py
                             |                 \-> report.md
                             \-> taskmap.json
```
1. **Extractor** reads the notes as a decision list (`If ..., ...`, `For ..., ...`, `X go to Y`).
   An optional LLM extractor (experimental) handles free text and retries once on bad output.
2. **TaskMap** is one validated structure shared by every stage.
3. **Archetype** (approval-flow, triage-and-route, intake-validate-record) is chosen by keyword scoring.
4. **Generator** writes a LangGraph agent: every step is a node, every check is a branch.
5. **Report** lists decisions, open questions and a suggested home for each fact.

## Run it
```
python -m venv .venv
.venv\Scripts\activate          # Windows PowerShell
pip install -r requirements.txt
pytest -q
python -m forge samples/expense_approval.txt --out generated
python generated/expense_claim_approval.py
```

## Project structure
```
samples/      expert interview notes (3 domains)
forge/        models, extractor, archetypes, generator, report, llm_extractor, cli
generated/    output for the samples (a test checks it is up to date)
tests/        35 pytest tests
.github/      CI: tests run on every push
DECISIONS.md  every design choice, with options and reasons
```

## Limits (honest)
- The rule-based extractor understands a small set of sentence shapes, not free language.
- Generated check nodes are stubs: they read answers from the input until real rules or tools are plugged in.
- The fact-placement suggestions are heuristics and need a person to review them.
- The LLM extractor is tested with a fake model only; it has not been run against a live model in this repo.

## Roadmap
- [x] M1 foundation, task map model, samples, tests, CI
- [x] M2 extractor
- [x] M3 archetypes and generator
- [x] M4 report and LLM extractor
- [x] M5 command line
- [ ] M6 website and demo
