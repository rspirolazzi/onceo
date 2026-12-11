"""The web and user_api agree on which version of the legal texts is current."""
import re
import unittest
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[2]


class LegalVersionTest(unittest.TestCase):
    def test_frontend_and_user_api_use_the_same_version(self):
        source = (ROOT / "frontend/src/legal/version.ts").read_text(encoding="utf-8")
        frontend = re.search(r'LEGAL_VERSION = "([^"]+)"', source).group(1)
        settings = yaml.safe_load((ROOT / "microservices/user_api/settings.yml").read_text(encoding="utf-8"))
        self.assertEqual(str(settings["legal"]["version"]), frontend)


if __name__ == "__main__":
    unittest.main()
