"""Registry preflight and byte verification without npm credentials or a network."""
import base64
import hashlib
import io
import json
from pathlib import Path
import subprocess
import tarfile
import tempfile
import unittest
from unittest.mock import patch

from validation import npm_release as release


class NpmRelease(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.archive = Path(temp.name) / "ingenify.tgz"
        self.package = json.loads((Path(__file__).resolve().parents[1] / "package.json").read_text())
        self.package["version"] = "1.10.0"
        self.write_archive()
        self.tag = "v1.10.0"
        self.payload = self.archive.read_bytes()
        integrity = base64.b64encode(hashlib.sha512(self.payload).digest()).decode()
        self.url = "https://registry.npmjs.org/ingenify/-/ingenify-1.10.0.tgz"
        self.entry = {"dist": {"integrity": "sha512-" + integrity, "tarball": self.url}}
        self.registry = {"name": "ingenify", "dist-tags": {"latest": "1.9.9"}, "versions": {"1.9.9": {}}}

    def write_archive(self):
        body = json.dumps(self.package).encode()
        with tarfile.open(self.archive, "w:gz") as archive:
            info = tarfile.TarInfo("package/package.json")
            info.size = len(body)
            archive.addfile(info, io.BytesIO(body))

    def publish(self):
        self.registry["versions"]["1.10.0"] = self.entry
        self.registry["dist-tags"]["latest"] = "1.10.0"

    def read(self, url):
        if url == "https://registry.npmjs.org/ingenify":
            return json.dumps(self.registry).encode()
        self.assertEqual(url, self.url)
        return self.payload

    def test_only_absent_newer_version_can_publish_and_identical_retry_is_skipped(self):
        with patch.object(release, "read_url", self.read):
            self.assertEqual(release.check(self.tag, self.archive), "absent")
            self.publish()
            self.assertEqual(release.check(self.tag, self.archive), "published")
            self.assertEqual(release.check(self.tag, self.archive, verify=True), "published")

    def test_invalid_ref_or_destination_never_reaches_network(self):
        with patch.object(release, "read_url", side_effect=AssertionError):
            for tag in ("v1.9.9", "1.10.0", "v01.10.0", "v1.10.0-rc.1", "v1.10.0+build", "v1.10.0/foo"):
                with self.subTest(tag=tag), self.assertRaises(ValueError):
                    release.check(tag, self.archive)
            self.package["publishConfig"]["registry"] = "https://example.org"
            self.write_archive()
            with self.assertRaises(ValueError):
                release.check(self.tag, self.archive)

    def test_conflict_downgrade_and_registry_error_never_look_like_absence(self):
        with patch.object(release, "read_url", self.read):
            self.registry["dist-tags"]["latest"] = "2.0.0"
            self.registry["versions"]["2.0.0"] = {}
            with self.assertRaisesRegex(ValueError, "move latest back"):
                release.check(self.tag, self.archive)
            self.publish()
            self.payload = b"wrong bytes"
            with self.assertRaisesRegex(ValueError, "differs"):
                release.check(self.tag, self.archive)
            self.entry["dist"]["integrity"] = "sha512-wrong"
            with self.assertRaisesRegex(ValueError, "differs"):
                release.check(self.tag, self.archive)
        with patch.object(release, "read_url", side_effect=subprocess.CalledProcessError(22, "curl")):
            with self.assertRaises(subprocess.CalledProcessError):
                release.check(self.tag, self.archive)

    @patch.object(release.time, "sleep")
    def test_post_publish_waits_for_both_tarball_and_latest(self, sleep):
        missing = json.dumps(self.registry).encode()
        self.registry["versions"]["1.10.0"] = self.entry
        pending = json.dumps(self.registry).encode()
        self.publish()
        responses = [subprocess.CalledProcessError(22, "curl"), missing, pending, self.payload,
                     json.dumps(self.registry).encode(), self.payload]
        with patch.object(release, "read_url", side_effect=responses):
            self.assertEqual(release.check(self.tag, self.archive, verify=True), "published")
        self.assertEqual(sleep.call_count, 3)
        with patch.object(release, "read_url", return_value=missing):
            with self.assertRaisesRegex(ValueError, "Cannot confirm"):
                release.check(self.tag, self.archive, verify=True)
