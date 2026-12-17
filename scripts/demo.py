"""Generate an offline report with synthetic records and real local CLI checks."""
import shutil
import sys
import tempfile
from pathlib import Path

from runtime.dashboard import render
from runtime.evidence import submit
from runtime.flow import ROOT
from runtime.release import release
from runtime.state import load_run, next_step, start
from runtime.storage import Project, atomic

sys.path.insert(0, str(ROOT / "tests"))
from fixtures.boxes_case import GOOD, REPORTS, profile

SUMMARIES = {
    "idea": "One bakery offers a box of surplus bread just before closing.",
    "market": "Existing bakery regulars are reachable. Demand has yet to be measured.",
    "customer": "Ask owners what happened to yesterday’s leftovers.",
    "competitors": "Compare manual reservations by phone or messaging.",
    "experiment": "Proposed pilot · 5 collected reservations in 7 days. No observations yet.",
    "strategy": "Use the shop’s existing customers to test the first pickup.",
    "economics": "Compare revenue per collection against support and processing cost.",
    "price": "Test a €1 collection fee with the shop. Willingness to pay is unknown.",
    "scope": "Reserve a box once. Delivery and billing stay outside this pilot.",
    "outcome": "First collected reservation per participating bakery.",
    "architecture": "An atomic SQLite update claims the last available box.",
    "plan": "One task · Prevent duplicate claims and cross-shop writes.",
    "implement": "A reservation succeeds only if one in-stock row changes.",
    "ci": "Use a local Python verification command.",
    "test": "Two concurrent requests return 201 and 409. A different shop cannot reserve.",
    "review": "Simulated reviewer verdict for this fixture only.",
    "security": "Shop boundary tested locally. Full security assessment is outside the demo.",
    "launch": "Measure first pickup within seven days and ask shops about missed pickups.",
    "improve": "Keep the last-box race in regression tests.",
}


def main():
    with tempfile.TemporaryDirectory() as work:
        shutil.copytree(ROOT / "tests/fixtures/boxes", work, dirs_exist_ok=True)
        project = Project(work)
        with project.writer():
            project.save("infrastructure.json", dict(profile(), target="Local staging", hosting="local"))
            start(project, "new-project", "evaluate", "Last box · Bakery pilot (simulation)", until="improve")
            while step := next_step(run := load_run(project)):
                key = step["id"]
                if key == "deploy":
                    token = release(project, run, "prepare")["id"]
                    for action in ("preview", "apply", "verify"):
                        release(project, load_run(project), action, token)
                    continue
                name = f"runs/{run['id']}/reports/{key}.json"
                report = dict(REPORTS[key], summary=SUMMARIES[key])
                if key == "experiment":
                    report.update(metric="Collected reservations per week", basis="Simulated founder accepts pilot risk")
                if key == "launch":
                    report.update(event="First pickup within 7 days", next_decision="Review collection and missed pickup rates")
                project.save(name, report)
                submit(project, run, key, ".ingenify/" + name, GOOD if key == "test" else None)
            render(project, run)
            out = ROOT / "build/demo.html"
            atomic(out, project.state("dashboard.html").read_bytes())
            print(f"{run['release']['status']} in disposable staging. Offline dashboard at {out}")


if __name__ == "__main__":
    main()
