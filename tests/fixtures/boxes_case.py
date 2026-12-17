"""Synthetic decisions and local commands for tests and the offline demonstration."""
import sys

from runtime.flow import ROOT
from runtime.storage import read

PY = sys.executable
TASK = {"id": "T1", "requirement": "R1", "decision": "Atomic inventory", "acceptance": "One reservation",
        "files": ["boxes.py"], "depends": [], "status": "pending"}
BOARD = {"version": 1, "summary": "Book one box", "tasks": [TASK]}
GOOD = [PY, "-B", "boxes.py", "smoke"]
OK = [PY, "-c", "print('check')"]
PASS = [PY, "-c", """print('{"executed":1,"failed":0}')"""]
BAD = [PY, "-c", "raise SystemExit(1)"]
REPORTS = {
    "idea": dict(recommendation="One bakery", buyer="shop", problem="Waste", evidence="assumed",
                 decision="Test pickup", why="Quick pilot", demand_status="risk_accepted", basis="Fixture decision"),
    "market": dict(segment="bakery", demand="unknown", unknowns="willingness"),
    "customer": dict(behavior="unknown", interview_plan="ask owners about last night"),
    "competitors": dict(direct="unknown", indirect="chat", differentiation="inventory"),
    "experiment": dict(hypothesis="people reserve", method="concierge", metric="pickups", threshold="5",
                       duration="week", decision="proceed", demand_status="risk_accepted", basis="fixture"),
    "strategy": dict(customer="bakery", value="less waste", channel="regulars"),
    "economics": dict(revenue="fee", costs="operations", scenarios="low, medium, high"),
    "price": dict(payer="shop", unit="pickup", hypothesis="1 EUR"),
    "scope": dict(included="reservation", excluded="billing", backlog="delivery", acceptance="no oversell"),
    "outcome": dict(user="shop", task="reserve", metric="pickups/week", activation="first pickup", needs_ui=False),
    "architecture": dict(profiles="Python", contracts="201 or 409", persistence="sqlite",
                         tradeoffs="single store", decision="atomic update", why="avoid overselling"),
    "baseline": dict(contract="reservation", acceptance="one success", api="reserve", equivalence="same outputs",
                     transition=dict(source="schema 1", destination="schema 2", cutover="dual read"),
                     metric="latency", target="same or better", compatibility="same schema", recovery="restore"),
    "repro": dict(observed="two bookings", expected="only one"),
    "cause": dict(location="reserve", mechanism="missing capacity predicate"),
    "red": dict(observed="two bookings", expected="only one"),
    "plan": BOARD,
    "implement": dict(BOARD, tasks=[dict(TASK, status="passed")]),
    "ci": dict(pipeline="local", build="stdlib", tests="boxes.py smoke", inputs=["stage.py"]),
    "test": dict(behaviors={"T1": "201 and 409"}, surface="cli", target_met=True, comparison="same result"),
    "review": dict(reviewer="fixture", independent=True, blocking=0, findings="concurrency test included"),
    "security": dict(controls="tenant isolation", risks="fixture only", critical=0, blocking=0),
    "launch": dict(onboarding="first pickup", channel="local", event="pickup", denominator="shops",
                   window="7 days", feedback="owner survey", next_decision="review retention"),
    "improve": dict(lesson="exercise concurrency", action="retain check", decision="SQLite", why="fixture"),
}


def profile(adapter="custom"):
    cfg = read(ROOT / "templates/deployment/infrastructure.json")
    cfg.update(adapter=adapter, tests="python3 -B boxes.py smoke", build="stdlib source artifact",
               runtime="Python", artifact="boxes.py", release_version="boxes-1", services=[],
               commands={k: [PY, "-B", "stage.py", k] for k in cfg["commands"]})
    return cfg
