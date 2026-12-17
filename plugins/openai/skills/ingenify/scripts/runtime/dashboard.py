"""Offline, script-free snapshot. Never embed raw logs or commands."""
from html import escape
from .flow import ROOT
from .state import proof, next_step
from .storage import now


def text(value):
    return escape(str(value)) if value is not None else "Unknown"


def table(title, columns, rows):
    states = {"passed", "live_verified", "done", "failed", "stale", "blocked"}
    names = "".join(f"<th>{c}</th>" for c in columns)
    body = "".join(f'<tr><td>{text(name)}</td><td><span class="{status if str(status) in states else ""}">{text(status)}</span></td>'
                   f'<td>{text(note)}</td></tr>' for name, status, note in rows)
    return f"<section><h2>{title}</h2><table><thead><tr>{names}</tr></thead><tbody>{body}</tbody></table></section>"


def rate(value):
    return f"{value:.1%}" if value is not None else "Unknown"


def render(project, run):
    steps = run["steps"]
    evidence = {s["id"]: proof(project, run, s["id"]) for s in steps if s["status"] == "passed"}
    reports = {key: item["report"] for key, item in evidence.items()}
    release = run.get("release", {})
    state = "stale" if release.get("invalidated") else release.get("status", "Not released")
    active = next_step(run)
    total = sum(s["status"] != "skipped" for s in steps[:steps.index(next(
        s for s in steps if s["id"] == run["until"]))+1])
    html = (f'<header><strong>Ingenify / {text(run["route"])} · {text(run["status"])}</strong>'
            f'<h1>{text(run["goal"])}</h1><p>Next · {text(active["id"]) if active else "Scope complete"}</p>'
            f'<progress aria-label="Progress" value="{min(len(reports),total)}" max="{total}"></progress>'
            f'<p>{min(len(reports),total)} of {total} checks passed in scope</p></header><div class="grid">')
    if any(reports.get(key, {}).get("demand_status") == "pilot_only" for key in ("idea", "experiment")):
        html += ("<article><small>Private pilot</small><p>Demand remains unverified. "
                 "Local staging only. Revisit the demand decision before launch.</p></article>")
    if "test" in evidence:
        result = evidence["test"]["checks"][0]
        html += (f'<article><small>Executed tests</small><p>{text(result["executed"])} executed · '
                 f'{text(result["failed"])} failed</p></article>')
    cards = {"Opportunity": ("idea", "recommendation"), "Market": ("market", "demand"),
             "Experiment": ("experiment", "metric"), "MVP": ("scope", "included"),
             "Engineering": ("implement", "summary"), "Quality": ("security", "summary"),
             "Activation": ("launch", "event"), "Next decision": ("launch", "next_decision")}
    for label, (key, field) in cards.items():
        html += f'<article><small>{label}</small><p>{text(reports.get(key, {}).get(field))}</p></article>'
    html += (f'<article><small>Release</small><p>{text(state)} · {text(release.get("target"))}'
             f' · {text(release.get("release_version"))}</p></article></div>')
    if "test" in evidence and (cases := evidence["test"]["checks"][0].get("cases")):
        check = evidence["test"]["checks"][0]
        def provenance(name):
            source = check.get("sources", {}).get(name)
            if isinstance(source, list):
                return f"{len(source)} sources verified"
            if source:
                return "Source verified"
            return "File verified" if name in check.get("artifacts", {}) else "Test runner"

        html += table("Required tests", ["Case", "Result", "Source"], [
            (name, status, provenance(name)) for name, status in cases.items()])
        if traces := check.get("operation_traces"):
            html += table("Operation history", ["Case", "Steps", "Versions"], [
                (name + (f' · {trace["target_count"]} records' if "target_count" in trace else ""),
                 " → ".join(trace["actions"]), f'{trace["from_version"]} → {trace["to_version"]}')
                for name, trace in traces.items()])
    if "test" in evidence and (frames := evidence["test"]["checks"][0].get("visual_frames")):
        html += table("Responsive layout", ["Frame and viewport", "Max deviation", "Interaction checks"], [
            (name + " · " + " × ".join(map(str, frame["viewport"])), f'{frame["max_delta"]:g} CSS px',
             "Keyboard and reduced motion checked")
            for name, frame in frames.items()])
    if "deploy" in evidence:
        html += table("Release checks", ["Operation", "Result", "Time (UTC)"], [
            (check["operation"], "passed" if check["exit"] == 0 and check.get("matches", True)
             else "failed", check.get("at")) for check in evidence["deploy"]["checks"]])
    board = reports.get("implement", reports.get("plan"))
    if board:
        html += table("Work", ["Task", "Status", "Requirement · dependencies · acceptance"], [
            (task["id"], task["status"], f'{task["requirement"]} · {", ".join(task["depends"]) or "None"}'
             f' · {task["acceptance"]}') for task in board["tasks"]])
    if launch := reports.get("launch"):
        metrics = launch.get("observed", {})
        rows = [(launch["event"], rate(metrics.get("activation")),
                 f'{launch["denominator"]} · {launch["window"]} · {launch["feedback"]}')]
        if metrics:
            rows.append(("Activated", f'{metrics["activated"]} / {metrics["eligible"]}', metrics["source"]))
            rows.append(("Retention", rate(metrics["retention"]), metrics.get("retention_window")))
        html += table("Measurement", ["Event", "Observed", "Cohort and source"], rows)
    html += table("Evidence", ["Step", "Status", "Observation"], [
        (s["id"], s["status"], reports.get(s["id"], {}).get("summary", s.get("reason", "—"))) for s in steps])
    if project.state("seats.json").exists():
        data = project.load("seats.json")
        if data.get("run_id") == run["id"]:
            html += table("Team", ["Seat", "Status", "Owner and evidence"], [
                (s["id"], s["status"], f'{s.get("agent", "")} · {s.get("model", "")} · {s.get("evidence", "")}')
                for s in data["seats"]])
    html += f'<footer>Offline snapshot · {now()} · Run {text(run["id"])}</footer>'
    source = ROOT / "skills/dashboard/assets/board.html"
    if not source.exists():
        source = ROOT / "references/procedures/dashboard/assets/board.html"
    snapshot = source.read_text(encoding="utf-8").replace("{{content}}", html)
    project.save(f"runs/{run['id']}/dashboard.html", snapshot)
    project.save("dashboard.html", snapshot)
    return {"snapshot": ".ingenify/dashboard.html"}
