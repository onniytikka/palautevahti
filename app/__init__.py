"""Palautevahti: turns a pile of open-ended course feedback into themes a teacher can act on."""

from flask import Flask

from app.config import Config


def create_app(config: type[Config] = Config) -> Flask:
    """Application factory: builds a configured Flask app.

    Tests call this with TestConfig and put a fake model client in app.config["LLM_CLIENT"],
    so no test ever calls the real API.
    """
    app = Flask(__name__)
    app.config.from_object(config)

    from app.services.llm import client_from_config

    # One client per app. None means "no API key": the app falls back to the keyword baseline.
    app.config.setdefault("LLM_CLIENT", client_from_config(app.config))

    from app.routes import web

    app.register_blueprint(web)
    return app
