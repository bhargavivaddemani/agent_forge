# Decisions

## Decision 1: Python + LangGraph
Options: Python with LangGraph, Python with LangChain only, plain Python with no framework
Chosen: Python + LangGraph
Reason: A workflow is naturally a set of steps with branches (approve / escalate / reject).
LangGraph models steps as nodes and branches as edges, so the generated code
can match the workflow one-to-one and stay easy to read and change.
Trade-off: LangGraph is newer and has a learning curve; plain Python would be simpler
for tiny workflows but gets messy as branches grow.