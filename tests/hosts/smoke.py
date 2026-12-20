"""Install and remove local bundles in disposable user profiles."""
import json
import os
import shutil
import subprocess
import sys
import tempfile
from threading import Timer
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
DIST = Path(os.environ.get("INGENIFY_TEST_DIST", ROOT / "dist")).resolve()
sys.path.insert(0, str(ROOT / "scripts"))
from validation.publication import archives
from package import catalogs, sync
from check_plugin import catalog, direct_names

CLIENTS = {"claude": "claude", "codex": "openai", "cursor-agent": "cursor",
           "grok": "grok", "agy": "antigravity", "gemini": "gemini"}


def codex_inventory(env, cwd):
    """Use only the local skills inventory. Do not start a conversation or model turn."""
    with subprocess.Popen(["codex", "app-server"], env=env, cwd=cwd, stdin=subprocess.PIPE,
                          stdout=subprocess.PIPE, stderr=subprocess.DEVNULL, text=True) as proc:
        timer = Timer(25, proc.kill)
        timer.start()
        try:
            def request(method, params, message_id=None):
                message = {"method": method, "params": params}
                if message_id:
                    message["id"] = message_id
                print(json.dumps(message), file=proc.stdin, flush=True)
                if message_id:
                    for line in proc.stdout:
                        response = json.loads(line)
                        if response.get("id") == message_id:
                            assert "result" in response, response.get("error")
                            return response["result"]
                    raise AssertionError("Codex did not return " + method)

            request("initialize", {"clientInfo": {"name": "ingenify-check", "version": "1"},
                                   "capabilities": {"experimentalApi": True}}, 1)
            request("initialized", {})
            data = request("skills/list", {"cwds": [str(cwd)], "forceReload": True}, 2)
            return {skill["name"].removeprefix("ingenify:") for group in data["data"] for skill in group["skills"]
                    if skill["name"].startswith("ingenify:") and skill["enabled"]
                    and skill["description"].startswith("Ingenify:")}
        finally:
            timer.cancel()
            proc.kill()


def exercise(name, host):
    expected = direct_names(catalog(ROOT))
    with tempfile.TemporaryDirectory() as temp:
        base = Path(temp)
        home = base / "home"
        home.mkdir()
        target = base / "Ingenify"
        shutil.copytree(ROOT / "plugins", target / "plugins")
        for path in catalogs(ROOT):
            (target / path).parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(ROOT / path, target / path)
        plugin = target / "plugins" / host
        env = dict(PATH=os.environ["PATH"], HOME=str(home), TMPDIR=temp,
                   CODEX_HOME=str(home / ".codex"), GROK_HOME=str(home / ".grok"),
                   CLAUDE_CONFIG_DIR=str(home / ".claude"), DISABLE_AUTOUPDATER="1",
                   CLAUDE_CODE_DISABLE_NONESSENTIAL_TRAFFIC="1", NO_COLOR="1")
        (home / ".codex").mkdir()

        def run(*args, consent=False):
            res = subprocess.run([name, *args], env=env, cwd=base, timeout=50, text=True,
                                 stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
                                 input="y\n" if consent else "")
            print(name, *args[:3], res.returncode, res.stdout[-550:].strip(), flush=True)
            res.check_returncode()
            return res.stdout

        run("--version")
        item = "ingenify@ingenify-tools"
        def version(path, value):
            manifest = plugin / path
            data = json.loads(manifest.read_text())
            old = data["version"]
            data["version"] = value
            manifest.write_text(json.dumps(data))
            return old

        if host == "claude":
            run("plugin", "validate", str(plugin), "--strict", "--profile", "directory")
            run("plugin", "validate", str(target), "--strict")
            current = version(".claude-plugin/plugin.json", "0.9.9")
            run("plugin", "install", "ingenify", "--marketplace", str(target))
            assert "ingenify" in run("plugin", "list")
            version(".claude-plugin/plugin.json", current)
            run("plugin", "update", item)
            assert current in run("plugin", "list")
            inventory = run("plugin", "details", item)
            assert all(skill in inventory for skill in expected), "Missing Claude skill"
            run("plugin", "uninstall", item)
        if host == "openai":
            current = version("plugin.json", "0.9.9")
            run("plugin", "marketplace", "add", str(target))
            run("plugin", "add", item)
            assert "ingenify" in run("plugin", "list")
            # Filesystem catalogs have no Git refresh. Reinstall from a changed snapshot.
            run("plugin", "remove", item)
            version("plugin.json", current)
            run("plugin", "add", item)
            assert "installed, enabled" in run("plugin", "list")
            assert codex_inventory(env, base) == expected, "Missing Codex skill"
            run("plugin", "remove", item)
        if host in ("grok", "cursor"):
            run("plugin", "validate", str(plugin))
            if host == "cursor":
                assert "ingenify" in run("plugin", "marketplace", "add", str(target)).lower()
                assert "Ingenify" in run("plugin", "marketplace", "list")
            run("plugin", "install", str(plugin), "--trust")
            details = run("plugin", "details", "ingenify")
            assert "ingenify" in details
            inventory = json.loads(run("inspect", "--json"))
            assert {s["name"] for s in inventory["skills"] if s["source"].get("plugin_name") == "ingenify"
                    and s["description"].startswith("Ingenify:")} == expected
            run("plugin", "update", "ingenify")
            run("plugin", "uninstall", "ingenify")
        if host == "antigravity":
            components = json.loads(run("plugin", "validate", str(plugin), "--strict", "--json"))["components"]
            assert (components["skills"], components["agents"], components["rules"]) == (len(direct_names(catalog(ROOT))), 9, 1)
            run("plugin", "install", str(plugin))
            assert any(row["name"] == "ingenify" and set(row["skills"]) == expected
                       for row in json.loads(run("plugin", "list", "--json")))
            run("plugin", "uninstall", "ingenify")
        if host == "gemini":
            run("extensions", "install", str(plugin), "--consent", consent=True)
            listed = run("extensions", "list")
            assert all(f"{skill}: Ingenify:" in listed for skill in expected)
            run("extensions", "uninstall", "ingenify")


if __name__ == "__main__":
    if not __debug__:
        sys.exit("Run with assertions enabled")
    selected = list(dict.fromkeys(sys.argv[1:])) or list(CLIENTS)
    if set(selected) - CLIENTS.keys():
        sys.exit("Select clients from " + ", ".join(CLIENTS))
    archives(DIST)
    sync(ROOT, DIST)
    failed = []
    passed = []
    for name in selected:
        if not shutil.which(name):
            print(f"UNAVAILABLE {name}")
            if sys.argv[1:]:
                failed.append(name)
            continue
        try:
            exercise(name, CLIENTS[name])
            passed.append(name)
        except (OSError, ValueError, KeyError, subprocess.SubprocessError, AssertionError) as err:
            print("FAILED", name, str(err))
            failed.append(name)
    print("PASSED", ", ".join(passed) or "none")
    sys.exit(bool(failed) or not passed)
