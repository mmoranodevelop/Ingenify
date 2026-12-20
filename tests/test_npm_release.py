"""Registry preflight and byte verification without npm credentials or a network."""
import base64
from contextlib import redirect_stderr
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

    def read(self, url, deadline=None):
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

    def fake_clock(self):
        clock = self.enterContext(patch.object(release, "time"))
        clock.monotonic.return_value = 0
        def advance(seconds):
            self.assertGreater(seconds, 0)
            clock.monotonic.return_value += seconds
        clock.sleep.side_effect = advance
        self.enterContext(redirect_stderr(io.StringIO()))
        return clock

    def test_post_publish_waits_for_both_tarball_and_latest(self):
        clock = self.fake_clock()
        missing = json.dumps(self.registry).encode()
        self.registry["versions"]["1.10.0"] = self.entry
        pending = json.dumps(self.registry).encode()
        self.publish()
        responses = [subprocess.CalledProcessError(22, "curl"), missing, pending, self.payload,
                     json.dumps(self.registry).encode(), self.payload]
        with patch.object(release, "read_url", side_effect=responses):
            self.assertEqual(release.check(self.tag, self.archive, verify=True), "published")
        self.assertEqual(clock.sleep.call_count, 3)
        self.assertEqual(clock.monotonic(), 21)

    def test_delayed_metadata_and_cached_tarball_404_can_recover_in_last_minute(self):
        clock = self.fake_clock()
        def fetch(url, deadline):
            if clock.monotonic() >= 125:
                self.publish()
            if url == self.url and clock.monotonic() < 575:
                raise subprocess.CalledProcessError(22, "curl")
            return self.read(url)
        with patch.object(release, "read_url", side_effect=fetch):
            self.assertEqual(release.check(self.tag, self.archive, verify=True), "published")
        self.assertGreaterEqual(clock.monotonic(), 575)
        self.assertLess(clock.monotonic(), 600)

    def test_verify_budget_includes_network_time_and_expires_after_ten_minutes(self):
        clock = self.fake_clock()
        def slow_registry(url, deadline):
            self.assertLess(clock.monotonic(), 600)
            self.assertEqual(deadline, 600)
            clock.monotonic.return_value += min(5, deadline - clock.monotonic())
            return self.read(url)
        with patch.object(release, "read_url", side_effect=slow_registry):
            with self.assertRaisesRegex(ValueError, "Cannot confirm"):
                release.check(self.tag, self.archive, verify=True)
        self.assertEqual(clock.monotonic(), 600)

    def test_tarball_request_shares_remaining_metadata_budget(self):
        clock = self.fake_clock()
        self.publish()
        def curl(argv):
            self.assertEqual(float(argv[argv.index("--max-time") + 1]), 600 - clock.monotonic())
            clock.monotonic.return_value += 1
            return self.read(argv[-1])
        clock.monotonic.return_value = 597.5
        with patch.object(subprocess, "check_output", side_effect=curl) as request:
            self.assertEqual(release.registry_state("1.10.0", self.payload, deadline=600), "published")
            with self.assertRaises(TimeoutError):
                release.read_url(self.url, deadline=clock.monotonic())
            self.assertEqual(request.call_count, 2)

    def test_conflicts_stop_immediately_even_during_verification(self):
        clock = self.fake_clock()
        self.publish()
        self.payload = b"wrong bytes"
        with patch.object(release, "read_url", self.read):
            with self.assertRaisesRegex(ValueError, "differs"):
                release.check(self.tag, self.archive, verify=True)
        clock.sleep.assert_not_called()
