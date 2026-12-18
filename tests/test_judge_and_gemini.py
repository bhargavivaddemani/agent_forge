import io
import json
import urllib.error

import pytest

from forge.gemini import gemini_complete
from forge.judge import make_judge

STATE = {"request": {"reason": "sister's wedding"}, "facts": {"leave_records": {"leave_days_left": 5}}}


def test_judge_says_yes_and_no():
    assert make_judge(lambda prompt: "Yes, it is genuine.")("c", "q", STATE) == "yes"
    assert make_judge(lambda prompt: "no")("c", "q", STATE) == "no"


def test_unclear_reply_counts_as_no():
    assert make_judge(lambda prompt: "maybe?")("c", "q", STATE) == "no"


def test_prompt_contains_request_facts_and_question():
    seen = []
    make_judge(lambda prompt: seen.append(prompt) or "yes")("c", "the reason sounds genuine", STATE)
    assert "sister's wedding" in seen[0] and "leave_days_left" in seen[0]
    assert "the reason sounds genuine?" in seen[0]


class FakeResponse(io.BytesIO):
    def __enter__(self):
        return self

    def __exit__(self, *args):
        return False


def test_gemini_sends_key_and_parses_reply(monkeypatch):
    captured = {}

    def fake_urlopen(request, timeout):
        captured["url"] = request.full_url
        captured["key"] = request.get_header("X-goog-api-key")
        captured["body"] = json.loads(request.data)
        reply = {"candidates": [{"content": {"parts": [{"text": "yes"}]}}]}
        return FakeResponse(json.dumps(reply).encode())

    monkeypatch.setattr("urllib.request.urlopen", fake_urlopen)
    assert gemini_complete(model="m1", api_key="k")("hello") == "yes"
    assert captured["url"].endswith("/models/m1:generateContent")
    assert captured["key"] == "k"
    assert captured["body"]["contents"][0]["parts"][0]["text"] == "hello"


def test_gemini_network_error_becomes_connection_error(monkeypatch):
    def fail(request, timeout):
        raise urllib.error.URLError("no network")

    monkeypatch.setattr("urllib.request.urlopen", fail)
    with pytest.raises(ConnectionError):
        gemini_complete(api_key="k")("hello")


def test_gemini_needs_a_key(monkeypatch):
    monkeypatch.delenv("GEMINI_API_KEY", raising=False)
    with pytest.raises(RuntimeError, match="GEMINI_API_KEY"):
        gemini_complete()


def test_judge_retries_a_busy_model():
    calls = []

    def flaky(prompt):
        calls.append(1)
        if len(calls) < 3:
            raise ConnectionError("HTTP Error 503: Service Unavailable")
        return "yes"

    waits = []
    assert make_judge(flaky, sleep=waits.append)("c", "q", STATE) == "yes"
    assert len(calls) == 3 and waits == [1, 2]


def test_judge_answers_no_when_the_model_stays_down(capsys):
    calls = []

    def down(prompt):
        calls.append(1)
        raise ConnectionError("HTTP Error 503: Service Unavailable")

    assert make_judge(down, sleep=lambda s: None)("check_5", "q", STATE) == "no"
    assert len(calls) == 3
    assert "model was unavailable for check_5" in capsys.readouterr().err


def http_error(code):
    return urllib.error.HTTPError("https://example.test", code, "x", {}, None)


def test_busy_gemini_is_a_retryable_connection_error(monkeypatch):
    def busy(request, timeout):
        raise http_error(503)

    monkeypatch.setattr("urllib.request.urlopen", busy)
    with pytest.raises(ConnectionError, match="503"):
        gemini_complete(api_key="k")("hello")


def test_wrong_model_name_is_not_hidden_as_an_outage(monkeypatch):
    def not_found(request, timeout):
        raise http_error(404)

    monkeypatch.setattr("urllib.request.urlopen", not_found)
    with pytest.raises(RuntimeError, match="FORGE_GEMINI_MODEL"):
        gemini_complete(api_key="k")("hello")


def test_default_model_is_the_latest_alias(monkeypatch):
    seen = {}

    def ok(request, timeout):
        seen["url"] = request.full_url
        return FakeResponse(json.dumps({"candidates": [{"content": {"parts": [{"text": "yes"}]}}]}).encode())

    monkeypatch.delenv("FORGE_GEMINI_MODEL", raising=False)
    monkeypatch.setattr("urllib.request.urlopen", ok)
    gemini_complete(api_key="k")("hello")
    assert seen["url"].endswith("/models/gemini-flash-latest:generateContent")
