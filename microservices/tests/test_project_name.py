"""The former project name only remains where it is needed: history, specs and the data migration."""
import subprocess
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
FORMER_NAME = "fuchibol"
ALLOWED = (
    ".specify/memory/constitution.md",
    "docker/migration/",
    "docs/en/brand.md",
    "docs/en/rename-migration.md",
    "docs/es/marca.md",
    "docs/es/migracion-nombre.md",
    "microservices/rename_migration/",
    "microservices/tests/test_project_name.py",
    "specs/",
)


def project_files():
    """Files in git plus new ones, without those that git ignores."""
    try:
        result = subprocess.run(
            ["git", "ls-files", "-z", "--cached", "--others", "--exclude-standard"],
            cwd=ROOT, capture_output=True, check=True,
        )
    except (OSError, subprocess.CalledProcessError):
        raise unittest.SkipTest("needs git and the repository")
    return [name for name in result.stdout.decode("utf-8").split("\0") if name]


def find_former_name(name):
    if FORMER_NAME in name.lower():
        yield f"{name} (file name)"
    path = ROOT / name
    if path.is_file():  # a deleted file stays in the list until the deletion is committed
        lines = path.read_text(encoding="utf-8", errors="ignore").lower().splitlines()
        yield from (f"{name}:{number}" for number, line in enumerate(lines, 1) if FORMER_NAME in line)


class ProjectNameTest(unittest.TestCase):
    def test_former_name_is_not_used(self):
        files = [name for name in project_files() if not name.startswith(ALLOWED)]
        self.assertGreater(len(files), 100)
        found = [place for name in files for place in find_former_name(name)]
        self.assertEqual(found, [], "use onceo instead of the former name")


if __name__ == "__main__":
    unittest.main()
