"""Gemini adapter: plain HTTP, no SDK. Needs the GEMINI_API_KEY environment variable.

Model names change over time. The default is the "latest" alias; set FORGE_GEMINI_MODEL to a name your key can use.
"""
import json
import os
import urllib.error
import urllib.request
from collections.abc import Callable

RETRYABLE = {429, 500, 502, 503, 504}
URL = "https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent"


def gemini_complete(
    model: str | None = None, api_key: str | None = None, timeout: int = 30
) -> Callable[[str], str]:
    key = api_key or os.environ.get("GEMINI_API_KEY")
    if not key:
        raise RuntimeError("set the GEMINI_API_KEY environment variable first")
    name = model or os.environ.get("FORGE_GEMINI_MODEL", "gemini-flash-latest")
    url = URL.format(model=name)

    def complete(prompt: str) -> str:
        body = json.dumps({"contents": [{"parts": [{"text": prompt}]}]}).encode("utf-8")
        request = urllib.request.Request(
            url, data=body, headers={"Content-Type": "application/json", "x-goog-api-key": key}
        )
        try:
            with urllib.request.urlopen(request, timeout=timeout) as response:
                data = json.load(response)
        except urllib.error.HTTPError as error:
            if error.code in RETRYABLE:
                raise ConnectionError(f"Gemini is busy or limited (HTTP {error.code})") from error
            raise RuntimeError(
                f"Gemini rejected the request (HTTP {error.code}). Check the API key and the model "
                f"name ({name}); set FORGE_GEMINI_MODEL to a model your key can use."
            ) from error
        except (urllib.error.URLError, TimeoutError) as error:
            raise ConnectionError(f"Gemini request failed: {error}") from error
        try:
            return data["candidates"][0]["content"]["parts"][0]["text"]
        except (KeyError, IndexError) as error:
            raise ConnectionError(f"unexpected Gemini reply: {data}") from error

    return complete
