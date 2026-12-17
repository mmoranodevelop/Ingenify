"""Install and remove local bundles in disposable user profiles."""
import json
import os
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
DIST = ROOT / "dist"
sys.path.insert(0, str(ROOT / "scripts"))
from validation.publication import archives
from package import catalogs, sync

CLIENTS = {"claude": "claude", "codex": "openai", "cursor-agent": "cursor",
           "grok": "grok", "agy": "antigravity", "gemini": "gemini"}


def exercise(name, host):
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
            run("plugin", "remove", item)
        if host in ("grok", "cursor"):
            run("plugin", "validate", str(plugin))
            if host == "cursor":
                assert "ingenify" in run("plugin", "marketplace", "add", str(target)).lower()
                assert "Ingenify" in run("plugin", "marketplace", "list")
            run("plugin", "install", str(plugin), "--trust")
            details = run("plugin", "details", "ingenify")
            assert "ingenify" in details
            run("plugin", "update", "ingenify")
            run("plugin", "uninstall", "ingenify")
        if host == "antigravity":
            components = json.loads(run("plugin", "validate", str(plugin), "--strict", "--json"))["components"]
            assert (components["skills"], components["agents"], components["rules"]) == (2, 9, 1)
            run("plugin", "install", str(plugin))
            assert "ingenify" in run("plugin", "list", "--json")
            run("plugin", "uninstall", "ingenify")
        if host == "gemini":
            run("extensions", "install", str(plugin), "--consent", consent=True)
            assert "ingenify-scale" in run("extensions", "list")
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
