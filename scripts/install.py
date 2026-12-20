#!/usr/bin/env python3
"""Install the portable Ingenify catalog from a trusted checkout. No network or provider CLI."""
import argparse
import hashlib
import json
import shutil
import sys
import tempfile
from pathlib import Path

sys.dont_write_bytecode = True

from check_plugin import ROUTERS, catalog, direct_names
from package import content, inventory
from runtime.flow import ROOT, require
from runtime.storage import read

RECEIPT = ".ingenify-install.json"


def portable_name(name):
    return name if name in ROUTERS else "ingenify-" + name


NAMES = sorted(map(portable_name, direct_names(catalog(ROOT))))


def fingerprint(folder):
    """Include unknown entries so an upgrade cannot silently discard local work."""
    require(not folder.is_symlink() and folder.is_dir(), f"Unsafe skill directory: {folder}")
    digest = hashlib.sha256()
    for path in sorted(folder.rglob("*")):
        require(not path.is_symlink() and (path.is_dir() or path.is_file()) and path.resolve() == path,
                f"Unsafe entry: {path}")
        if path == folder / RECEIPT:
            continue
        digest.update(path.relative_to(folder).as_posix().encode() + b"\0")
        digest.update(b"d" if path.is_dir() else b"f" + hashlib.sha256(path.read_bytes()).digest())
    return digest.hexdigest()


def prepare(stage):
    # Reuse the packaged layout, never expose the internal procedures as public skills.
    files = inventory(ROOT, "openai")
    destinations = {source: name for name, source in files.items()}
    for name, source in files.items():
        if name.startswith("skills/"):
            _, skill, tail = name.split("/", 2)
            dest = stage / portable_name(skill) / tail
        elif name in ("LICENSE", "NOTICE", "PRIVACY.md"):
            dest = stage / "ingenify" / name
        else:
            continue
        data = content(ROOT, source, destinations, "openai")
        if dest.name == "SKILL.md":
            data = data.replace(f"name: {skill}\n".encode(), f"name: {portable_name(skill)}\n".encode(), 1)
            data = data.replace(b"the installed plugin root", b"the parent of this shared skills directory")
        dest.parent.mkdir(parents=True, exist_ok=True)
        dest.write_bytes(data)
    for name in NAMES:
        folder = stage / name
        receipt = {"skill": name, "format": 1, "sha256": fingerprint(folder)}
        (folder / RECEIPT).write_text(json.dumps(receipt) + "\n", encoding="utf-8")


def inspect(base):
    require(not base.exists() or base.is_dir(), f"Not a skills directory: {base}")
    present = []
    for name in NAMES:
        folder = base / name
        require(not folder.is_symlink(), f"Refusing a linked skill: {folder}")
        if not folder.exists():
            continue
        actual = fingerprint(folder)
        marker = folder / RECEIPT
        require(marker.is_file() and read(marker) == {"skill": name, "format": 1, "sha256": actual},
                f"Unmanaged or edited skill. Back it up and move it aside first: {folder}")
        present.append(name)
    legacy = set(present) == ROUTERS and not (base / "ingenify/references/catalog.json").exists()
    require(not present or present == NAMES or legacy, "Incomplete install. Inspect all skill folders before retrying.")
    return present


def replace_skills(base, work, existing, remove):
    # Rename on one filesystem. Preserve backups if rollback itself is interrupted.
    moved, installed = [], []
    try:
        for name in NAMES:
            if name in existing:
                (base / name).rename(work / ("old-" + name))
                moved.append(name)
            if not remove:
                (work / name).rename(base / name)
                installed.append(name)
        require(inspect(base) == ([] if remove else NAMES), "Installation check failed")
    except BaseException:
        for name in reversed(installed):
            (base / name).rename(work / name)
        for name in reversed(moved):
            (work / ("old-" + name)).rename(base / name)
        raise


def manage(base, action):
    require(action in ("status", "install", "update", "remove"), "Invalid operation")
    base = base.expanduser().absolute()
    require(base.name == "skills", "Choose a directory named skills")
    require(base.resolve() == base and not base.is_symlink(), f"Use the real path, without symlinks: {base}")
    require(not base.is_relative_to(ROOT / "plugins") and base != ROOT / "skills",
            "Choose a destination outside the source and packaged skills")
    if action == "status":
        require(inspect(base), "No managed installation here")
        return "Verified installed skills"
    if action == "remove" and not base.exists():
        return "Already absent"
    base.mkdir(parents=True, exist_ok=True)
    lock = base / ".ingenify-install.lock"
    lock.mkdir()
    try:
        existing = inspect(base)
        if action == "remove" and not existing:
            return "Already absent"
        require(existing or action != "update", "Install first")
        work = Path(tempfile.mkdtemp(prefix=".ingenify-", dir=base))
        try:
            if action != "remove":
                prepare(work)
                if existing:
                    if existing == NAMES and all(fingerprint(base / n) == fingerprint(work / n) for n in NAMES):
                        return "Already current"
                    require(action == "update", "A different copy exists. Use update to replace it.")
            replace_skills(base, work, existing, action == "remove")
            for name in existing:
                shutil.rmtree(work / ("old-" + name))
        finally:
            if any((work / ("old-" + name)).exists() for name in NAMES):
                print(f"Retained backups in {work}", file=sys.stderr)
            else:
                shutil.rmtree(work)
    finally:
        lock.rmdir()
    return {"install": "Installed", "update": "Updated", "remove": "Removed"}[action]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=("install", "status", "update", "remove"), nargs="?", default="install")
    parser.add_argument("--claude", action="store_true", help="Use .claude/skills instead of .agents/skills")
    group = parser.add_mutually_exclusive_group()
    group.add_argument("--project", type=Path, help="Scope to this existing project instead of your home")
    group.add_argument("--dir", type=Path, help="Exact skills directory for another client")
    args = parser.parse_args()
    if args.dir and args.claude:
        parser.error("Choose either --dir or --claude")
    try:
        root = (args.project or Path.home()).expanduser().resolve(strict=True)
        require(root.is_dir(), "Expected an existing project directory")
        base = args.dir or root / (".claude" if args.claude else ".agents") / "skills"
        print(f"{manage(base, args.action)} in {base.expanduser().absolute()}")
        if args.action != "remove":
            print("Restart your client. Search for ingenify or ingenify-writing. Try: "
                  "Use Ingenify to review this diff without editing files.")
    except (ValueError, KeyError, OSError) as exc:
        sys.exit(f"Ingenify: {exc}")


if __name__ == "__main__":
    main()
