"""Configuration read from environment variables (12-factor style)."""

import os


class Config:
    # Without a key the app still works, using the keyword baseline instead of the model.
    GEMINI_API_KEY = os.environ.get("GEMINI_API_KEY", "")
    GEMINI_MODEL = os.environ.get("GEMINI_MODEL", "gemini-3.8-flash")
    # Signs the session cookie. Set a real value when deployed.
    SECRET_KEY = os.environ.get("SECRET_KEY", "dev-only-not-secret")
    # Limits keep one request cheap and fast, and stop someone pasting a whole book.
    MAX_COMMENTS = 300
    MAX_COMMENT_CHARS = 1000
    MAX_CONTENT_LENGTH = 1 * 1024 * 1024  # uploads over 1 MB are refused by Flask (413)


class TestConfig(Config):
    TESTING = True
    GEMINI_API_KEY = ""
    LLM_CLIENT = None  # tests set a fake client when they need one
