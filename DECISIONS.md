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
