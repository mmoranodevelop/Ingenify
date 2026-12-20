"""Compare a trusted 1.2.0 checkout with this candidate in disposable homes."""
import json
import os
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]


def check(base, manager):
    def invoke(source, action):
        command = (["node", source / "cli/ingenify.mjs", action, "--only", "portable", "--yes"]
                   if manager == "node" else [sys.executable, "-B", source / "scripts/install.py", action])
        return subprocess.check_output(command, cwd=home, env=env, text=True, timeout=30)

    with tempfile.TemporaryDirectory() as work:
        home = Path(work).resolve()
        env = dict(PATH=os.environ["PATH"], HOME=str(home), USERPROFILE=str(home))
        skills = home / ".agents/skills"
        other = skills / "writing/SKILL.md"
        other.parent.mkdir(parents=True)
        other.write_text("Another provider")
        invoke(base, "install")
        assert {p.name for p in skills.iterdir()} == {"writing", "ingenify", "ingenify-scale"}
        invoke(ROOT, "update")
        invoke(ROOT, "doctor" if manager == "node" else "status")
        catalog = json.loads((skills / "ingenify/references/catalog.json").read_text())
        names = {name if name in {"ingenify", "ingenify-scale"} else "ingenify-" + name
                 for name, row in catalog.items() if not row.get("needs")}
        assert {p.name for p in skills.iterdir()} == names | {"writing"}
        for n in names:
            assert f"name: {n}\n" in (skills / n / "SKILL.md").read_text()
        invoke(ROOT, "uninstall" if manager == "node" else "remove")
        assert list(skills.iterdir()) == [other.parent] and other.read_text() == "Another provider"
        print(manager, "2 ->", len(names), "-> 0, unrelated skill preserved")


if __name__ == "__main__":
    if not __debug__ or len(sys.argv) != 2:
        sys.exit("Pass a trusted local 1.2.0 source directory and enable assertions")
    previous = Path(sys.argv[1]).resolve(strict=True)
    for installer in ("node", "python"):
        check(previous, installer)
