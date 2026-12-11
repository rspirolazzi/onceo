"""Keeps .env.example complete and the versioned settings free of secrets."""
import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
REQUIRED_SECRETS = {"X_TOKEN", "NEXTAUTH_SECRET"}
# Set by Docker Compose, the Dockerfile or Node.js, never by a person
INTERNAL = {"SERVICE_HOST", "SKIP_BUILD_CHECKS", "NODE_ENV"}
SKIPPED_FOLDERS = {"node_modules", ".next", ".venv", "tests", "__pycache__"}

PYTHON_NAMES = re.compile(r"""(?:require_env|get_env|getenv|environ\.get)\(\s*["'](\w+)|environ\[["'](\w+)""")
REQUIRED_LISTS = re.compile(r"(?:required=|_require\(|REQUIRED = )[(\[]+([^)\]]*)[)\]]")
FRONTEND_NAMES = re.compile(r"process\.env\.(\w+)")
COMPOSE_NAMES = re.compile(r"\$\{(\w+)")


def read_sources(folder, *suffixes):
    for path in (ROOT / folder).rglob("*"):
        if path.suffix in suffixes and not SKIPPED_FOLDERS & set(path.relative_to(ROOT).parts):
            yield path.read_text(encoding="utf-8")


def used_variables():
    names = set(COMPOSE_NAMES.findall((ROOT / "docker-compose.yml").read_text(encoding="utf-8")))
    for text in read_sources("microservices", ".py"):
        names |= {a or b for a, b in PYTHON_NAMES.findall(text)}
        for group in REQUIRED_LISTS.findall(text):
            names |= set(re.findall(r'"(\w+)"', group))
    for text in read_sources("frontend", ".ts", ".tsx", ".mjs", ".mts"):
        names |= set(FRONTEND_NAMES.findall(text))
        for group in REQUIRED_LISTS.findall(text):
            names |= set(re.findall(r'"(\w+)"', group))
    return names - INTERNAL


def example_variables():
    text = (ROOT / ".env.example").read_text(encoding="utf-8")
    return dict(re.findall(r"^#?([A-Z][A-Z_]+)=(.*)$", text, re.MULTILINE))


class EnvExampleTest(unittest.TestCase):
    def test_example_has_every_variable_in_use(self):
        used = used_variables()
        self.assertLessEqual(REQUIRED_SECRETS | {"RAPIDAPI_KEY", "GOOGLE_CLIENT_ID", "API_URL"}, used)
        self.assertEqual(used - set(example_variables()), set(), "missing in .env.example")

    def test_example_has_no_unused_variables(self):
        self.assertEqual(set(example_variables()) - used_variables(), set(), "unused in .env.example")

    def test_example_has_no_real_secrets(self):
        values = example_variables()
        for name in REQUIRED_SECRETS:
            self.assertEqual(values[name], "change-me")
        for name in ("GOOGLE_CLIENT_ID", "GOOGLE_CLIENT_SECRET", "RAPIDAPI_KEY", "RABBITMQ_PASSWORD"):
            self.assertEqual(values[name], "")

    def test_settings_have_no_secret_keys(self):
        files = list((ROOT / "microservices").glob("*/settings.yml"))
        self.assertEqual(len(files), 6)
        for path in files:
            with self.subTest(file=path.parent.name):
                self.assertNotRegex(
                    path.read_text(encoding="utf-8"), r"(?im)^\s*[\w-]*(token|secret|password|api_?key)[\w-]*\s*:"
                )


if __name__ == "__main__":
    unittest.main()
