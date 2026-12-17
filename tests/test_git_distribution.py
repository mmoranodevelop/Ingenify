"""Exercise one-repository distribution without staging changes in a developer checkout."""
import json
import shutil
import subprocess
import sys
import tempfile
import unittest
import zipfile
from pathlib import Path

from package import HOSTS, build, catalogs, sync
from runtime.flow import ROOT


class GitDistribution(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        temp = tempfile.TemporaryDirectory()
        cls.addClassCleanup(temp.cleanup)
        cls.base = Path(temp.name).resolve()
        cls.export = cls.base / "export"
        build(ROOT, cls.export)

    def checkout(self, name):
        clone = self.base / name
        clone.mkdir()
        for src in ("skills", "agents", "rules", "templates", "scripts", "manifests", "assets", "schemas", ".github"):
            shutil.copytree(ROOT / src, clone / src, ignore=shutil.ignore_patterns("__pycache__"))
        (clone / "docs").mkdir()
        for doc in (ROOT / "docs").glob("*.md"):
            shutil.copyfile(doc, clone / "docs" / doc.name)
        for src in ("README.md", "LICENSE", "NOTICE", "PRIVACY.md", "CHANGELOG.md", "SECURITY.md", ".gitignore"):
            shutil.copyfile(ROOT / src, clone / src)
        sync(clone, self.export, write=True)
        return clone

    def test_catalogs_select_complete_plugins(self):
        paths = {".claude-plugin/marketplace.json": "plugins/claude",
                 ".cursor-plugin/marketplace.json": "plugins/cursor",
                 ".agents/plugins/marketplace.json": "plugins/openai"}
        self.assertEqual(set(catalogs(ROOT)), set(paths))
        for path, target in paths.items():
            items = json.loads((self.export / path).read_text())["plugins"]
            self.assertEqual([item["name"] for item in items], ["ingenify"])
            source = items[0]["source"]
            name = source["path"] if isinstance(source, dict) else source
            self.assertEqual(Path(name), Path(target))
            self.assertTrue((self.export / name / "skills/ingenify/SKILL.md").is_file())
        for host in HOSTS:
            plugin = self.export / "plugins" / host
            with zipfile.ZipFile(next(self.export.glob(f"ingenify-{host}-*.zip"))) as archive:
                self.assertEqual(set(archive.namelist()),
                                 {p.relative_to(plugin).as_posix() for p in plugin.rglob("*") if p.is_file()})
                self.assertFalse(any(name.endswith("/marketplace.json") for name in archive.namelist()))
                for name in archive.namelist():
                    self.assertEqual(archive.read(name), (plugin / name).read_bytes())

    def test_sync_repairs_drift_and_preserves_unknown_files(self):
        root = self.checkout("drift")
        for path in ("plugins/openai/README.md", ".claude-plugin/marketplace.json"):
            (root / path).write_text("stale")
            with self.assertRaisesRegex(ValueError, "Stale Git"):
                sync(root, self.export)
            self.assertEqual((root / path).read_text(), "stale")
            sync(root, self.export, write=True)
        subprocess.run(["git", "init", "--quiet"], cwd=root, check=True)
        unknown = root / "plugins/cursor/private.txt"
        unknown.write_text("untracked")
        with self.assertRaisesRegex(ValueError, "Review unexpected"):
            sync(root, self.export, write=True)
        self.assertEqual(unknown.read_text(), "untracked")

    def test_only_clean_tracked_obsolete_outputs_are_pruned(self):
        root = self.checkout("prune")
        def git(*args):
            subprocess.run(["git", "-c", "user.name=Test", "-c", "user.email=test@example.com",
                            "-c", "commit.gpgsign=false", "-c", "core.hooksPath=/dev/null", *args],
                           cwd=root, check=True)
        git("init", "--quiet")
        old = root / "plugins/claude/obsolete.md"
        old.write_text("old")
        git("add", "plugins/claude/obsolete.md")
        git("commit", "--quiet", "-m", "Fixture")
        old.write_text("local edits")
        with self.assertRaisesRegex(ValueError, "Review unexpected"):
            sync(root, self.export, write=True)
        old.write_text("old")
        sync(root, self.export, write=True)
        self.assertFalse(old.exists())

    def test_tag_requires_manifest_version_and_fresh_trees(self):
        root = self.checkout("tag")
        def verify(tag):
            return subprocess.run([sys.executable, "-B", "scripts/package.py", "--tag", tag],
                                  text=True, capture_output=True, cwd=root)
        tag = "v" + json.loads((root / "manifests/plugin.json").read_text())["version"]
        self.assertNotEqual(verify(tag + "-other").returncode, 0)
        self.assertEqual(verify(tag).returncode, 0)
        (root / "plugins/openai/plugin.json").unlink()
        self.assertIn("Stale Git distribution", verify(tag).stderr)
        self.assertFalse((root / "plugins/openai/plugin.json").exists())
