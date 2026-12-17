"""Filesystem boundary, atomic local records and a project-wide writer lock."""
import hashlib
import json
import os
import subprocess
import tempfile
from contextlib import contextmanager
from datetime import datetime, timezone
from pathlib import Path

from .flow import require


def now():
    return datetime.now(timezone.utc).isoformat(timespec="seconds")


def digest(data):
    return hashlib.sha256(data).hexdigest()


def checksum(path):
    with path.open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def source_digest(binding, lookup):
    """Preserve the original scalar contract and the role order of linked files."""
    if isinstance(binding, str):
        return lookup(binding)
    require(isinstance(binding, list) and len(binding) >= 2 and
            all(isinstance(item, str) and item.strip() for item in binding),
            "Expected at least two source paths")
    return [lookup(item) for item in binding]


def read(path):
    obj = json.loads(path.read_text(encoding="utf-8"))
    require(isinstance(obj, dict), f"Expected an object in {path.name}")
    return obj


def atomic(path, content):
    path.parent.mkdir(parents=True, exist_ok=True)
    if not isinstance(content, bytes):
        if not isinstance(content, str):
            content = json.dumps(content, ensure_ascii=False, indent=2, allow_nan=False) + "\n"
        content = content.encode()
    fd, tmp = tempfile.mkstemp(dir=path.parent, prefix=".tmp-")
    try:
        with os.fdopen(fd, "wb") as stream:
            stream.write(content)
            stream.flush()
            os.fsync(stream.fileno())
        os.replace(tmp, path)
    finally:
        Path(tmp).unlink(missing_ok=True)


class Project:
    def __init__(self, path):
        self.root = Path(path).resolve(strict=True)
        require(self.root.is_dir(), "Project root must be a directory")
        self.base = self.local(".ingenify")

    def local(self, relative):
        name = Path(relative)
        require(not name.is_absolute() and ".." not in name.parts, "Expected a project-relative path")
        p = self.root
        for part in name.parts:
            p = p / part
            require(not p.is_symlink(), f"Symlink not allowed in {relative}")
        return p

    def state(self, name):
        return self.local(Path(".ingenify") / name)

    def load(self, name):
        return read(self.state(name))

    def save(self, name, obj):
        atomic(self.state(name), obj)

    @contextmanager
    def writer(self):
        self.base.mkdir(mode=0o700, exist_ok=True)
        with self.state(".lock").open("a+b") as lock:
            try:
                if os.name == "nt":
                    import msvcrt
                    lock.seek(0)
                    msvcrt.locking(lock.fileno(), msvcrt.LK_NBLCK, 1)
                else:
                    import fcntl
                    fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
            except OSError as exc:
                raise ValueError("Another Ingenify writer is active") from exc
            if not self.state(".gitignore").exists():
                self.save(".gitignore", "*\n")
            yield

    def git(self, *args):
        return subprocess.run(["git", *args], cwd=self.root, stdout=subprocess.PIPE,
                              stderr=subprocess.DEVNULL, check=False)

    def revision(self):
        """Hash HEAD and worktree contents, including uncommitted changes."""
        import shutil
        tracked = self.git("ls-files", "--cached", "--others", "--exclude-standard", "-z", "--", ".") if shutil.which("git") else None
        # A standalone project inside an ignored folder of a parent checkout
        # produces a successful but empty ls-files, even when source exists.
        ignored_child = (tracked is not None and tracked.returncode == 0
                         and not (self.root / ".git").exists()
                         and self.git("check-ignore", "--no-index", "-q", ".").returncode == 0)
        if tracked is not None and tracked.returncode == 0 and not ignored_child:
            names = set(filter(None, tracked.stdout.split(b"\0")))
            head = self.git("rev-parse", "--verify", "HEAD").stdout.strip().decode()
        else:
            require(not (self.root / ".git").exists(), "Cannot inspect Git state")
            head, names = "", set()
            excluded = {".git", ".ingenify", "node_modules", ".venv", "__pycache__", ".pytest_cache"}
            for parent, dirs, files in os.walk(self.root):
                dirs[:] = [d for d in dirs if d not in excluded]
                for filename in files:
                    names.add(os.fsencode((Path(parent) / filename).relative_to(self.root)))
        h = hashlib.sha256(head.encode())
        for raw in sorted(names):
            name = Path(os.fsdecode(raw))
            if ".ingenify" in name.parts or "__pycache__" in name.parts:
                continue
            p = self.root / name
            require(p.parent.resolve().is_relative_to(self.root), "Source outside project")
            h.update(raw + b"\0")
            if p.is_symlink():
                h.update(b"link:" + os.fsencode(os.readlink(p)))
            elif p.is_file():
                h.update(str(p.stat().st_mode & 0o111).encode())
                h.update(checksum(p).encode())
            elif p.is_dir():
                raise ValueError(f"Pin and verify nested repository separately: {name}")
            else:
                h.update(b"missing")
            h.update(b"\0")
        return {"head": head, "tree": h.hexdigest()}
