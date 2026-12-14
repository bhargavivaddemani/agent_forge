"""Gemini adapter: plain HTTP, no SDK. Needs the GEMINI_API_KEY environment variable.

The model name can change over time; set FORGE_GEMINI_MODEL to override the default.
"""
import json
import os
import urllib.error
import urllib.request
from collections.abc import Callable

URL = "https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent"


def gemini_complete(
    model: str | None = None, api_key: str | None = None, timeout: int = 30
) -> Callable[[str], str]:
    key = api_key or os.environ.get("GEMINI_API_KEY")
    if not key:
        raise RuntimeError("set the GEMINI_API_KEY environment variable first")
    name = model or os.environ.get("FORGE_GEMINI_MODEL", "gemini-2.5-flash")
    url = URL.format(model=name)

    def complete(prompt: str) -> str:
        body = json.dumps({"contents": [{"parts": [{"text": prompt}]}]}).encode("utf-8")
        request = urllib.request.Request(
            url, data=body, headers={"Content-Type": "application/json", "x-goog-api-key": key}
        )
        try:
            with urllib.request.urlopen(request, timeout=timeout) as response:
                data = json.load(response)
        except (urllib.error.URLError, TimeoutError) as error:
            raise ConnectionError(f"Gemini request failed: {error}") from error
        try:
            return data["candidates"][0]["content"]["parts"][0]["text"]
        except (KeyError, IndexError) as error:
            raise ConnectionError(f"unexpected Gemini reply: {data}") from error

    return complete
