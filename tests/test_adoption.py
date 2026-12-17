"""Check public and owner reports against GitHub and npm response fixtures."""
import io
import json
import subprocess
import unittest
from unittest.mock import patch

import adoption


def fixture(path, *args):
    if path == "":
        return json.dumps({"stargazers_count": 8, "forks_count": 2})
    if path.startswith("/releases?"):
        def release(tag, **extra):
            return dict({"id": 42, "tag_name": tag, "prerelease": False, "draft": False,
                         "assets": [{"name": "ingenify-openai-1.0.1.zip", "download_count": 3},
                                    {"name": "ingenify-openai.zip", "download_count": 2},
                                    {"name": "ingenify.tgz", "download_count": 4},
                                    {"name": "SHA256SUMS", "download_count": 9}]}, **extra)
        return json.dumps([[release("v1.0.2", draft=True), release("v1.0.1"), release("<html>")],
                           [release("v1.0.0", reactions={"heart": 2})]])
    if path == "/releases/42/reactions?per_page=100":
        return "+1\nrocket\n+1\neyes\n"
    if path == "/traffic/clones":
        raise subprocess.CalledProcessError(1, ["gh"])
    if path == "/traffic/views":
        return json.dumps({"count": 3, "uniques": 1, "views": []})
    raise AssertionError(path)


class Adoption(unittest.TestCase):
    @patch.object(adoption, "urlopen", return_value=io.BytesIO(
        b'{"package":"ingenify","downloads":0,"start":"2026-12-10","end":"2026-12-16"}'))
    @patch.object(adoption, "api", side_effect=fixture)
    def test_public_counts_are_separate_and_skip_private_api(self, api, request):
        data = adoption.collect(public=True)
        request.assert_called_once_with(adoption.NPM_WEEK, timeout=10)
        self.assertFalse(any("/traffic/" in c.args[0] for c in api.call_args_list))
        self.assertNotIn("clones", data)
        self.assertEqual([r["tag"] for r in data["releases"]], ["v1.0.1", "v1.0.0"])
        self.assertEqual(data["releases"][0]["reactions"], {"installed": 2, "first_task": 1, "repeat_use": 0})
        self.assertEqual(data["releases"][1]["reactions"]["repeat_use"], 2)
        body = adoption.report(data)
        self.assertIn("0 from 2026-12-10 through 2026-12-16", body)
        self.assertIn("| 4 | 5 | 2 | 1 | 0 |", body)
        self.assertNotIn("SHA256SUMS", body)
        self.assertNotIn("<html>", body)

    @patch.object(adoption, "urlopen", side_effect=TimeoutError)
    @patch.object(adoption, "api", side_effect=fixture)
    def test_missing_traffic_is_not_zero(self, api, request):
        with patch("sys.stderr", new_callable=io.StringIO) as stderr:
            data = adoption.collect(public=False)
            self.assertIn("clones unavailable", stderr.getvalue())
        self.assertIsNone(data["clones"])
        self.assertIsNone(data["npm_week"])
        self.assertIn("seven days — unavailable", adoption.report(data))
        self.assertEqual(data["views"]["uniques"], 1)
        self.assertIn("unavailable", adoption.report(data))

    def test_invalid_npm_responses_do_not_reach_markdown(self):
        valid = dict(package="ingenify", downloads=32, start="2026-12-10", end="2026-12-16")
        for change in ({"downloads": -1}, {"downloads": True}, {"downloads": "32"},
                       {"package": "another"}, {"start": "2026-12-01"}, {"end": "<script>"}):
            payload = io.BytesIO(json.dumps(valid | change).encode())
            with self.subTest(change=change), patch.object(adoption, "urlopen", return_value=payload):
                self.assertIsNone(adoption.npm_week())
