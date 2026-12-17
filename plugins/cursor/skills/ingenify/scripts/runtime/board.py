"""Plan execution waves without sharing writers or exceeding the seat budget."""
from graphlib import TopologicalSorter
from pathlib import PurePosixPath
from unicodedata import normalize
from .contracts import validate
from .flow import require


def contract(tasks):
    return {t["id"]: {k: t.get(k) for k in ("requirement", "decision", "files", "depends", "acceptance",
                                            "resources", "cost", "removed")}
            for t in tasks}


def check_outputs(project, tasks):
    """Recheck existence even for ignored files that don't contribute to the Git revision."""
    for task in tasks:
        paths = [project.local(f) for f in task["files"]]
        if task.get("removed"):
            require(all(not f.exists() for f in paths), f"Incomplete deletion for {task['id']}")
        else:
            require(all(f.is_file() for f in paths), f"Missing implementation for {task['id']}")


def waves(board, limit=1, retry=False, budget=None):
    validate("board", board)
    require(type(limit) is int and limit > 0, "Positive parallel limit required")
    tasks = board["tasks"]
    if budget is not None:
        require(type(budget) is int and budget >= 0, "Specify a nonnegative remaining budget")
        pending = [task for task in tasks if task["status"] != "passed"]
        require(all("cost" in task for task in pending), "Estimate every remaining task before dispatch")
        require(sum(task["cost"] for task in pending) <= budget, "Remaining work exceeds budget")
    by_id = {t["id"]: t for t in tasks}
    require(len(by_id) == len(tasks), "Duplicate task id")
    for task in tasks:
        require(task["status"] != "running", "Reconcile active workers before scheduling another wave")
        for path in task["files"]:
            p = PurePosixPath(path)
            require(bool(p.parts) and not p.is_absolute() and ".." not in p.parts
                    and "\\" not in path and ":" not in path
                    and not {part.casefold() for part in p.parts} & {".git", ".ingenify"},
                    "Invalid ownership path")
        require(len(set(task["depends"])) == len(task["depends"]), "Duplicate dependency")
        require(set(task["depends"]) <= by_id.keys(), "Unknown dependency")
        if task["status"] == "passed":
            require(all(by_id[k]["status"] == "passed" for k in task["depends"]),
                    "Unfinished prerequisite")
    # Validate completed tasks too. Pre-marking a cycle as passed must not bypass scheduling.
    TopologicalSorter({k: t["depends"] for k, t in by_id.items()}).prepare()
    done = {k for k,t in by_id.items() if t["status"] == "passed"}
    result = []
    while len(done) < len(tasks):
        group, owned = [], set()
        for key, task in by_id.items():
            if key in done or not set(task["depends"]) <= done:
                continue
            if task["status"] in {"failed", "blocked"} and not retry:
                raise ValueError(f"{key} needs a repair and explicit retry")
            resources = {normalize("NFC", str(PurePosixPath(f)).casefold()) for f in task["files"]}
            resources.update("resource:" + normalize("NFC", x.strip().casefold()) for x in task.get("resources", []))
            if not resources.isdisjoint(owned):
                continue
            group.append(key)
            owned.update(resources)
            if len(group) == limit:
                break
        require(group, "Cycle in task dependencies")
        result.append(group)
        done.update(group)
    return result
