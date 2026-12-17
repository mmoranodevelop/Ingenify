"""Check the exact npm payload before publishing and after registry propagation."""
import argparse
import base64
import hashlib
import json
from pathlib import Path
import re
import subprocess
import sys
import tarfile
import time

PACKAGE = "ingenify"
REGISTRY = "https://registry.npmjs.org/"
REPOSITORY = "git+https://github.com/mmoranodevelop/Ingenify.git"
STABLE = re.compile(r"(?:0|[1-9][0-9]*)\.(?:0|[1-9][0-9]*)\.(?:0|[1-9][0-9]*)")


def read_url(url):
    return subprocess.check_output(["curl", "-q", "--proto", "=https", "--max-time", "15",
                                    "--fail", "--silent", "--show-error", url])


def candidate(tag, path):
    version = tag.removeprefix("v")
    if tag != "v" + version or not STABLE.fullmatch(version):
        raise ValueError("Expected a stable tag vX.Y.Z")
    with tarfile.open(path, "r:gz") as archive:
        manifest = json.load(archive.extractfile("package/package.json"))
    if (manifest["name"] != PACKAGE or manifest["version"] != version
            or manifest["repository"]["url"] != REPOSITORY
            or manifest["publishConfig"] != {"access": "public", "registry": REGISTRY}):
        raise ValueError("Tag, package identity or publish destination mismatch")
    return version


def registry_state(version, payload):
    # The package already exists. Only a successful registry response can establish absence.
    info = json.loads(read_url(REGISTRY + PACKAGE))
    latest = info["dist-tags"]["latest"]
    versions = info["versions"]
    if (info["name"] != PACKAGE or not STABLE.fullmatch(latest)
            or not isinstance(versions, dict) or latest not in versions):
        raise ValueError("Invalid npm registry metadata")
    if tuple(map(int, latest.split("."))) > tuple(map(int, version.split("."))):
        raise ValueError(f"Refusing to move latest back from {latest} to {version}")
    if version not in versions:
        return "absent"
    dist = versions[version]["dist"]
    expected = "sha512-" + base64.b64encode(hashlib.sha512(payload).digest()).decode("ascii")
    url = f"{REGISTRY}{PACKAGE}/-/{PACKAGE}-{version}.tgz"
    if dist["integrity"] != expected or dist["tarball"] != url or read_url(url) != payload:
        raise ValueError(f"Published {PACKAGE}@{version} differs from the verified artifact")
    if latest != version:
        return "pending"
    return "published"


def check(tag, path, verify=False):
    version = candidate(tag, path)
    payload = path.read_bytes()
    # Read-only retries tolerate propagation delays. Never repeat a write here.
    delays = (0, 3, 6, 12, 24, 40) if verify else (0,)
    for delay in delays:
        if delay:
            time.sleep(delay)
        try:
            state = registry_state(version, payload)
        except subprocess.CalledProcessError:
            if delay == delays[-1]:
                raise
            continue
        if state == "published" or (state == "absent" and not verify):
            return state
        if not verify:
            break
    raise ValueError(f"Cannot confirm {PACKAGE}@{version} as latest. Check npm before retrying.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("tag")
    parser.add_argument("archive", type=Path)
    parser.add_argument("--verify", action="store_true", help="Require a byte-identical public latest version")
    args = parser.parse_args()
    try:
        print(check(args.tag, args.archive, args.verify))
    except (OSError, subprocess.SubprocessError, KeyError, TypeError, ValueError, tarfile.TarError) as exc:
        sys.exit(f"npm release check failed: {exc}")
