import json
import shutil
import subprocess
import sys
import tempfile
import unittest
import zipfile
from pathlib import Path
from unittest.mock import patch

from check_plugin import ROUTERS, catalog, check, direct_names
from package import HOSTS, build, validate_package
from runtime.flow import ROOT
from runtime.storage import checksum
from validation import publication


class PublicSource(unittest.TestCase):
    def test_ignore_private_projects_and_publication_notes(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp).resolve()
            shutil.copyfile(ROOT / ".gitignore", root / ".gitignore")
            subprocess.run(["git", "init", "--quiet"], check=True, cwd=root)
            for name in ("beta/new-app/demo.json", "docs/local/rilascio-1.0.md", "dist/private.zip", "build/demo.html",
                         "app/.ingenify/run.json", ".env.production", "local.key"):
                with self.subTest(path=name):
                    subprocess.run(["git", "check-ignore", "-q", name], check=True, cwd=root)

    def test_reject_staged_secret_even_after_local_edit(self):
        with tempfile.TemporaryDirectory() as tmp, patch.object(publication, "ROOT", Path(tmp).resolve()):
            subprocess.run(["git", "init", "--quiet"], check=True, cwd=tmp)
            readme = Path(tmp) / "README.md"
            readme.write_text("ghp_" + "A" * 36)
            subprocess.run(["git", "add", "README.md"], check=True, cwd=tmp)
            readme.write_text("clean")
            with self.assertRaisesRegex(ValueError, "credential"):
                publication.history()


class Distribution(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        temp = tempfile.TemporaryDirectory()
        cls.addClassCleanup(temp.cleanup)
        cls.root = Path(temp.name).resolve()
        cls.out = cls.root / "dist"
        cls.manifest = build(ROOT, cls.out)

    def test_reproducible_packages(self):
        self.assertEqual(self.manifest, build(ROOT, self.root / "second"))
        for line in self.manifest:
            value, name = line.split()
            self.assertEqual(checksum(self.out / name), value)

    def test_no_local_content(self):
        for host in HOSTS:
            archive = next(self.out.glob(f"ingenify-{host}-*.zip"))
            with zipfile.ZipFile(archive) as z:
                self.assertIsNone(z.testzip())
                self.assertEqual({s for s in z.namelist() if s.endswith("/SKILL.md")},
                                 {f"skills/{n}/SKILL.md" for n in direct_names(catalog(ROOT))})
                for name in z.namelist():
                    self.assertFalse(any(token in name for token in ("docs/local", ".git/", "tests/",
                                    ".ingenify/", "__pycache__", "2160x720")))
                    self.assertNotIn(b"/Users/", z.read(name))

    def test_native_entries_identify_the_provider_and_resolve_their_own_procedure(self):
        names = direct_names(catalog(ROOT))
        for host in HOSTS:
            with zipfile.ZipFile(next(self.out.glob(f"ingenify-{host}-*.zip"))) as archive:
                for name in names:
                    with self.subTest(host=host, skill=name):
                        entry = archive.read(f"skills/{name}/SKILL.md").decode()
                        self.assertIn('description: "Ingenify: ', entry.split("---\n", 2)[1])
                        prefix = "skills/ingenify/references/procedures"
                        self.assertIn(f"`{prefix}/clarify-request/procedure.md`", entry)
                        if name not in ROUTERS:
                            target = f"{prefix}/{name}/procedure.md"
                            self.assertIn(f"Read `{target}`", entry)
                            self.assertTrue(archive.read(target).strip())

    def test_package_rejects_extras(self):
        other = self.root / "unexpected"
        shutil.copytree(self.out / "plugins/openai", other)
        (other / ".env").write_text("private")
        with self.assertRaises(ValueError):
            validate_package(ROOT, other, "openai")

    def test_release_root_is_reserved_for_publication(self):
        extra = self.out / "personal.txt"
        extra.write_text("unrelated")
        try:
            with self.assertRaisesRegex(ValueError, "inventory"):
                publication.archives(self.out)
        finally:
            extra.unlink()
        with tempfile.TemporaryDirectory(dir=self.out):
            with self.assertRaisesRegex(ValueError, "inventory"):
                publication.archives(self.out)

    def test_project_handoff(self):
        project = self.root / "shared"
        project.mkdir()
        def cli(host, *args):
            script = self.out / "plugins" / host / "skills/ingenify/scripts/ingenify.py"
            return json.loads(subprocess.check_output([sys.executable, str(script), "--project", str(project), *args]))
        run = cli("openai", "run", "start", "new-project", "evaluate", "A bakery pilot", "--until", "experiment")
        for host in HOSTS:
            plan = cli(host, "run", "next")
            self.assertEqual(plan["sequence"], run["sequence"])
            self.assertEqual(plan["assignment"]["role"], "sampler")
            for key in ["role_file", "procedure"]:
                resource = Path(plan["assignment"][key])
                self.assertTrue(resource.is_file() and resource.is_relative_to(self.out / "plugins" / host))
        name = f".ingenify/runs/{run['id']}/reports/idea.json"
        from fixtures.boxes_case import REPORTS
        (project / name).write_text(json.dumps(dict(REPORTS["idea"], summary="Pilot")))
        item = cli("claude", "evidence", "idea", name)
        cli("grok", "run", "pause")
        self.assertIsNone(cli("cursor", "run", "next")["assignment"])
        resumed = cli("antigravity", "run", "resume")
        self.assertEqual(resumed["id"], run["id"])
        self.assertIn(item["id"], resumed["steps"][0]["evidence"])
        self.assertEqual(cli("gemini", "validate")["next"]["id"], "market")
        self.assertEqual(cli("claude", "run", "next")["assignment"]["step"], "market")
        self.assertEqual(cli("cursor", "run", "status")["next"]["id"], "market")

    def test_installed_read_only_runtime(self):
        for name in HOSTS:
            with self.subTest(name=name):
                holder = self.out / "plugins" / name
                script = holder / "skills/ingenify/scripts/ingenify.py"
                for path in holder.rglob("*"):
                    if path.is_file():
                        path.chmod(0o444)
                project = self.root / f"demo-{name}"
                project.mkdir()
                def cli(*args):
                    subprocess.run([sys.executable, str(script), "--project", str(project), *args],
                                   check=True, stdout=subprocess.PIPE)
                cli("run", "start", "new-project", "explore", "A test", "--until", "experiment")
                cli("validate")
                cli("dashboard")
                self.assertTrue((project / ".ingenify/dashboard.html").exists())
                self.assertFalse(list(holder.rglob("__pycache__")))

    def test_private_notes_cannot_break_checker(self):
        src = self.root / "source"
        shutil.copytree(ROOT, src, ignore=shutil.ignore_patterns(".git","dist","build","beta","local","__pycache__",
                        ".ingenify", ".env*", ".venv", "node_modules", "*.key", "*.pem", ".npmrc"))
        (src / "docs/local").mkdir()
        (src / "docs/local/ignored.md").write_text("arena teach reflect ketchup unslop swarm tdd")
        self.assertEqual(check(src), [])
        (src / "skills/launch/SKILL.md").unlink()
        self.assertTrue(check(src))
