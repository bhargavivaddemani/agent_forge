"""Turns any `complete(prompt) -> str` function into the JUDGE hook of a generated agent.

A model call can fail for a moment (for example Gemini answering 503 when it is busy), so the
call is tried up to 3 times with a short wait. If it still fails, the answer is "no", which in
an approval workflow sends the request to a person, and a warning is printed.
"""
import json
import sys
import time
from collections.abc import Callable


def make_judge(
    complete: Callable[[str], str],
    attempts: int = 3,
    sleep: Callable[[float], None] = time.sleep,
) -> Callable[[str, str, dict], str]:
    def judge(step_id: str, question: str, state: dict) -> str:
        prompt = (
            "You decide one yes/no question about a request.\n"
            f"Request: {json.dumps(state.get('request', {}))}\n"
            f"Known facts: {json.dumps(state.get('facts', {}))}\n"
            f"Question: {question}?\n"
            "Answer with exactly one word: yes or no."
        )
        last_error: Exception | None = None
        for attempt in range(attempts):
            try:
                reply = complete(prompt).strip().lower()
                return "yes" if reply.startswith("yes") else "no"  # unclear replies count as "no"
            except (ConnectionError, TimeoutError) as error:
                last_error = error
                if attempt < attempts - 1:
                    sleep(attempt + 1)
        print(f"warning: the model was unavailable for {step_id} ({last_error}); answering no", file=sys.stderr)
        return "no"

    return judge
