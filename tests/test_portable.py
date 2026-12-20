"""Portable setup and recovery in temporary homes, never the developer's profile."""
import json
import os
import re
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

import install
from runtime.flow import ROOT
from runtime.state import control, restore, start
from runtime.storage import Project
from usage import summary


class Portable(unittest.TestCase):
    def setUp(self):
        work = tempfile.TemporaryDirectory()
        self.addCleanup(work.cleanup)
        self.root = Path(work.name).resolve()
        self.base = self.root / ".agents/skills"

    def cli(self, *args):
        env = dict(os.environ, HOME=str(self.root), USERPROFILE=str(self.root))
        return subprocess.check_output([sys.executable, "-B", ROOT / "scripts/install.py", *args],
                                       cwd=self.root, env=env, text=True)

    def test_installed_pair_resolves_paths_and_runs_offline(self):
        self.assertIn("Installed", self.cli())
        self.assertEqual(sorted(p.name for p in self.base.iterdir()), install.NAMES)
        self.assertEqual(len(list(self.base.rglob("SKILL.md"))), len(install.NAMES))
        for doc in self.base.rglob("*.md"):
            for name in re.findall(r"\x60(skills/[\w./-]+)\x60", doc.read_text(encoding="utf-8")):
                self.assertTrue((self.base.parent / name).exists(), (doc, name))
        self.assertTrue((self.base / "ingenify/LICENSE").is_file())
        runtime = self.base / "ingenify/scripts/ingenify.py"
        project = self.root / "project"
        project.mkdir()
        def execute(*args):
            return json.loads(subprocess.check_output([sys.executable, runtime, *args], cwd=project))
        self.assertTrue(execute("doctor")["writable"])
        self.assertFalse((project / ".ingenify").exists())
        run = execute("run", "start", "change", "bug", "Private bug report")
        self.assertEqual(execute("run", "status")["run"]["id"], run["id"])
        self.assertIn("Verified", self.cli("status"))
        self.assertIn("Already current", self.cli())
        self.assertIn("Removed", self.cli("remove"))
        self.assertTrue((project / ".ingenify/run.json").exists())
        self.assertIn("Already absent", self.cli("remove"))

    def test_project_claude_and_custom_destinations(self):
        project = self.root / "with spaces"
        project.mkdir()
        self.cli("--claude", "--project", project)
        self.assertTrue(install.inspect(project / ".claude/skills"))
        self.cli("--dir", self.root / "custom/skills")
        self.assertTrue(install.inspect(self.root / "custom/skills"))
        self.assertFalse(self.base.exists())

    def test_no_overwrites_or_link_traversal(self):
        with self.assertRaises(ValueError):
            install.manage(self.base, "status")
        self.assertFalse(self.base.exists())
        self.base.mkdir(parents=True)
        other = self.root / "private"
        other.mkdir()
        link = self.base / "ingenify-scale"
        link.symlink_to(other, target_is_directory=True)
        with self.assertRaises(ValueError):
            install.manage(self.base, "install")
        link.unlink()
        link.mkdir()
        with self.assertRaises(ValueError):
            install.manage(self.base, "install")
        self.assertFalse((self.base / "ingenify").exists())
        link.rmdir()
        install.manage(self.base, "install")
        custom = link / "custom.md"
        custom.write_text("local")
        for action in ("install", "status", "update", "remove"):
            with self.assertRaises(ValueError):
                install.manage(self.base, action)
            self.assertEqual(custom.read_text(), "local")
            self.assertTrue((self.base / "ingenify").is_dir())

    def test_rollback_after_second_rename_fails(self):
        install.manage(self.base, "install")
        original = install.prepare
        rename = Path.rename
        def new_version(folder):
            original(folder)
            for name in install.NAMES:
                tree = folder / name
                (tree / "added.md").write_text("new")
                path = tree / install.RECEIPT
                data = json.loads(path.read_text())
                data["sha256"] = install.fingerprint(tree)
                path.write_text(json.dumps(data))
        def interrupt(source, dest):
            if source.name == "ingenify-scale" and dest.parent == self.base:
                raise OSError("Mock failed install")
            return rename(source, dest)
        with patch.object(install, "prepare", new_version):
            with patch.object(Path, "rename", interrupt), self.assertRaisesRegex(OSError, "Mock failed"):
                install.manage(self.base, "update")
            self.assertTrue(install.inspect(self.base))
            self.assertEqual(list(self.base.rglob("added.md")), [])
            self.assertEqual(install.manage(self.base, "update"), "Updated")
            self.assertEqual(len(list(self.base.rglob("added.md"))), len(install.NAMES))
            self.assertTrue(install.inspect(self.base))

    def test_local_counts_are_read_only_and_follow_restore(self):
        project = Project(self.root)
        self.assertEqual(summary(self.root)["recorded_runs"], 0)
        self.assertFalse(project.base.exists())
        with project.writer():
            run = start(project, "change", "bug", "Private bug")
            control(project, "pause", run)
            control(project, "archive", run)
        counts = {"recorded_runs": 1, "by_saved_status": {"paused": 1}}
        self.assertEqual(summary(self.root), counts)
        with project.writer():
            restore(project, run["id"])
        self.assertEqual(summary(self.root), counts)
        with project.writer():
            control(project, "archive", run)
            start(project, "change", "feature", "Private feature")
        result = summary(self.root)
        self.assertEqual(result, {"recorded_runs": 2, "by_saved_status": {"paused": 1, "active": 1}})
        self.assertNotIn("Private", json.dumps(result))
