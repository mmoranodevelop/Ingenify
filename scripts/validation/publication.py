"""Verify release bytes, publication directories and the Git candidate without publishing."""
import argparse
import os
import re
import subprocess
import sys
import tempfile
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "scripts"))
from package import HOSTS, build, sync
from runtime.flow import require
from runtime.storage import checksum, read

SENSITIVE = re.compile(
    rb"-----BEGIN (?:[A-Z0-9 ]+ )?PRIVATE KEY-----|"
    rb"(?:gh[pousr]_|github_pat_|sk-(?:proj-)?|xox[baprs]-)[a-zA-Z0-9_-]{20,}|"
    rb"(?:AKIA|ASIA)[A-Z0-9]{16}\b|"
    rb"(?i:https?://[^/\s:@]+:[^/\s@]+@)"
)
LOCAL = re.compile(
    r"^(?:build|dist)(?:/|$)|"
    r"(^|/)(?:docs/local|beta|\.ingenify|\.env(?:\.[^/]+)?|\.npmrc|id_(?:rsa|ed25519)|"
    r"[^/]+\.(?:key|pem|p12|pfx|log|py[co])|\.DS_Store|__pycache__|node_modules|"
    r"\.(?:pytest_cache|mypy_cache|ruff_cache|venv|coverage)|htmlcov)(/|$)", re.I)


def inspect(label, data):
    if LOCAL.search(label.replace("\\", "/")) or SENSITIVE.search(data):
        raise ValueError(f"Review possible local data or credential in {label!r}")


def git(*args):
    return subprocess.check_output(["git", *args], cwd=ROOT)


def candidate():
    # A staged blob can differ from both HEAD and the working file.
    seen = set()
    for entry in git("ls-files", "-s", "-z").split(b"\0"):
        if not entry:
            continue
        meta, name = entry.split(b"\t", 1)
        mode, oid, stage = meta.split()
        require(stage == b"0" and mode in (b"100644", b"100755"), "Resolve conflicts, links and gitlinks")
        inspect(os.fsdecode(name), b"")
        seen.add(oid)
    names = set(git("ls-files", "--cached", "--others", "--exclude-standard", "-z").split(b"\0"))
    for name in sorted(filter(None, names)):
        label = os.fsdecode(name)
        path = ROOT / label
        require(path.resolve() == path, "Symlink in source")
        if path.exists():
            require(path.is_file(), "Unexpected nested repository")
            inspect(label, path.read_bytes())
    print("Inspected Git index and prospective source files")
    return seen


def history():
    require(git("rev-parse", "--is-shallow-repository").strip() == b"false", "Fetch full history first")
    objects = candidate()
    objects.update(git("rev-list", "--objects", "--no-object-names", "--all").splitlines())
    # rev-list reports just one path per blob. A private path can reuse a public blob.
    for tree in set(git("log", "--all", "--format=%T").splitlines()):
        for name in git("ls-tree", "-r", "-z", "--name-only", tree).split(b"\0"):
            inspect(os.fsdecode(name), b"")
    with subprocess.Popen(["git", "cat-file", "--batch"], cwd=ROOT, stdin=subprocess.PIPE,
                          stdout=subprocess.PIPE) as stream:
        for oid in sorted(objects):
            stream.stdin.write(oid + b"\n")
            stream.stdin.flush()
            _, kind, size = stream.stdout.readline().split()
            data = stream.stdout.read(int(size))
            require(len(data) == int(size) and stream.stdout.read(1) == b"\n", "Incomplete history scan")
            if kind in (b"blob", b"commit", b"tag"):
                inspect(oid[:12].decode(), data)
        stream.stdin.close()
        require(stream.wait() == 0, "Incomplete history scan")
    print(f"Inspected {len(objects)} distinct Git objects")


def files_in(path):
    require(path.is_dir() and not path.is_symlink(), f"Missing or unsafe host directory {path.name}")
    result = set()
    for item in path.rglob("*"):
        require(not item.is_symlink() and (item.is_file() or item.is_dir()), "Unsafe host tree entry")
        result.add((item.relative_to(path), item.is_dir()))
    return result


def archives(folder):
    # Rebuild from the approved sources. A replaced ZIP plus a fresh checksum must also fail.
    with tempfile.TemporaryDirectory() as tmp:
        clean = Path(tmp).resolve()
        lines = build(ROOT, clean)
        expected = files_in(clean)
        require(files_in(folder) == expected,
                "Unexpected release inventory. Use an empty directory for a fresh build.")
        sums = folder / "SHA256SUMS"
        require(sums.is_file() and not sums.is_symlink() and sums.read_bytes() == (clean / sums.name).read_bytes(),
                "Unexpected archive inventory or digests. Rebuild with the same Python and zlib versions.")
        for line in lines:
            digest, name = line.split()
            path = folder / name
            require(path.is_file() and not path.is_symlink() and checksum(path) == digest, f"Corrupt archive {name}")
            with zipfile.ZipFile(path) as archive:
                for member in archive.namelist():
                    inspect(name + "/" + member, archive.read(member))
        for name, directory in expected:
            if directory or (len(name.parts) == 1 and name.suffix == ".zip"):
                continue
            data = (folder / name).read_bytes()
            require(data == (clean / name).read_bytes(), f"Stale distribution file {name}")
            inspect(str(name), data)
    print(f"Verified {len(lines)} archives, unpacked trees and catalogs against a fresh build")


def stage_release(folder, target):
    """Copy only checked ZIPs to a fresh release directory, including a stable OpenAI URL."""
    version = read(ROOT / "manifests/plugin.json")["version"]
    names = [f"ingenify-{host}-{version}.zip" for host in HOSTS]
    lines = sorted(f"{checksum(folder / name)}  {name}" for name in names)
    require((folder / "SHA256SUMS").read_text().splitlines() == lines, "Release checksums differ")
    target.mkdir(parents=True, exist_ok=False)
    for name in names:
        (target / name).write_bytes((folder / name).read_bytes())
    alias = target / "ingenify-openai.zip"
    alias.write_bytes((target / f"ingenify-openai-{version}.zip").read_bytes())
    lines.append(f"{checksum(alias)}  {alias.name}")
    (target / "SHA256SUMS").write_text("\n".join(sorted(lines)) + "\n", encoding="ascii")


def preflight():
    require(not git("status", "--porcelain", "--untracked-files=all"), "Commit the reviewed candidate first")
    homepage = read(ROOT / "manifests/plugin.json")["homepage"]
    for part in ("", "/blob/main/PRIVACY.md", "/blob/main/SECURITY.md", "/blob/main/LICENSE", "/issues"):
        url = homepage + part
        # No auth, cookies, user curl settings or redirects to sign-in pages.
        status = subprocess.check_output(["curl", "-q", "--proto", "=https", "--max-time", "20",
                                          "-sS", "-o", os.devnull, "-w", "%{http_code}", url])
        require(status == b"200", f"Anonymous access failed for {url}")
    print("Clean checkout and public links verified. Review host submissions separately.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--dist", type=Path, default=ROOT / "dist")
    parser.add_argument("--stage-release", type=Path, help="Stage verified assets in a new directory")
    parser.add_argument("--public", action="store_true", help="Also require a clean checkout and reachable public URLs")
    args = parser.parse_args()
    try:
        archives(args.dist)
        sync(ROOT, args.dist.resolve())
        print("Verified plugins/ and root catalogs")
        history()
        if args.public:
            preflight()
        if args.stage_release:
            stage_release(args.dist, args.stage_release)
    except (ValueError, OSError, subprocess.SubprocessError, zipfile.BadZipFile) as exc:
        sys.exit(str(exc))
