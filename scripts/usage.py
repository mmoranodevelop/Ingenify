#!/usr/bin/env python3
"""Read previously saved workflow counts in one project. Sends nothing and writes nothing."""
import argparse
import json
import re
import sys
from collections import Counter
from pathlib import Path

sys.dont_write_bytecode = True

from runtime.flow import require
from runtime.state import verify_shape
from runtime.storage import Project, read


def summary(root):
    project = Project(root)
    current = project.state("run.json")
    paths = [current] if current.exists() else []
    archives = project.state("runs")
    if archives.exists():
        for entry in archives.iterdir():
            if re.fullmatch("[0-9a-f]{32}", entry.name):
                record = project.state(f"runs/{entry.name}/run.json")
                if record.exists():
                    paths.append(record)
    seen, statuses = set(), Counter()
    for path in paths:
        run = read(path)
        verify_shape(project, run)
        require(path == current or path.parent.name == run["id"], "Mismatched archive")
        require(run["id"] not in seen, "Duplicate run")
        seen.add(run["id"])
        statuses[run["status"]] += 1
    return {"recorded_runs": len(seen), "by_saved_status": dict(statuses)}


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--project", type=Path, default=Path.cwd())
    try:
        print(json.dumps(summary(cli.parse_args().project), indent=2, sort_keys=True))
    except (ValueError, KeyError, TypeError, OSError):
        sys.exit("Cannot read project history. Check access and validate the run records.")
