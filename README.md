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

## Four kinds of step
| Kind | Written in the notes as | In the agent |
|---|---|---|
| check | `If the amount is under 5000, approve it.` | a rule (plug your own into `RULES`) |
| judge | `If the reason sounds genuine (ask the model), approve it.` | a yes/no answered by a language model (`JUDGE`) |
| tool | `Look up the student's leave days in the leave records.` | a tool call with 3 attempts, then a clean "tool failed" ending (`TOOLS`) |
| action | any other sentence | a step that records what was done |

Plain `if/else` is enough for one fixed workflow. This is for many workflows from many
experts, where some decisions need judgement and some need data from a system.

## How it works
```
notes.txt -> extractor -> TaskMap -> archetype -> generator -> agent.py
                             |                 \-> report.md
                             \-> taskmap.json
```
1. **Extractor** reads the notes as a decision list. An optional LLM extractor (Anthropic or Gemini, experimental) handles free text and retries once on bad output.
2. **TaskMap** is one validated structure shared by every stage.
3. **Archetype** (approval-flow, triage-and-route, intake-validate-record) is chosen by keyword scoring.
4. **Generator** writes a standalone LangGraph agent with three hooks: `RULES`, `JUDGE`, `TOOLS`. Out of the box they are stubs, so the agent runs and can be tested immediately.
5. **Report** lists decisions, open questions and a suggested home for each fact.

## Run it
```
python -m venv .venv
.venv\Scripts\activate          # Windows PowerShell
pip install -r requirements.txt
pytest -q
python -m forge samples/hostel_leave_request.txt --out generated
python generated/hostel_leave_request.py
```

## Live app (for anyone, no technical knowledge needed)
```
streamlit run webapp/app.py
```
Three tabs in one app:
- **Check a request**: describe a request in your own words. The app answers **Approved / Not approved / Next step**,
  shows an **analysis** of why (each rule, whether it applies, and the reason) and the **further steps**.
- **Rules (Agent Forge)**: the rules in plain English. Edit them and the checker changes. The generated agent,
  report and downloads are under "Technical view".
- **Quality checks (Agent Guard)**: save decisions as checks, run them after every change, see why one failed
  (agent, tool or data) and which ones are regressions against a baseline.

**AI reading of free text:** add `GEMINI_API_KEY` in the app's Secrets (on Streamlit Cloud: app menu, Settings, Secrets,
then `GEMINI_API_KEY = "your-key"`). Without a key the app asks yes/no questions instead. The key is never in the repo,
and each visit is limited to 15 AI checks. The app trusts what the person writes; it does not verify it.

To put it online for free: go to share.streamlit.io, sign in with GitHub, choose **New app**, pick this repo,
branch `main`, main file `webapp/app.py`, and under advanced settings choose Python 3.12.

## Live run (real parts plugged in)
`forge/demo_hostel.py` loads the generated hostel agent, adds real rules, a model for the judge step,
and the leave records tool.
```
# no key needed: the model always says yes
python -m forge.demo_hostel --student S101 --days 2 --reason "sister's wedding" --fake-model

# real model (Gemini) and the tool called through an MCP server
$env:GEMINI_API_KEY="your-key"
python -m forge.demo_hostel --student S101 --days 2 --reason "sister's wedding" --gemini --mcp
```
Students in `data/leave_records.json`: S101 (5 days left), S102 (0), S103 (2).

## Project structure
```
samples/      expert interview notes (4 domains)
forge/        models, extractor, archetypes, generator, report, cli
forge/tools/  leave records tool, its MCP server, and an MCP client
forge/        gemini.py, judge.py, live.py, demo_hostel.py (plugging in real parts)
data/         sample leave records
generated/    output for the samples (a test checks it is up to date)
webapp/       the Streamlit app
tests/        80 pytest tests
.github/      CI: tests run on every push
DECISIONS.md  every design choice, with options and reasons
```

## Limits (honest)
- The rule-based extractor understands a small set of sentence shapes, not free language.
- Checks are stubs until you register a rule; the generated agent does not invent business rules.
- Fact-placement suggestions are heuristics and need a person to review them.
- The Gemini and Anthropic adapters are tested with fake responses only; run them yourself with a key (model names change, see `FORGE_GEMINI_MODEL`).
- The MCP tool is a small local example, not a company system.

## Roadmap
- [x] M1 foundation, task map model, samples, tests, CI
- [x] M2 extractor
- [x] M3 archetypes and generator
- [x] M4 report and LLM extractor
- [x] M5 command line
- [x] M6 judge and tool steps, hostel sample, Gemini adapter, MCP tool
- [x] M7 live Streamlit app
- [ ] M8 project website with a link to the live app
