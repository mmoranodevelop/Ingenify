"""A single active project cursor, plus immutable per-attempt evidence."""
import re
import uuid

from .board import check_outputs
from .contracts import validate
from .flow import FINAL, QUALITY, ROOT, require, steps_for
from .storage import checksum, now, read, source_digest
from .visual import require_frames, ui_expected, verify_capture, visual_result


RECORD_ACTIONS = ("create", "read", "update", "delete")
TRACE_ACTIONS = (*RECORD_ACTIONS, "design", "reshape", "restore")


def trace_results(project, ci):
    """Check transition continuity independently of declaration and execution order."""
    traces = ci["operation_traces"]
    require(isinstance(traces, dict) and traces, "Empty trace contract")
    seen, starts, ends, summaries = set(), {}, {}, {}
    for case, spec in traces.items():
        doc = read(project.local(ci["case_artifacts"][case]))
        events = doc.get("operations") if isinstance(doc, dict) else None
        msg = f"Invalid operation trace for {case}"
        require(isinstance(events, list) and len(events) == len(spec["actions"]), msg)
        for i, (action, event) in enumerate(zip(spec["actions"], events)):
            require(isinstance(event, dict) and event.get("action") == action and action in TRACE_ACTIONS
                    and {"app_id", "operation_id", "base", "version", "before", "after"} <= event.keys(), msg)
            op, app = event["operation_id"], event["app_id"]
            base, version = event["base"], event["version"]
            before, after = event["before"], event["after"]
            require(all(isinstance(k, str) and k.strip() == k and k for k in (op, app))
                    and op not in seen and type(base) is int and type(version) is int and base >= 0
                    and (base == 0) == (action == "design") and version == base + int(action != "read")
                    and (before == after) == (action == "read") and (before is None) == (base == 0)
                    and all(isinstance(h, str) and re.fullmatch("[0-9a-f]{64}", h)
                            for h in ([before, after] if base else [after])), msg)
            if "target_count" in spec:
                ids = event.get("targets")
                require(isinstance(ids, list) and len(ids) == spec["target_count"]
                        and all(isinstance(t, str) and t.strip() == t and t for t in ids)
                        and len(set(ids)) == len(ids) and ids == events[0]["targets"], msg)
            seen.add(op)
            if i:
                require(ends[case] == (app, base, before), msg)
            else:
                starts[case] = app, base, before
            ends[case] = app, version, after
        summaries[case] = dict(actions=spec["actions"], from_version=starts[case][1], to_version=ends[case][1])
        if "target_count" in spec:
            summaries[case]["target_count"] = spec["target_count"]
    for case, spec in traces.items():
        if "after" in spec:
            require(ends[spec["after"]] == starts[case], f"Broken trace link for {case}")
    return summaries


def step_for(run, key):
    step = next((s for s in run["steps"] if s["id"] == key), None)
    require(step, f"No step {key} on this route")
    return step


def next_step(run):
    for step in run["steps"]:
        if step["status"] not in FINAL:
            return step
        if step["id"] == run["until"]:
            return None


def handoff(run):
    """Describe the next assignment from revalidated state. Never dispatch or authorize it."""
    plan = {"run": run["id"], "sequence": run["sequence"], "status": run["status"],
            "until": run["until"], "revision": run["revision"], "assignment": None}
    step = next_step(run)
    if not step or run["status"] != "active":
        return plan
    if step["status"] in ("running", "blocked", "failed"):
        return dict(plan, attention=step["id"], reason=step.get("reason", step["status"]))
    roles = {"idea": "sampler", "market": "sampler", "customer": "sampler", "competitors": "sampler",
             "experiment": "sampler", "interface": "designer", "architecture": "planner", "plan": "planner",
             "repro": "tester", "red": "tester", "implement": "maker", "ci": "maker", "test": "tester",
             "review": "reviewer", "security": "reviewer", "pr": "releaser", "deploy": "releaser"}
    key, skill = step["id"], step["skill"]
    role = roles.get(key, "lead")
    if (ROOT / "references/flows.json").is_file():
        procedure = ROOT / "references/procedures" / skill / "procedure.md"
        roles_dir = ROOT / "references/roles"
        if not roles_dir.is_dir():
            roles_dir = ROOT.parents[1] / "agents"
    else:
        procedure, roles_dir = ROOT / "skills" / skill / "SKILL.md", ROOT / "agents"
    brief = roles_dir / f"{role}.md"
    require(brief.is_file() and procedure.is_file(), "Missing assignment resources. Check the installation.")
    plan["assignment"] = dict(step=key, status=step["status"], role=role, role_file=str(brief),
                              procedure=str(procedure), independent=key == "review",
                              report=f".ingenify/runs/{run['id']}/reports/{key}.json")
    return plan


def demand_confirmed(report, until=None):
    basis = report.get("basis")
    if report.get("demand_status") == "pilot_only":
        return (report.get("decision") == "pilot" and until not in (None, "launch", "improve")
                and isinstance(basis, str) and bool(basis.strip()))
    return (report.get("decision") not in ("stop", "pivot", "test", "pilot")
            and report.get("demand_status") in ("supported", "risk_accepted")
            and isinstance(basis, str) and bool(basis.strip()))


def verify_shape(project, run):
    validate("run", run)
    meta = project.load("project.json")
    validate("project", meta)
    require(meta["id"] == run["project_id"], "Wrong project")
    require(re.fullmatch("[0-9a-f]{32}", run["id"]), "Invalid run id")
    expected = steps_for(run["flow"], run["route"], run["pr"])
    require(len(expected) == len(run["steps"]), "Missing steps")
    step_for(run, run["until"])
    require(run["brief"]["doing"] == run["goal"], "Goal change requires a new run")
    if "scope" in run["brief"]:
        scope = run["brief"]["scope"]
        require(isinstance(scope, dict) and scope.get("reason") in ("complex", "ambiguous", "high-impact", "explicit")
                and scope.get("through") == run["until"] and scope.get("goal") == run["goal"],
                "Scope differs from the accepted goal or stop")
    if run["flow"] == "new-project" and step_for(run, "outcome")["status"] != "passed":
        require(run["needs_ui"] is None, "Premature interface decision")
    if run["status"] == "completed":
        require(next_step(run) is None, "Incomplete run marked completed")
    for step, template in zip(run["steps"], expected):
        for field in ("id", "skill", "depends", "when", "routes"):
            require(step.get(field) == template.get(field), f"Invalid step definition: {field}")
        skip = template["status"] == "skipped" or (step["id"] == "interface" and run["needs_ui"] is False)
        require(skip == (step["status"] == "skipped"), f"Invalid skip on {step['id']}")


def persist(project, run):
    verify_shape(project, run)
    if run["status"] == "active" and next_step(run) is None:
        run["status"] = "completed"
    run["sequence"] += 1
    run["updated"] = now()
    project.save("run.json", run)


def start(project, flow, route, goal, until="security", pr=False, migrating=False, *,
          scope_reason=None, approved_through=None):
    require(not project.state("run.json").exists() or migrating, "Archive or resume the active run first")
    require(goal.strip(), "Supply the purpose")
    if scope_reason or approved_through:
        require(scope_reason in ("complex", "ambiguous", "high-impact", "explicit")
                and approved_through == until, "Wait for approval of the current scope")
    steps = steps_for(flow, route, pr)
    require(any(s["id"] == until and s["status"] != "skipped" for s in steps), "Invalid stop point")
    if not project.state("project.json").exists():
        project.save("project.json", {"version": 1, "id": uuid.uuid4().hex, "created": now()})
    run = dict(version=1, id=uuid.uuid4().hex, project_id=project.load("project.json")["id"],
               goal=goal, flow=flow, route=route, pr=pr, until=until, status="active",
               revision=project.revision(), sequence=0, needs_ui=None, steps=steps)
    run["brief"] = {"doing": goal, "skills": [s["skill"] for s in steps[:steps.index(step_for(run, until))+1]
                                               if s["status"] != "skipped"],
                    "output": f"Verified evidence through {until}"}
    if scope_reason:
        run["brief"]["scope"] = {"reason": scope_reason, "through": until, "goal": goal}
    for path in ("product", "architecture", "engineering", "releases",
                 *(f"runs/{run['id']}/{d}" for d in ("reports", "decisions", "evidence"))):
        project.state(path).mkdir(parents=True, exist_ok=True)
    if not migrating:
        persist(project, run)
    return run


def migrate(project):
    old = project.load("run.json")
    require("version" not in old and old.get("flow") in ("change", "new-project")
            and isinstance(old.get("steps"), list), "Expected a 0.1.0 run")
    name = "runs/legacy-" + uuid.uuid4().hex + "/run.json"
    project.save(name, project.state("run.json").read_bytes())
    # Old path-only evidence cannot certify a passing run.
    run = start(project, old["flow"], "bug" if old["flow"] == "change" else "evaluate",
                old["goal"], migrating=True)
    run.update(legacy=name, status="paused")
    persist(project, run)
    return run


def proof(project, run, key):
    step = step_for(run, key)
    path = project.state(step["evidence"])
    require(checksum(path) == step["digest"], "Evidence changed")
    result = read(path)
    validate("evidence", result)
    require(result["run"] == run["id"] and result["step"] == key, "Mismatched evidence")
    return result


def invalidate(run, key, reason):
    tail = run["steps"][run["steps"].index(step_for(run, key)):]
    for s in tail:
        if s["status"] not in {"pending", "skipped"}:
            s.update(status="stale", reason=reason)
    if any(s["id"] in {"baseline", "repro"} for s in tail):
        run["needs_ui"] = None
    if any(s["id"] == "outcome" for s in tail):
        run["needs_ui"] = None
        step_for(run, "interface").update(status="pending")
    if run["status"] == "completed" and next_step(run):
        run["status"] = "active"
    if "release" in run and not run["release"].get("invalidated") and any(s["id"] == "deploy" for s in tail):
        run["release_attempt"] = run.get("release_attempt", 1) + 1
        run["release"]["invalidated"] = True


def verify_deployment(project, run, evidence):
    """Reconcile the mutable cursor with its release record and checked inputs."""
    rel = run["release"]
    rid = evidence["report"]["release_id"]
    require(isinstance(rid, str) and re.fullmatch("[0-9a-f]{64}", rid), "Invalid release id")
    require(rel == project.load(f"releases/{rid}.json") and rel["id"] == rid
            and rel["run"] == run["id"] and not rel.get("invalidated"), "Release record changed")
    profile = project.load("infrastructure.json")
    states = {"staging": "staging_verified", "production": "live_verified"}
    require(all(rel[key] == profile[key] for key in ("environment", "target", "release_version"))
            and rel["status"] == states[profile["environment"]] == evidence["report"]["summary"],
            "Release environment or version changed")
    require(rel["checks"] == evidence["checks"] and rel["revision"] == evidence["revision"]
            and any(a["operation"] == "apply" and a["id"] == rid for a in rel["approvals"]),
            "Missing deployment receipts")


def load_run(project, expect=None):
    run = project.load("run.json")
    require("version" in run, "Use run migrate first")
    verify_shape(project, run)
    require(expect is None or expect == run["sequence"], "Run changed, reload before writing")
    rev = project.revision()
    for step in run["steps"]:
        if step["status"] != "passed":
            continue
        key = step["id"]
        try:
            require(all(step_for(run, k)["status"] in FINAL for k in step["depends"]), "Missing prerequisite")
            e = proof(project, run, key)
            if key == "implement":
                check_outputs(project, e["report"]["tasks"])
            if key in ("test", "pr") or (key == "baseline" and run["route"] != "feature"):
                require(e["checks"] and all(c["exit"] == 0 for c in e["checks"]), "Missing passing command")
            if key in {"baseline", "repro"}:
                require(e["report"].get("needs_ui") is run["needs_ui"], "UI decision changed")
            if key == "ci" and ui_expected(run, e["report"]):
                require_frames(e["report"])
            if key == "test":
                check = e["checks"][0]
                require(check.get("executed", 0) > 0 and check.get("failed") == 0, "Missing test counts")
                contract = proof(project, run, "ci")
                ci = contract["report"]
                cases = ci.get("required_cases", [])
                require(check["executed"] >= len(cases)
                        and all(check.get("cases", {}).get(name) == "passed" for name in cases),
                        "Missing required case outcomes")
                for name, path in ci.get("case_artifacts", {}).items():
                    require(path in e["inputs"] and e["inputs"][path] == check.get("artifacts", {}).get(name),
                            "Missing case artifact")
                for name, binding in ci.get("case_sources", {}).items():
                    require(source_digest(binding, contract["inputs"].__getitem__) == check.get("sources", {}).get(name),
                            "Missing receipt source")
                if "operation_traces" in ci:
                    require(trace_results(project, ci) == check.get("operation_traces"), "Invalid trace summary")
                if ui_expected(run, ci) or e["report"].get("surface") == "ui":
                    require(e["report"].get("surface") == "ui" and e["report"].get("visual_checked") is True,
                            "Missing UI verification")
                    targets = require_frames(ci)
                    measured = check.get("visual_frames")
                    require(visual_result(targets, measured) == measured, "Visual results changed")
                    for case, frame in targets.items():
                        verify_capture(project.local(ci["case_artifacts"][case]), frame["viewport"])
            if key in ("red", "repro"):
                require(e["checks"] and 0 < e["checks"][0]["exit"] < 126, "Missing reproduction")
            if key == "deploy":
                verify_deployment(project, run, e)
            if key == "experiment" or (key == "idea" and run["route"] == "execute"):
                if run["steps"].index(step) < run["steps"].index(step_for(run, run["until"])):
                    require(demand_confirmed(e["report"], run["until"]), "Reconfirm demand or accepted risk")
            if key in QUALITY:
                require(e["revision"] == rev, "Source revision changed")
            for path, sha in e.get("inputs", {}).items():
                require(checksum(project.local(path)) == sha, f"Changed input {path}")
            if key == "outcome":
                require(e["report"]["needs_ui"] is run["needs_ui"], "UI decision changed")
        except (OSError, ValueError, KeyError) as error:
            invalidate(run, key, str(error))
            break
    run["revision"] = rev
    return run


def control(project, action, run, until=None, step=None, *, approved_through=None):
    if action == "pause":
        require(run["status"] == "active", "Only an active run can pause")
        run["status"] = "paused"
    elif action == "cancel":
        run["status"] = "cancelled"
    elif action == "resume":
        require(run["status"] != "cancelled", "Cancelled run")
        scope = run["brief"].get("scope")
        if approved_through is not None:
            require(approved_through == until, "Approval must match the new stop")
        if until:
            end = step_for(run, until)
            require(end["status"] != "skipped", "Cannot stop at skipped step")
            if scope and until != scope["through"]:
                require(approved_through == until, "Reconfirm the revised scope before changing the stop")
            if approved_through:
                run["brief"]["scope"] = {"reason": scope["reason"] if scope else "explicit",
                                          "through": until, "goal": run["goal"]}
            run["until"] = until
            run["brief"]["skills"] = [s["skill"] for s in run["steps"][:run["steps"].index(end)+1]
                                      if s["status"] != "skipped"]
            run["brief"]["output"] = f"Verified evidence through {until}"
            if run["flow"] == "new-project":
                gate = "idea" if run["route"] == "execute" else "experiment"
                decision = step_for(run, gate)
                if (run["steps"].index(end) > run["steps"].index(decision)
                        and decision["status"] == "passed"
                        and not demand_confirmed(proof(project, run, gate)["report"], until)):
                    invalidate(run, gate, "Reconfirm demand or accepted risk")
        run["status"] = "active"
    elif action == "invalidate":
        invalidate(run, step, "Inputs changed by operator")
    elif action == "archive":
        require(run["status"] != "active", "Pause or cancel before archiving")
        target = project.state(f"runs/{run['id']}/run.json")
        require(not target.exists(), "Archive already exists")
        persist(project, run)
        project.state("run.json").rename(target)
        return run
    else:
        raise ValueError("Invalid run operation")
    persist(project, run)
    return run


def restore(project, run_id):
    require(re.fullmatch("[0-9a-f]{32}", run_id or ""), "Invalid run id")
    require(not project.state("run.json").exists(), "Archive the active run first")
    path = project.state(f"runs/{run_id}/run.json")
    data = read(path)
    verify_shape(project, data)
    require(data["id"] == run_id, "Run id mismatch")
    path.rename(project.state("run.json"))
    return load_run(project)
