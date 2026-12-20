"""Regression cases for catalog, scope boundaries and editorial checks."""
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

from check_plugin import catalog, direct_names, ROUTERS
from runtime.flow import ROOT
from runtime.writing import compare


class Quality(unittest.TestCase):
    def setUp(self):
        work = tempfile.TemporaryDirectory()
        self.addCleanup(work.cleanup)
        self.root = Path(work.name).resolve()

    def cli(self, *args, succeeds=True):
        result = subprocess.run([sys.executable, "-B", ROOT / "scripts/ingenify.py", *args],
                                text=True, capture_output=True, cwd=self.root)
        self.assertEqual(result.returncode == 0, succeeds, result.stderr + result.stdout[:160])
        return json.loads(result.stdout) if succeeds else result.stderr

    def test_scope_must_match_before_writing(self):
        for reason in ("complex", "ambiguous", "high-impact", "explicit"):
            args = ["run", "start", "change", "feature", "Booking only", "--scope-reason", reason]
            self.assertIn("approval", self.cli(*args, succeeds=False))
            self.assertIn("approval", self.cli(*args, "--approved-through", "deploy", succeeds=False))
            self.assertFalse((self.root / ".ingenify").exists())

    def test_scope_survives_resume_and_boundaries_cannot_silently_change(self):
        run = self.cli("run", "start", "change", "feature", "Booking, no payment changes",
                       "--scope-reason", "complex", "--until", "plan", "--approved-through", "plan")
        self.cli("run", "pause")
        saved = self.root / ".ingenify/run.json"
        previous = saved.read_bytes()
        for args in (["--until", "deploy"], ["--until", "deploy", "--approved-through", "review"]):
            self.cli("run", "resume", *args, succeeds=False)
            self.assertEqual(saved.read_bytes(), previous)
        self.assertEqual(self.cli("run", "resume")["brief"]["scope"], run["brief"]["scope"])
        self.assertEqual(self.cli("run", "resume", "--until", "review", "--approved-through", "review")
                         ["brief"]["scope"]["through"], "review")
        data = json.loads(saved.read_text())
        data["until"] = "deploy"
        saved.write_text(json.dumps(data))
        self.assertIn("Scope differs", self.cli("validate", succeeds=False))

    def test_editorial_examples(self):
        for case in json.loads((ROOT / "tests/scenarios/editorial.json").read_text()):
            with self.subTest(case=case):
                self.assertIs(compare(case["before"], case["after"])["review_required"], case["review"])
                self.assertFalse(compare(case["after"], case["after"])["review_required"])

    def test_editorial_tool_is_read_only_and_returns_counts(self):
        (self.root / "before").write_text("Call `private-example` with {name}.")
        (self.root / "after").write_text("Call `example` with {name}.")
        result = self.cli("writing-check", "before", "after")
        self.assertEqual(result, {"review_required": True, "added": {"inline": 1}, "removed": {"inline": 1}})
        self.cli("writing-check", "../outside", "after", succeeds=False)
        self.assertEqual({p.name for p in self.root.iterdir()}, {"before", "after"})

    def test_catalog_lists_every_independent_entry_once(self):
        index = catalog(ROOT)
        available = direct_names(index)
        self.assertTrue(ROUTERS | {"clarify-request", "writing", "interface-design", "market-research",
                                   "plain-code", "code-review", "architecture"} <= available)
        self.assertTrue({"deploy", "independent-review", "split-work"}.isdisjoint(available))
        self.assertEqual(len({index[n]["example"] for n in available}), len(available))
