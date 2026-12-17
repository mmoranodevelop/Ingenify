#!/usr/bin/env python3
"""Read GitHub and npm counters for maintainers. Never imported by the installer or the plugin."""
import argparse
import json
import re
import subprocess
import sys
from datetime import date, datetime, timedelta, timezone
from http.client import HTTPException
from pathlib import Path
from urllib.request import urlopen

sys.dont_write_bytecode = True

from runtime.storage import atomic

REPO = "mmoranodevelop/Ingenify"
OUTPUT = Path(__file__).resolve().parents[1] / "build/adoption"
SIGNALS = {"+1": "installed", "rocket": "first_task", "heart": "repeat_use"}
NPM_WEEK = "https://api.npmjs.org/downloads/point/last-week/ingenify"


def api(path, *options):
    return subprocess.check_output(
        ["gh", "api", "--hostname", "github.com", f"repos/{REPO}{path}", *options],
        text=True, timeout=60, stderr=subprocess.PIPE)


def releases():
    pages = json.loads(api("/releases?per_page=100", "--paginate", "--slurp"))
    rows = []
    for page in pages:
        for release in page:
            tag = release["tag_name"]
            if release["draft"] or release["prerelease"] or not re.fullmatch(r"v\d+\.\d+\.\d+", tag):
                continue
            downloads = {asset["name"]: int(asset["download_count"]) for asset in release["assets"]
                         if re.fullmatch(r"ingenify-[a-z]+(?:-\d+\.\d+\.\d+)?\.zip", asset["name"])}
            # Some release responses omit the reaction summary. Keep only the emoji totals.
            counts = release.get("reactions")
            if counts is None:
                kinds = api(f"/releases/{int(release['id'])}/reactions?per_page=100",
                            "--paginate", "--jq", ".[].content").splitlines()
                counts = {kind: kinds.count(kind) for kind in SIGNALS}
            installer = next((int(a["download_count"]) for a in release["assets"] if a["name"] == "ingenify.tgz"), None)
            rows.append({"tag": tag, "zip_downloads": downloads, "installer_downloads": installer,
                         "reactions": {label: int(counts.get(kind, 0)) for kind, label in SIGNALS.items()}})
    return rows


def npm_week():
    """Fetch one public rolling window. A missing observation is distinct from zero."""
    try:
        with urlopen(NPM_WEEK, timeout=10) as response:
            data = json.loads(response.read(4096))
        if not isinstance(data, dict) or data.get("package") != "ingenify":
            return None
        start, end = date.fromisoformat(data["start"]), date.fromisoformat(data["end"])
        count = data["downloads"]
        if type(count) is not int or count < 0 or end - start != timedelta(days=6):
            return None
        return {"downloads": count, "start": start.isoformat(), "end": end.isoformat()}
    except (OSError, HTTPException, ValueError, TypeError, KeyError):
        return None


def collect(public):
    repo = json.loads(api(""))
    result = {"observed_utc": datetime.now(timezone.utc).isoformat(timespec="seconds"),
              "stars": int(repo["stargazers_count"]), "forks": int(repo["forks_count"]), "releases": releases(),
              "npm_week": npm_week()}
    if not public:
        for name in ("clones", "views"):
            try:
                data = json.loads(api("/traffic/" + name))
                result[name] = {k: data[k] for k in ("count", "uniques", name)}
            except subprocess.CalledProcessError:
                print(f"{name} unavailable. Check GitHub traffic permissions.", file=sys.stderr)
                result[name] = None
    return result


def report(data):
    week = data.get("npm_week")
    requests = (f"{week['downloads']} from {week['start']} through {week['end']}"
                if week is not None else "unavailable")
    lines = ["# Ingenify adoption", "", f"Observed {data['observed_utc']} · {data['stars']} stars · "
             f"{data['forks']} forks", "", f"- [npm downloads]({NPM_WEEK}) over seven days — {requests}"]
    for name in ("views", "clones"):
        if name in data:
            traffic = data[name]
            value = f"{traffic['count']} total, {traffic['uniques']} unique" if traffic else "unavailable"
            lines.append(f"- {name.title()} in GitHub's last 14 days — {value}")
    lines.extend(["", "## Public release counters", "",
                  "| Version | GitHub CLI archive requests | ZIP requests | 👍 Installed | 🚀 First task | ❤️ Reused |",
                  "|---|---:|---:|---:|---:|---:|"])
    for row in data["releases"]:
        signals = row["reactions"]
        downloads = row.get("installer_downloads")
        lines.append(f"| [{row['tag']}](https://github.com/{REPO}/releases/tag/{row['tag']}) | "
                     f"{downloads if downloads is not None else '—'} | "
                     f"{sum(row['zip_downloads'].values())} | {signals['installed']} | "
                     f"{signals['first_task']} | {signals['repeat_use']} |")
    lines.extend(["", "Reactions are voluntary signals. They can overlap, be removed or mean something else. "
                  "Downloads include automation, repeated requests and both OpenAI filenames. "
                  "None of these counters measures unique installs or active users.",
                  "", "Keep rolling npm totals separate from cumulative GitHub requests and "
                  "[skills.sh setup activity](https://skills.sh/mmoranodevelop/Ingenify). "
                  "A setup request does not establish that the plugin was installed.",
                  "", "## Requests per ZIP", "", "| Release | File | Count |", "|---|---|---:|"])
    for row in data["releases"]:
        for name, count in sorted(row["zip_downloads"].items()):
            lines.append(f"| {row['tag']} | {name} | {count} |")
    return "\n".join(lines) + "\n"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--public", action="store_true", help="Skip restricted traffic and print without saving")
    args = parser.parse_args()
    data = collect(args.public)
    body = report(data)
    if not args.public:
        if OUTPUT.resolve() != OUTPUT:
            sys.exit("Choose a checkout without a linked build/adoption directory")
        stamp = data["observed_utc"][:10]
        atomic(OUTPUT / (stamp + ".json"), data)
        atomic(OUTPUT / "report.md", body)
        print(f"Saved daily snapshot and {OUTPUT / 'report.md'}", file=sys.stderr)
    print(body, end="")


if __name__ == "__main__":
    try:
        main()
    except (OSError, ValueError, KeyError, TypeError, subprocess.SubprocessError) as exc:
        sys.exit(f"GitHub report failed ({type(exc).__name__}). Check gh auth status and API access.")
