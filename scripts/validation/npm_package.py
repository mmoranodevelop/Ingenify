"""Stage the identical, reviewed npm tarball for GitHub and npm."""
import argparse
import json
from pathlib import Path
import subprocess
import tarfile
import tempfile

from publication import ROOT, inspect, require, checksum, read
from package import HOSTS, inventory


def verify(tarball):
    manifest = read(ROOT / "package.json")
    require(manifest["name"] == "ingenify" and manifest["version"] == read(ROOT / "manifests/plugin.json")["version"],
            "npm and plugin identity mismatch")
    require(manifest["bin"] == {"ingenify": "cli/ingenify.mjs"} and set(manifest["scripts"]) == {"test"}
            and not any(k in manifest for k in ("dependencies", "optionalDependencies", "peerDependencies")),
            "Review changed executable, lifecycle hooks or dependencies")
    expected = {"package.json", "LICENSE", "NOTICE", "PRIVACY.md", "README.md",
                "cli/ingenify.mjs", "cli/hosts.mjs", "cli/manage.mjs", "cli/selection.mjs",
                "docs/chat.md", "docs/portability.md",
                "docs/adoption.md", ".agents/plugins/marketplace.json", ".claude-plugin/marketplace.json"}
    for host in HOSTS:
        expected.update(f"plugins/{host}/{file}" for file in inventory(ROOT, host))
    with tarfile.open(tarball, "r:gz") as archive:
        for member in archive:
            label = member.name.removeprefix("package/")
            require(member.isfile() and member.name.startswith("package/") and label in expected,
                    f"Unexpected npm member {member.name}")
            expected.remove(label)
            data = archive.extractfile(member).read()
            inspect(label, data)
            require(data == (ROOT / label).read_bytes(), f"Different npm payload: {label}")
            if label == "cli/ingenify.mjs":
                require(member.mode & 0o111 and data.startswith(b"#!/usr/bin/env node"), "Missing CLI executable")
    require(not expected, f"Incomplete npm tarball: {sorted(expected)}")


def pack(target):
    sums = target / "SHA256SUMS"
    require(sums.is_file() and not sums.is_symlink() and "ingenify.tgz" not in sums.read_text(),
            "Use a fresh verified ZIP staging area")
    with tempfile.TemporaryDirectory() as temp:
        data = json.loads(subprocess.check_output(
            ["npm", "pack", "--json", "--ignore-scripts", "--pack-destination", temp], cwd=ROOT))
        src = Path(temp) / data[0]["filename"]
        verify(src)
        path = target / "ingenify.tgz"
        with path.open("xb") as out:
            out.write(src.read_bytes())
        with sums.open("a", encoding="ascii") as output:
            output.write(f"{checksum(path)}  ingenify.tgz\n")
        print(f"Verified {data[0]['entryCount']} npm files, {path.stat().st_size} bytes")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("directory", type=Path)
    pack(parser.parse_args().directory)
