import pytest

from app import create_app
from app.config import TestConfig


class FakeClient:
    """Stands in for GeminiClient: returns a fixed answer, or raises, and records the prompt."""

    def __init__(self, answer=None, error=None):
        self.answer = answer
        self.error = error
        self.prompts = []

    def generate_json(self, prompt, schema):
        self.prompts.append(prompt)
        if self.error:
            raise self.error
        return self.answer


@pytest.fixture
def app():
    return create_app(TestConfig)


@pytest.fixture
def client(app):
    return app.test_client()
