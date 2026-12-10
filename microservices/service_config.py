"""Configuration shared by every Python service.

Precedence: process environment, the .env file at the project root, settings.yml.
Secrets never go in settings.yml. See docs/en/backend.md.
"""
import os
import sys
from pathlib import Path

import yaml
from dotenv import dotenv_values

PLACEHOLDER = "change-me"
ENV_FILE = Path(__file__).resolve().parent.parent / ".env"

_service = "service"


def _read_env_file():
    return dotenv_values(ENV_FILE, interpolate=False) if ENV_FILE.is_file() else {}


def get_env(name):
    """Return the value, or None if it is missing, blank or still the placeholder."""
    for source in (os.environ, _read_env_file()):
        value = (source.get(name) or "").strip()
        if value:
            return None if value == PLACEHOLDER else value
    return None


def _fail(names):
    # Never include the received values: they may be secrets
    problems = "\n".join(f"  - {name} is missing or still has the placeholder value" for name in names)
    sys.exit(
        f"Configuration error in {_service}:\n{problems}\n"
        "Set it in the .env file at the project root. Use .env.example as a template."
    )


def _require(names):
    values = {name: get_env(name) for name in names}
    missing = [name for name, value in values.items() if value is None]
    if missing:
        _fail(missing)
    return values


def require_env(name):
    """Return a value needed only by some features, or stop with a clear message."""
    return _require([name])[name]


def rabbitmq_credentials():
    """Return login and password, or an empty dict to use the client library defaults."""
    if get_env("RABBITMQ_USER") is None and get_env("RABBITMQ_PASSWORD") is None:
        return {}
    values = _require(["RABBITMQ_USER", "RABBITMQ_PASSWORD"])
    return {"login": values["RABBITMQ_USER"], "password": values["RABBITMQ_PASSWORD"]}


def load_config(service, service_dir, required=()):
    """Load settings.yml, apply the environment and check the required secrets."""
    global _service
    _service = service

    with open(Path(service_dir) / "settings.yml", encoding="utf-8") as file:
        config = yaml.safe_load(file)

    config["mongodb"]["uri"] = get_env("MONGODB_URI") or config["mongodb"]["uri"]
    config["rabbitmq"]["host"] = get_env("RABBITMQ_HOST") or config["rabbitmq"]["host"]
    config["secrets"] = _require(required)
    return config
