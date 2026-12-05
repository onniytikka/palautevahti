import io
import json
import urllib.error

import pytest

from app.services import llm


class FakeResponse(io.BytesIO):
    def __enter__(self):
        return self

    def __exit__(self, *args):
        return False


def gemini_payload(text):
    return json.dumps({"candidates": [{"content": {"parts": [{"text": text}]}}]}).encode()


def test_parses_json_answer_and_sends_key_in_header(monkeypatch):
    sent = {}

    def fake_urlopen(request, timeout):
        sent["request"] = request
        return FakeResponse(gemini_payload('{"themes": []}'))

    monkeypatch.setattr(llm.urllib.request, "urlopen", fake_urlopen)
    answer = llm.GeminiClient("secret", "gemini-test").generate_json("hi", {"type": "OBJECT"})
    assert answer == {"themes": []}
    request = sent["request"]
    assert request.get_header("X-goog-api-key") == "secret"
    assert "secret" not in request.full_url
    assert "gemini-test" in request.full_url


def test_http_error_becomes_llm_error(monkeypatch):
    def fake_urlopen(request, timeout):
        raise urllib.error.HTTPError(request.full_url, 429, "quota", {}, None)

    monkeypatch.setattr(llm.urllib.request, "urlopen", fake_urlopen)
    with pytest.raises(llm.LLMError, match="429"):
        llm.GeminiClient("k", "m").generate_json("hi", {})


def test_unknown_model_names_the_model(monkeypatch):
    def fake_urlopen(request, timeout):
        raise urllib.error.HTTPError(request.full_url, 404, "not found", {}, None)

    monkeypatch.setattr(llm.urllib.request, "urlopen", fake_urlopen)
    with pytest.raises(llm.LLMError, match="'old-model' not found"):
        llm.GeminiClient("k", "old-model").generate_json("hi", {})


def test_non_json_answer_becomes_llm_error(monkeypatch):
    monkeypatch.setattr(
        llm.urllib.request, "urlopen", lambda r, timeout: FakeResponse(gemini_payload("not json"))
    )
    with pytest.raises(llm.LLMError, match="not valid JSON"):
        llm.GeminiClient("k", "m").generate_json("hi", {})


def test_no_key_means_no_client():
    assert llm.client_from_config({"GEMINI_API_KEY": "", "GEMINI_MODEL": "m"}) is None
