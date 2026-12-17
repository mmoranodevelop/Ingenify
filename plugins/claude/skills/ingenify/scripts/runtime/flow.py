"""Compile one auditable route from the two canonical flows."""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
FLOW_FILE = ROOT / "references/flows.json"
if not FLOW_FILE.is_file():
    FLOW_FILE = ROOT / "skills/ingenify/references/flows.json"
routes = {
    "new-project": ("explore", "evaluate", "execute"),
    "change": ("bug", "feature", "refactor", "performance", "migration", "release"),
}
READ_ONLY = {"review", "investigate", "explain", "catch-up"}
QUALITY = ("test", "review", "security", "pr", "deploy", "launch", "improve")
FINAL = {"passed", "skipped"}


def require(condition, message):
    if not condition:
        raise ValueError(message)


def selected(spec, flow, route):
    return [s for s in spec["flows"][flow]["steps"] if route in s.get("routes", routes[flow])]


def check_flows(spec):
    require(spec["version"] == 1 and set(spec["flows"]) == set(routes), "Unknown flow or version")
    gates = {"idea": "idea-sampling", "market": "market-research", "customer": "customer-discovery",
             "competitors": "competitor-analysis", "experiment": "experiment-design",
             "strategy": "product-strategy", "economics": "business-model", "price": "pricing",
             "scope": "mvp-scope", "outcome": "outcome-analysis", "interface": "interface-design",
             "architecture": "architecture", "plan": "task-board", "cause": "code-review",
             "baseline": "change-design", "launch": "launch", "improve": "autoimprove",
             "repro": "reproduce", "red": "test-first", "test": "test-maker",
             "pr": "pull-request", "review": "independent-review", "security": "security-check",
             "ci": "prepare-ci", "deploy": "deploy", "implement": "multi-agent-code"}
    for flow, names in routes.items():
        seen = set()
        for step in spec["flows"][flow]["steps"]:
            key = step["id"]
            require(key and key not in seen, f"{flow}: duplicate or empty id {key}")
            seen.add(key)
            require(set(step) <= {"id", "skill", "routes", "when"}, f"Unsupported step fields on {key}")
            require(step.get("when") == {"interface": "needs_ui", "pr": "pr_requested"}.get(key),
                    f"Unexpected skip condition on {key}")
            require(key in gates and step["skill"] == gates[key], f"Wrong procedure for {key}")
            if "routes" in step:
                require(isinstance(step["routes"], list) and step["routes"] and
                        set(step["routes"]) <= set(names), f"Invalid routes on {key}")
        for route in names:
            if flow == "new-project":
                prefix = ["idea"]
                if route != "execute":
                    prefix.extend(["market", "customer", "competitors", "experiment"])
                prefix.extend(["strategy", "economics", "price", "scope", "outcome", "interface", "architecture"])
            elif route == "release":
                prefix = []
            else:
                prefix = ["repro", "cause"] if route == "bug" else ["baseline"]
                if route in ("bug", "feature"):
                    prefix.append("red")
            order = prefix + ["plan", "implement", "ci", *QUALITY]
            ids = [s["id"] for s in selected(spec, flow, route)]
            require(ids == order, f"{flow}/{route}: invalid order or missing gate, expected {order}")


def steps_for(flow, route, pr=False):
    require(route not in READ_ONLY, "Read-only requests never start a run")
    require(route in routes.get(flow, ()), f"Invalid route {flow}/{route}")
    spec = json.loads(FLOW_FILE.read_text(encoding="utf-8"))
    check_flows(spec)
    result = []
    for row in selected(spec, flow, route):
        step = dict(row, status="pending", depends=[result[-1]["id"]] if result else [])
        if row.get("when") == "pr_requested" and not pr:
            step.update(status="skipped", reason="No remote PR requested")
        result.append(step)
    return result
