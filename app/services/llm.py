"""A minimal Gemini client over its REST API.

Uses only the standard library (urllib), so the app has no SDK dependency and the whole request
is visible in one function. The client asks for JSON that follows a schema; checking that the
answer is actually sensible is not this module's job (see analyse.validate).
"""

import json
import urllib.error
import urllib.request

API_URL = "https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent"


class LLMError(Exception):
    """The model could not give a usable answer (network, quota, bad JSON ...)."""


class GeminiClient:
    def __init__(self, api_key: str, model: str, timeout: float = 60):
        self.api_key = api_key
        self.model = model
        self.timeout = timeout

    def generate_json(self, prompt: str, schema: dict) -> dict:
        """Send one prompt and return the model's answer parsed as JSON."""
        body = {
            "contents": [{"role": "user", "parts": [{"text": prompt}]}],
            "generationConfig": {
                "responseMimeType": "application/json",
                "responseSchema": schema,
                # Low temperature: we want the same feedback to give (nearly) the same themes.
                "temperature": 0.2,
            },
        }
        request = urllib.request.Request(
            API_URL.format(model=self.model),
            data=json.dumps(body).encode(),
            # The key goes in a header, not the URL, so it never ends up in access logs.
            headers={"Content-Type": "application/json", "x-goog-api-key": self.api_key},
            method="POST",
        )
        try:
            with urllib.request.urlopen(request, timeout=self.timeout) as response:
                payload = json.load(response)
        except urllib.error.HTTPError as e:
            if e.code == 404:
                # Google retires old model names; the URL then no longer exists.
                raise LLMError(f"Model '{self.model}' not found: check GEMINI_MODEL") from e
            raise LLMError(f"Model API returned HTTP {e.code}") from e
        except (urllib.error.URLError, TimeoutError) as e:
            raise LLMError("Could not reach the model API") from e
        try:
            text = payload["candidates"][0]["content"]["parts"][0]["text"]
            return json.loads(text)
        except (KeyError, IndexError, TypeError, json.JSONDecodeError) as e:
            raise LLMError("The model's answer was not valid JSON") from e


def client_from_config(config) -> GeminiClient | None:
    """Return a client if an API key is configured, otherwise None (baseline mode)."""
    key = config.get("GEMINI_API_KEY")
    return GeminiClient(key, config["GEMINI_MODEL"]) if key else None
