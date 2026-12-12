"""Each deployable part has a workflow, and the workflows match the production compose file."""
import unittest
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[2]
WORKFLOWS = ROOT / ".github" / "workflows"
SERVICES = ["api", "league_api", "my_team_api", "user_api", "rules_api", "fetch_rapidapi"]


def load(path):
    # PyYAML reads the "on" key as True
    data = yaml.safe_load(path.read_text(encoding="utf-8"))
    data["on"] = data.pop(True, data.get("on"))
    return data


class DeployWorkflowsTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.compose = yaml.safe_load((ROOT / "deploy" / "docker-compose.yml").read_text(encoding="utf-8"))

    def test_every_microservice_has_a_workflow(self):
        folders = sorted(p.name for p in (ROOT / "microservices").iterdir()
                         if (p / "main.py").exists() and p.name != "rename_migration")
        self.assertEqual(folders, sorted(SERVICES))
        for folder in SERVICES:
            with self.subTest(folder=folder):
                workflow = load(WORKFLOWS / f"deploy-{folder.replace('_', '-')}.yml")
                job = workflow["jobs"]["service"]
                self.assertEqual(job["uses"], "./.github/workflows/_python-service.yml")
                self.assertEqual(job["with"]["folder"], folder)
                self.assertIn(job["with"]["service"], self.compose["services"])
                self.assertIn(f"microservices/{folder}/**", workflow["on"]["push"]["paths"])
                self.assertEqual(workflow["on"]["push"]["branches"], ["main"])

    def test_images_match_the_published_names(self):
        for folder in SERVICES:
            with self.subTest(folder=folder):
                service = self.compose["services"][folder]
                self.assertIn(f"/onceo-{folder.replace('_', '-')}:", service["image"])
                self.assertNotIn("build", service)
        self.assertIn("/onceo-frontend:", self.compose["services"]["frontend"]["image"])

    def test_deploys_only_from_main_with_secrets_outside_the_code(self):
        for name in ("_python-service.yml", "deploy-web.yml"):
            with self.subTest(workflow=name):
                deploy = load(WORKFLOWS / name)["jobs"]["deploy"]
                self.assertEqual(deploy["if"], "github.ref == 'refs/heads/main'")
                self.assertEqual(deploy["permissions"]["packages"], "write")
                text = (WORKFLOWS / name).read_text(encoding="utf-8")
                for secret in ("DROPLET_IP", "DROPLET_USER", "SSH_PRIVATE_KEY", "DROPLET_SSH_FINGERPRINT"):
                    self.assertIn(f"secrets.{secret}", text)

    def test_production_compose_publishes_only_the_web(self):
        for name, service in self.compose["services"].items():
            with self.subTest(service=name):
                for port in service.get("ports", []):
                    self.assertTrue(port.startswith("127.0.0.1:"), port)
        published = [name for name, s in self.compose["services"].items() if s.get("ports")]
        self.assertEqual(published, ["frontend"])
        self.assertNotIn("seed", self.compose["services"])


if __name__ == "__main__":
    unittest.main()
