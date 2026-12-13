# Agent Forge

## The problem
In most companies, the knowledge of how a task is done lives in an expert's head
("approve under 5000, escalate above, reject if no receipt"). Turning that into an
automated AI agent means rewriting the same kind of structure from scratch every
time, and nobody checks whether the agent still works after a change.

## What this project does
Agent Forge takes a plain-text description of a workflow and produces:
- a structured task map (steps, decisions, tools needed)
- a starter LangGraph agent for that workflow
- a decision log explaining the design choices
- a list of open questions to ask the expert

Status: work in progress.