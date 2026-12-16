"""Checks on the plugin manifests and the ZIP files for web chats."""
import io
import json
import re
import sys
import unittest
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
import build_packages as build  # noqa: E402


def load(name):
    return json.loads((ROOT / name).read_text(encoding="utf-8"))


class Manifests(unittest.TestCase):
    def test_name_and_version_agree(self):
        skill = (ROOT / "skills/plainscholar/SKILL.md").read_text(encoding="utf-8")
        version = re.search(r'version: "([\d.]+)"', skill).group(1)
        for name in ("plugin.json", ".claude-plugin/plugin.json"):
            self.assertEqual((load(name)["name"], load(name)["version"]), ("plainscholar", version), name)
        self.assertIn(f"version: {version}\n", (ROOT / "CITATION.cff").read_text(encoding="utf-8"))

    def test_author(self):
        for name in ("plugin.json", ".claude-plugin/plugin.json"):
            self.assertEqual(load(name)["author"]["name"], "Basharat Ali")


class Packages(unittest.TestCase):
    def setUp(self):
        self.files = {name: build.contents(data) for name, data in build.packages().items()}

    def test_short_description_fits_claude(self):
        self.assertLessEqual(len(build.SHORT), 200)
        text = self.files["plainscholar-skill.zip"]["plainscholar/SKILL.md"].decode("utf-8")
        self.assertIn("\ndescription: " + build.SHORT + "\n", text)

    def test_skill_zip_has_one_folder(self):
        self.assertEqual({n.split("/")[0] for n in self.files["plainscholar-skill.zip"]}, {"plainscholar"})

    def test_plugin_zip_layout(self):
        names = self.files["plainscholar-plugin.zip"]
        for name in ("plugin.json", ".claude-plugin/plugin.json", "skills/plainscholar/SKILL.md", "NOTICE"):
            self.assertIn(name, names)

    def test_dist_is_up_to_date(self):
        for name, data in build.packages().items():
            with zipfile.ZipFile(io.BytesIO((ROOT / "dist" / name).read_bytes())) as archive:
                self.assertIsNone(archive.testzip())
            self.assertEqual(build.contents((ROOT / "dist" / name).read_bytes()), build.contents(data),
                             "run python3 build_packages.py")


if __name__ == "__main__":
    unittest.main()
