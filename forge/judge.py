"""Turns any `complete(prompt) -> str` function into the JUDGE hook of a generated agent."""
import json
from collections.abc import Callable


def make_judge(complete: Callable[[str], str]) -> Callable[[str, str, dict], str]:
    def judge(step_id: str, question: str, state: dict) -> str:
        prompt = (
            "You decide one yes/no question about a request.\n"
            f"Request: {json.dumps(state.get('request', {}))}\n"
            f"Known facts: {json.dumps(state.get('facts', {}))}\n"
            f"Question: {question}?\n"
            "Answer with exactly one word: yes or no."
        )
        reply = complete(prompt).strip().lower()
        return "yes" if reply.startswith("yes") else "no"  # unclear replies count as "no"

    return judge
