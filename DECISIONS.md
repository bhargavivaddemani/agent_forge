# Decisions

## Decision 1: Python + LangGraph
Options: Python with LangGraph, Python with LangChain only, plain Python with no framework
Chosen: Python + LangGraph
Reason: A workflow is naturally a set of steps with branches (approve / escalate / reject).
LangGraph models steps as nodes and branches as edges, so the generated code
can match the workflow one-to-one and stay easy to read and change.
Trade-off: LangGraph is newer and has a learning curve; plain Python would be simpler
for tiny workflows but gets messy as branches grow.

## Decision 2: One strict TaskMap structure between all stages
Options: pass loose dictionaries around, pass the raw text to every stage, one validated dataclass
Chosen: a validated dataclass (`TaskMap`)
Reason: The extractor, classifier and generator all depend on the same facts about a
workflow. One structure that rejects bad input early (duplicate ids, dangling branches,
unreachable steps) means a bug shows up where it is created, not three stages later.
Trade-off: more code up front than a plain dict.

## Decision 3: Two kinds of step, "check" and "action"
Options: free-form step types, one generic step, two kinds
Chosen: two kinds. A check picks a branch; an action does something and moves on.
Reason: Those two are enough to describe the sample workflows, and they map directly to
a LangGraph conditional edge and a normal node. Fewer kinds means a simpler generator.
Open question: will loops (retry, wait for approval) need a third kind?

## Decision 4: Three samples from different domains
Options: one detailed sample, three short samples from different domains
Chosen: expense approval, IT helpdesk, vendor onboarding
Reason: A tool tuned on one workflow looks good and breaks on the next. Three different
shapes force the design to stay general.

## Decision 5: Tests never call an LLM
Options: test against a live model, test against fixed inputs and outputs only
Chosen: fixed inputs and outputs only
Reason: Tests must be free, fast and give the same answer every run. Anything that
needs a model will sit behind an interface so tests can use a fake.

## Decision 6: CI from the first commit with code
Options: add CI at the end, add CI now
Chosen: now
Reason: Every later milestone then gets checked automatically, and the green tick on
the repo shows the tests really run.

## Decision 7: Rule-based extractor first, LLM extractor behind an interface
Options: LLM only, rules only, rules by default plus an optional LLM extractor
Chosen: rules by default, LLM optional
Reason: Rules are free, fast and give the same answer every run, so tests and CI stay
reliable. The LLM extractor takes any `complete(prompt)` function, so tests use a fake
model and the real model can be swapped in without changing the pipeline.
Trade-off: the rules only understand a few sentence shapes.

## Decision 8: Read the notes as a decision list
Options: build a full branching graph from language, read rules top to bottom
Chosen: top to bottom. An `If` sentence becomes a check: yes runs the action, no moves to the next rule.
Reason: It is simple to explain and always gives a valid graph. Terminal actions
(approve, reject, close, assign, create, resubmit, route) end the flow; others continue.
Trade-off: it does not capture workflows whose branches rejoin in complex ways.

## Decision 9: Archetype by keyword scoring
Options: ask an LLM, hand-label each workflow, count keywords
Chosen: count keywords, ties go to the first archetype, zero means generic-flow
Reason: Deterministic and testable. The archetype currently decides the extra state
fields in the generated agent (decision/reason, category/assigned_to, record/issues).
Trade-off: crude; a workflow that mixes shapes gets one label.

## Decision 10: Generated check nodes read answers from the input
Options: generate empty TODO functions, generate working placeholders
Chosen: placeholders that read `state["answers"]` (default "no")
Reason: The generated agent runs immediately, and agent-guard can test its branching
before real rules or tools exist. Replacing the lookup with real logic is the next step
for each workflow.

## Decision 11: Suggest where each fact should live
Options: skip it, always use the prompt, suggest ontology / RAG / prompt by heuristic
Chosen: heuristic suggestion in the report, reviewed by a person
Reason: Categories belong in an ontology, large changing text in a RAG index, short stable
rules in the prompt. Recording a suggestion with its reason makes the choice visible.
Trade-off: keyword based, so it is a starting point, not a verdict.

## Decision 12: Commit the generated files and test they are up to date
Options: generate on demand only, commit the output and check it
Chosen: commit and check
Reason: Anyone can read an example output on GitHub without running anything, and the
test fails if the tool changes without the examples being regenerated.

## Decision 13: LLM extractor retries once with the error message
Options: fail immediately, retry blindly, retry with feedback
Chosen: one retry that tells the model what was wrong
Reason: Most bad replies are small (broken JSON, a dangling step id); feeding the
validation error back fixes them cheaply. After that it fails with a clear error.

## Decision 14: Two more step kinds, "judge" and "tool"
Options: keep check/action only, add a model-decided step and a tool step
Chosen: add both
Reason: Some decisions are about meaning ("does the reason sound genuine?") and some need data from a
system. A plain if/else cannot do either, which is the case for generating agents instead of writing rules by hand.

## Decision 15: The expert marks judgement with "(ask the model)"
Options: guess from the wording, let an LLM guess, a visible marker in the notes
Chosen: a marker
Reason: Whether a decision needs a model is a design choice the expert and engineer should make on purpose.
A marker keeps the extractor deterministic and the notes readable.

## Decision 16: Generated agents have replaceable hooks (RULES, JUDGE, TOOLS)
Options: generate code that must be edited by hand, generate code that calls forge, generate standalone code with hooks
Chosen: standalone code with hooks
Reason: The agent runs and can be tested before anything real exists, agent-guard can load it without forge,
and real rules, models and tools are plugged in without editing generated code.

## Decision 17: Tool calls get 3 attempts, then end cleanly
Options: crash on the first error, retry forever, retry 3 times then stop with a clear result
Chosen: 3 attempts, then the result "tool failed: <name>"
Reason: Short outages are common, so retry; endless retry hides a real outage. Only ConnectionError and
TimeoutError are retried, because any other error is a bug and should not be hidden.
Trade-off: no waiting between attempts yet; a real deployment would add a short backoff.

## Decision 18: Unclear model replies count as "no"
Options: crash, guess yes, treat as no
Chosen: no
Reason: For approval workflows the safe default is not to approve. A "no" sends the request to a person.

## Decision 19: Gemini over plain HTTP, no SDK
Options: Anthropic SDK, Google SDK, plain HTTP
Chosen: plain HTTP for Gemini, with the model name configurable
Reason: A free key is enough to try the project, there is no extra dependency, and the whole adapter is small
enough to read and test with a fake response.

## Decision 20: The tool is a real MCP server, with a plain function underneath
Options: only a Python function, only an MCP server, both
Chosen: both
Reason: The function is easy to test; the MCP server and client show the real protocol, and any failure in
the MCP call is turned into ConnectionError so the same retry applies.

## Decision 21: Streamlit for the live app
Options: port the logic to JavaScript for a static site, build an API plus a separate front end, Streamlit
Chosen: Streamlit
Reason: The visitor runs the real Python code (extractor, generator and the generated agent), not a copy of it.
It is one small file, free to host, and tested without a browser using Streamlit's own test runner.
Trade-off: a visitor needs the app link; it is not a static page, and free hosting sleeps when unused.

## Decision 22: The app only runs code Forge generated, and holds no keys
Options: let visitors upload agents, let visitors paste code, run only generated agents
Chosen: only generated agents, notes capped at 5000 characters, no model key in the app
Reason: The generated code comes from a fixed template; every piece of visitor text ends up as a quoted string or
a one-line comment. Model questions are answered by the visitor, so nobody's key can be used or leaked.

## Decision 23: A busy model is retried, then answers "no"
Options: crash on the first error, retry then crash, retry then answer "no" with a warning
Chosen: three attempts with a growing wait, then "no" and a warning
Reason: The first live run with Gemini hit HTTP 503 (the service was busy) and the whole agent crashed, while tool
steps already had retries. A judge step needed the same care. In an approval workflow "no" is the safe answer: the
request goes to a person instead of being approved by a model that could not answer.
Trade-off: a long outage looks like many "no" answers, so the warning goes to stderr and a real deployment would also log it.

## Decision 24: A wrong model name stops the run; only a busy model is retried
Options: treat every Gemini error as an outage, retry only busy or rate-limit errors and stop on the rest
Chosen: retry only HTTP 429 and 5xx (and network errors); anything else raises a clear error
Reason: The first live run returned 404 because the default model name had been retired, and the judge quietly
answered "no". A configuration mistake must be loud. The default is now the "latest" alias, and
FORGE_GEMINI_MODEL overrides it.

## Decision 25: A failed tool step keeps the reason; a missing package is a setup error
Options: say only "tool failed", keep the error text in the state, hide setup problems as outages
Chosen: the agent stores the error text in `tool_error`; a missing `mcp` package raises its own clear error
Reason: During the first live run the result said "tool failed" with no way to see why, and the real cause was a
package that was not installed. An outage should be retried and reported; a setup mistake should be loud.

## Decision 26: The live app repeats Agent Guard's three failure rules instead of importing it
Options: import agent-guard, copy its package into this repo, repeat the small rule set in the app
Chosen: repeat the rules (unknown step is "data", connection or timeout error is "tool", anything else is "agent")
Reason: The two projects stay independent repos. The rules are about 15 lines, so the app can show the idea of
Guard interactively without a dependency. Agent Guard remains the real tool; the app is a demonstration of it.
Trade-off: the rules exist in two places, so a change in one must be copied to the other.

## Decision 27: The live app speaks to the person, not to engineers
Options: show steps and ids, show only a yes/no result, show a decision with analysis and further steps
Chosen: decision (Approved / Not approved / Next step), analysis of why, further steps
Reason: A non-technical visitor needs to know the outcome, the reasons in plain words, and what to do next.
Internal step names stay in the "Technical view". The decision word is read from the ending action, so it also
works for workflows that are not approvals ("Next step").

## Decision 28: One model call reads the whole description, the rules still decide
Options: let the model decide everything, let the model answer each rule question and let the agent apply the rules
Chosen: the model only says which rule statements are true, with a reason; the generated agent applies the rules
Reason: The decision stays predictable and testable, and the reasons shown come from the rules that actually ran.
The request text is passed as information, not instructions. Limits: 15 AI checks per visit, the key lives in the
app's Secrets, and a busy or unreadable model falls back to yes/no questions.
Trade-off: the app trusts what the person writes about themselves.
