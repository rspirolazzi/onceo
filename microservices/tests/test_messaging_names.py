"""Every queue and exchange in use exists in RabbitMQ: a wrong name stops messages without any error."""
import json
import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
SERVICES = ROOT / "microservices"

# Not in definitions.json: the service declares it, or nothing uses it yet
OTHER_QUEUES = {"onceo.my.teams", "onceo.my.players", "onceo.rules.teams", "onceo.rules.players"}

SETTING = re.compile(r"""^\s+(queue|exchange)(\w*):\s*["']?([\w.-]+)""", re.MULTILINE)
QUEUE = re.compile(r"""declare_queue\(\s*["']([^"']+)""")
EXCHANGE = re.compile(r"""\.bind\(\s*(?:exchange=)?["']([^"']+)""")


class MessagingNamesTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        text = (ROOT / "docker/rabbitmq/definitions.json").read_text(encoding="utf-8")
        cls.definitions = json.loads(text)
        cls.exchanges = {e["name"] for e in cls.definitions["exchanges"]}
        cls.queues = {q["name"] for q in cls.definitions["queues"]}

    def used_names(self):
        """(file, kind, name) of each queue and exchange in the settings and the code."""
        for path in sorted(SERVICES.glob("*/settings.yml")):
            for kind, _, name in SETTING.findall(path.read_text(encoding="utf-8")):
                yield path, kind, name
        for path in sorted(SERVICES.glob("*/consumers/*.py")):
            text = path.read_text(encoding="utf-8")
            for name in QUEUE.findall(text):
                yield path, "queue", name
            for name in EXCHANGE.findall(text):
                yield path, "exchange", name

    def test_every_used_name_exists(self):
        used = list(self.used_names())
        self.assertGreater(len(used), 25, "the search no longer finds the names")
        for path, kind, name in used:
            known = self.exchanges if kind == "exchange" else self.queues | OTHER_QUEUES
            with self.subTest(file=str(path.relative_to(ROOT)), name=name):
                self.assertIn(name, known)

    def test_every_queue_has_a_consumer(self):
        used = {name for _, kind, name in self.used_names() if kind == "queue"}
        self.assertEqual(self.queues - used, set())

    def test_bindings_use_defined_names(self):
        for binding in self.definitions["bindings"]:
            with self.subTest(binding=binding["destination"]):
                self.assertIn(binding["source"], self.exchanges)
                self.assertIn(binding["destination"], self.queues)


if __name__ == "__main__":
    unittest.main()
