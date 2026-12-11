"""From the repository root: python -m unittest discover -s microservices/tests

Services that handle accounts and teams never print or log tokens, sessions or request bodies (R11)."""
import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SERVICES = ("api", "user_api", "my_team_api")
SUSPICIOUS = re.compile(r"(logger\.\w+|print)\(.*(\{[^}]*(payload|token|request|body|email|user)[^}]*\}|, *(payload|token|request|body|email|user)\b)", re.IGNORECASE)


class NoPersonalLogsTest(unittest.TestCase):
    def sources(self):
        for service in SERVICES:
            for path in (ROOT / service).rglob("*.py"):
                if "tests" not in path.parts:
                    yield path

    def test_no_print_in_account_and_team_services(self):
        found = [str(p) for p in self.sources() if re.search(r"^\s*print\(", p.read_text(encoding="utf-8"), re.M)]
        self.assertEqual(found, [])

    def test_no_log_line_mentions_tokens_bodies_or_users(self):
        found = [f"{p.name}: {line.strip()}" for p in self.sources()
                 for line in p.read_text(encoding="utf-8").splitlines() if SUSPICIOUS.search(line)]
        self.assertEqual(found, [])


if __name__ == "__main__":
    unittest.main()
