"""Reject release regressions before a package leaves the checkout."""
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
from package import HOSTS, build
from runtime.flow import ROOT
from runtime.storage import checksum, read
from validation import publication
from validation.publication import archives, inspect


class Publication(unittest.TestCase):
    def test_release_assets_are_exact_and_match_the_download_link(self):
        with tempfile.TemporaryDirectory() as tmp:
            out = Path(tmp).resolve()
            dist, target = out / "dist", out / "release"
            build(ROOT, dist)
            version = read(ROOT / "manifests/plugin.json")["version"]
            names = {f"ingenify-{host}-{version}.zip" for host in HOSTS}
            alias = "ingenify-openai.zip"
            publication.stage_release(dist, target)
            self.assertEqual({p.name for p in target.iterdir()}, names | {alias, "SHA256SUMS"})
            self.assertEqual((target / alias).read_bytes(), (dist / f"ingenify-openai-{version}.zip").read_bytes())
            expected = sorted(f"{checksum(target / name)}  {name}" for name in names | {alias})
            self.assertEqual((target / "SHA256SUMS").read_text().splitlines(), expected)
            self.assertIn(f"/releases/latest/download/{alias}", (ROOT / "README.md").read_text())
            with self.assertRaises(FileExistsError):
                publication.stage_release(dist, target)
            (dist / f"ingenify-openai-{version}.zip").write_bytes(b"corrupt")
            with self.assertRaisesRegex(ValueError, "checksums"):
                publication.stage_release(dist, out / "invalid")
            self.assertFalse((out / "invalid").exists())

    def test_private_paths(self):
        for path in ("beta/test/README.md", "sub/.ingenify/run.json", "docs/local/release.md",
                     "release/BETA/notes.txt", "secrets/id_ed25519", "env/.env.local",
                     "dist/package.zip", "build/benchmark/key.json", "temp/debug.log",
                     "notes/.venv/bin/python", ".coverage", "test/.pytest_cache/report"):
            with self.subTest(path=path), self.assertRaises(ValueError):
                inspect(path, b"private")

    def test_removed_build_output_is_still_checked_in_history(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp).resolve()

            def git(*args):
                subprocess.run(["git", "-c", "user.name=Test", "-c", "user.email=test@example.com",
                                "-c", "commit.gpgsign=false", "-c", "core.hooksPath=/dev/null", *args],
                               cwd=root, check=True)

            git("init", "--quiet")
            (root / "build").mkdir()
            generated = root / "build/report.json"
            generated.write_text("{}")
            git("add", "-f", "build/report.json")
            git("commit", "--quiet", "-m", "Build output")
            generated.rename(root / "public.json")
            git("add", "-A")
            git("commit", "--quiet", "-m", "Move file")
            with patch.object(publication, "ROOT", root):
                publication.candidate()
                with self.assertRaisesRegex(ValueError, "build/report.json"):
                    publication.history()

    def test_tampering(self):
        with tempfile.TemporaryDirectory() as tmp:
            out = Path(tmp).resolve()
            build(ROOT, out)
            archives(out)
            archive = next(out.glob("ingenify-openai-*.zip"))
            checks = out / "SHA256SUMS"
            catalog = out / ".claude-plugin/marketplace.json"
            for path, data in [(archive, archive.read_bytes() + b"hidden"),
                               (checks, checks.read_bytes().splitlines()[0] + b"\n"),
                               (catalog, b"{}"), (out / "old.zip", b""),
                               (out / "plugins/claude/private.txt", b""),
                               (out / "plugins/cursor/.env", b"")]:
                old = path.read_bytes() if path.exists() else None
                try:
                    path.write_bytes(data)
                    with self.subTest(path=path.name), self.assertRaises(ValueError):
                        archives(out)
                finally:
                    if old is None:
                        path.unlink()
                    else:
                        path.write_bytes(old)


if __name__ == "__main__":
    unittest.main()
