"""Specific success predicates for document, execution and release gates."""
import json
import math
import statistics
import struct
import subprocess
import uuid
from urllib.parse import urlparse

from .board import check_outputs, contract, waves
from .contracts import validate
from .flow import QUALITY, require
from .state import (RECORD_ACTIONS, TRACE_ACTIONS, demand_confirmed, next_step, persist, proof,
                    step_for, trace_results)
from .storage import checksum, now, read, source_digest

FIELDS = {
    "idea": "recommendation buyer problem",
    "market": "segment demand unknowns",
    "customer": "behavior interview_plan",
    "competitors": "direct indirect differentiation",
    "experiment": "hypothesis method metric threshold duration decision",
    "strategy": "customer value channel",
    "economics": "revenue costs scenarios",
    "price": "payer unit hypothesis",
    "scope": "included excluded backlog acceptance",
    "outcome": "user task metric activation",
    "interface": "journey accessibility states",
    "architecture": "profiles contracts persistence tradeoffs",
    "repro": "observed expected",
    "red": "observed expected",
    "cause": "location mechanism",
    "baseline": "contract acceptance",
    "ci": "pipeline build tests",
    "test": "behaviors",
    "review": "reviewer findings",
    "security": "controls risks",
    "pr": "url",
    "launch": "onboarding channel event denominator window feedback next_decision",
    "improve": "lesson action",
}
MEMORY = {"idea": "product", "architecture": "technical", "improve": "operational"}


def filled(data, fields):
    for key in fields.split():
        value = data.get(key)
        require(isinstance(value, (str, list, dict)) and value and str(value).strip(),
                f"Missing or empty {key}")


def cohort(data):
    """Derive rates only from a named, aggregate cohort with a complete window."""
    filled(data, "source window")
    eligible, activated, retained = (data.get(key) for key in ("eligible", "activated", "retained"))
    require(type(eligible) is int and type(activated) is int and 0 <= activated <= eligible,
            "Invalid activation counts")
    require(retained is None or (type(retained) is int and 0 <= retained <= activated),
            "Invalid retention count")
    if retained is not None:
        filled(data, "retention_window")
    return {"activation": activated / eligible if eligible else None,
            "retention": retained / activated if retained is not None and activated else None}


def run_command(project, argv, timeout=600, capture=False, env=None):
    require(type(argv) is list and argv and all(type(a) is str and a for a in argv), "Expected argv")
    try:
        p = subprocess.run(argv, cwd=project.root, stdin=subprocess.DEVNULL, env=env,
                           stdout=subprocess.PIPE if capture else subprocess.DEVNULL,
                           stderr=subprocess.DEVNULL,
                           timeout=timeout, check=False)
    except (OSError, subprocess.TimeoutExpired) as exc:
        raise ValueError(f"Command unavailable or timed out: {argv[0]}") from exc
    return {"argv": argv, "exit": p.returncode}, p.stdout


def geometry(frame):
    require(isinstance(frame, dict), "Expected a visual frame")
    viewport, boxes = frame.get("viewport"), frame.get("boxes")
    require(isinstance(viewport, list) and len(viewport) == 2 and
            all(type(n) is int and 0 < n <= 32768 for n in viewport), "Invalid viewport")
    require(isinstance(boxes, dict) and boxes, "Missing landmark boxes")
    for name, rect in boxes.items():
        require(name.strip() and isinstance(rect, list) and len(rect) == 4 and
                all(type(n) in (float, int) and -1e7 < n < 1e7 for n in rect) and
                rect[2] > 0 and rect[3] > 0, "Invalid landmark box")
    return viewport, boxes


def visual_result(targets, measurements):
    require(isinstance(measurements, dict), "Missing visual measurements")
    result = {}
    for name, spec in targets.items():
        actual = measurements.get(name)
        viewport, boxes = geometry(actual)
        require(viewport == spec["viewport"] and boxes.keys() == spec["boxes"].keys(),
                f"Wrong viewport or landmarks for {name}")
        require(type(actual.get("overflow_px")) in (float, int) and actual["overflow_px"] == 0
                and actual.get("reduced_motion_checked") is True and actual.get("keyboard_checked") is True,
                f"Overflow or incomplete interaction checks for {name}")
        delta = max(abs(a - b) for k, rect in boxes.items() for a, b in zip(rect, spec["boxes"][k]))
        require(delta <= spec["tolerance"], f"Layout drift in {name} ({delta:g} CSS px)")
        result[name] = dict(viewport=viewport, boxes=boxes, max_delta=delta,
                            overflow_px=0, reduced_motion_checked=True, keyboard_checked=True)
    return result


def verify_capture(source, viewport):
    with source.open("rb") as stream:
        header = stream.read(24)
    require(len(header) == 24 and header[:16] == b"\x89PNG\r\n\x1a\n\0\0\0\rIHDR" and
            list(struct.unpack(">II", header[16:])) == viewport,
            "Expected a PNG viewport capture at one device pixel per CSS pixel")


def measured_result(project, run, key, report, check, out):
    """Keep counters, predeclared case outcomes and matched benchmark measurements."""
    try:
        result = json.loads(out.strip().splitlines()[-1])
    except (IndexError, ValueError):
        raise ValueError("Expected a JSON test summary on the last stdout line") from None
    require(isinstance(result, dict), "Invalid command summary")
    if key == "test":
        require(type(result.get("executed")) is int and result["executed"] > 0
                and type(result.get("failed")) is int and result["failed"] == 0,
                "Require at least one executed test and zero failures")
        check.update(executed=result["executed"], failed=result["failed"])
        contract = proof(project, run, "ci")
        ci = contract["report"]
        if "visual_frames" in ci:
            require(report["surface"] == "ui", "Expected a visual surface")
            check["visual_frames"] = visual_result(ci["visual_frames"], result.get("visual_frames"))
        required = ci.get("required_cases", [])
        if required:
            cases = result.get("cases")
            require(isinstance(cases, dict) and len(required) <= result["executed"]
                    and all(cases.get(name) == "passed" for name in required),
                    "Missing, skipped, failed or undercounted required case")
            check["cases"] = {name: cases[name] for name in required}
        if ci.get("case_artifacts"):
            hashes = result.get("artifacts")
            require(isinstance(hashes, dict), "Missing artifact digests from the test runner")
            check["artifacts"] = {}
            for name, path in ci["case_artifacts"].items():
                source = project.local(path)
                require(source.is_file() and source.stat().st_size and checksum(source) == hashes.get(name),
                        f"Missing or mismatched artifact for {name}")
                if name in ci.get("visual_frames", {}):
                    verify_capture(source, ci["visual_frames"][name]["viewport"])
                if name in ci.get("case_sources", {}):
                    original = ci["case_sources"][name]
                    expected = source_digest(original, contract["inputs"].__getitem__)
                    current = source_digest(original, lambda p: checksum(project.local(p)))
                    require(read(source).get("source_sha256") == expected == current,
                            f"Receipt source mismatch for {name}")
                    check.setdefault("sources", {})[name] = expected
                check["artifacts"][name] = hashes[name]
            if "operation_traces" in ci:
                check["operation_traces"] = trace_results(project, ci)
    if run["route"] != "performance":
        return
    filled(result, "workload result")
    samples = result.get("samples")
    require(isinstance(samples, list) and len(samples) >= 3 and
            all(type(n) in (float, int) and 0 <= n < math.inf for n in samples),
            "Benchmark requires repeated finite nonnegative samples")
    require(all(isinstance(result[k], str) for k in ("workload", "result")), "Use stable workload and result ids")
    check.update(workload=result["workload"], result=result["result"], samples=samples,
                 median=statistics.median(samples))
    if key == "baseline":
        require(report.get("direction") in ("lower", "higher") and
                type(report.get("threshold")) in (float, int) and 0 <= report["threshold"] < math.inf,
                "Declare a numeric median threshold and direction")
        return
    before = proof(project, run, "baseline")
    baseline = before["checks"][0]
    require(before["revision"] != run["revision"], "Compare a distinct candidate revision")
    require(all(baseline[k] == check[k] for k in ("argv", "workload", "result")),
            "Benchmark command, workload or observable result changed")
    sign = 1 if before["report"]["direction"] == "higher" else -1
    require(sign * check["median"] >= sign * before["report"]["threshold"]
            and sign * check["median"] > sign * baseline["median"], "Measured improvement missed target")


def check_report(project, run, key, report):
    filled(report, "summary " + FIELDS.get(key, ""))
    require(isinstance(report["summary"], str), "Use a text summary")
    paths = report.get("inputs", [])
    require(isinstance(paths, list) and all(type(p) is str and p for p in paths)
            and len(paths) == len(set(paths)), "Expected distinct input paths")
    if key in {"review", "security"}:
        require(type(report.get("blocking")) is int and report["blocking"] == 0,
                "Blocking findings must be resolved")
    if key in MEMORY:
        filled(report, "decision why")
    if key == "idea":
        require(report.get("evidence") in ("observed", "documented", "assumed", "unknown"),
                "Classify the evidence")
        if run["route"] == "explore":
            options = report.get("options")
            require(isinstance(options, list) and all(isinstance(s, str) and s.strip() for s in options)
                    and len({s.strip().casefold() for s in options}) >= 20, "Provide 20 distinct options")
    if key in {"experiment", "idea"} and (key == "experiment" or run["route"] == "execute"):
        if key == "experiment":
            require(report["decision"] in ("proceed", "test", "pivot", "stop", "pilot"), "Unknown experiment decision")
            require((report["decision"] == "pilot") == (report.get("demand_status") == "pilot_only"),
                    "A pilot requires pilot_only status")
        if run["until"] != key:
            require(demand_confirmed(report, run["until"]),
                    "Record demand evidence or explicit founder acceptance")
    if key == "outcome":
        require(type(report.get("needs_ui")) is bool, "needs_ui must be boolean")
    if key == "interface":
        attached = {project.local(p) for p in paths}
        required = {"structure.md", "tokens.css", "mockup.html"}
        complete = any(all(file in attached and file.is_file() and file.stat().st_size
                           for file in (folder / name for name in required))
                       for folder in {p.parent for p in attached})
        require(report.get("audit_passed") is True and complete,
                "Incomplete design audit. Attach structure.md, tokens.css and mockup.html together")
    if key == "baseline":
        extras = {"feature": "api", "refactor": "equivalence", "performance": "metric target",
                  "migration": "compatibility recovery transition"}
        filled(report, extras[run["route"]])
        if run["route"] == "migration":
            change = report["transition"]
            require(isinstance(change, dict), "Specify a transition from the existing system")
            filled(change, "source destination cutover")
            require(change["source"] != change["destination"], "Use release for an unchanged system")
    if key in ("plan", "implement"):
        schedule = waves(report)
        if key == "plan":
            for task in report["tasks"]:
                if task.get("removed"):
                    require(all(project.local(f).is_file() for f in task["files"]), "Missing deletion target")
        if key == "implement":
            planned = proof(project, run, "plan")["report"]["tasks"]
            require(contract(planned) == contract(report["tasks"]), "Plan changed, invalidate plan")
            require(not schedule, "Incomplete task board")
            check_outputs(project, report["tasks"])
    if key == "ci":
        require(report.get("inputs"), "Reference the pipeline or local verification script")
        if "required_cases" in report:
            names = report["required_cases"]
            require(isinstance(names, list) and names and
                    all(isinstance(s, str) and s == s.strip() and 0 < len(s) <= 100 for s in names)
                    and len(names) == len(set(names)), "Expected distinct case names")
        if "case_artifacts" in report:
            files = report["case_artifacts"]
            require(isinstance(files, dict) and files and set(files) <= set(report.get("required_cases", [])),
                    "Bind each artifact to a required case")
            require(all(isinstance(f, str) and f.strip() for f in files.values()),
                    "Supply project-relative artifact paths")
            require(len({str(project.local(f)).casefold() for f in files.values()}) == len(files),
                    "Use a different artifact for each case")
        if "visual_frames" in report:
            frames = report["visual_frames"]
            require(isinstance(frames, dict) and frames and set(frames) <= set(report.get("case_artifacts", {})),
                    "Bind each visual frame to a required screenshot")
            widths = set()
            for frame in frames.values():
                widths.add(geometry(frame)[0][0])
                require(type(frame.get("tolerance")) in (int, float) and 0 <= frame["tolerance"] <= 4,
                        "Expected visual tolerance between 0 and 4 CSS px")
            require(len(widths) >= 2, "Include narrow and wide visual frames")
        if "case_sources" in report:
            sources = report["case_sources"]
            require(isinstance(sources, dict) and sources and set(sources) <= set(report.get("case_artifacts", {}))
                    and not set(sources).intersection(report.get("visual_frames", {})),
                    "Bind each source to a required JSON receipt")
            outputs = {str(project.local(p)).casefold() for p in report["case_artifacts"].values()}
            for binding in sources.values():
                paths = binding if isinstance(binding, list) else [binding]
                require(paths and (isinstance(binding, str) or len(paths) >= 2)
                        and all(isinstance(p, str) and p in report["inputs"] for p in paths),
                        "Declare each source as a separate CI input")
                files = {str(project.local(p)).casefold() for p in paths}
                require(len(files) == len(paths) and files.isdisjoint(outputs),
                        "Use distinct source paths separate from artifacts")
        if "operation_traces" in report:
            traces = report["operation_traces"]
            require(isinstance(traces, dict) and traces and set(traces) <= set(report.get("case_artifacts", {}))
                    and set(traces).isdisjoint(report.get("visual_frames", {})), "Invalid trace receipts")
            for case, spec in traces.items():
                require(isinstance(spec, dict) and set(spec) <= {"actions", "after", "target_count"}
                        and isinstance(spec.get("actions"), list) and spec["actions"]
                        and all(a in TRACE_ACTIONS for a in spec["actions"])
                        and ("target_count" not in spec or type(spec["target_count"]) is int
                             and spec["target_count"] > 0 and all(a in RECORD_ACTIONS for a in spec["actions"]))
                        and ("after" not in spec or isinstance(spec["after"], str) and spec["after"] in traces),
                        f"Invalid trace specification for {case}")
            for case in traces:
                chain = set()
                while case is not None:
                    require(case not in chain, "Circular trace dependency")
                    chain.add(case)
                    case = traces[case].get("after")
    if key == "test":
        require(report.get("surface") in ("ui", "api", "cli", "service", "library"), "Exercise a real surface")
        if run["needs_ui"] or report["surface"] == "ui":
            require(report["surface"] == "ui" and report.get("visual_checked") is True, "Missing UI verification")
        tasks = proof(project, run, "plan")["report"]["tasks"]
        require(isinstance(report["behaviors"], dict) and all(report["behaviors"].values())
                and set(report["behaviors"]) == {t["id"] for t in tasks}, "Missing acceptance coverage")
        if run["route"] in {"performance", "migration", "refactor"}:
            filled(report, "comparison")
            require(report.get("target_met") is True, "Acceptance baseline not met")
    if key == "review":
        require(report.get("independent") is True,
                "Independent review required with no blockers")
    if key == "security":
        require(type(report.get("critical")) is int and report["critical"] == 0, "Unresolved security findings")
    if key == "launch":
        require("observed" not in report, "Supply the source cohort instead of an estimated rate")
        if "cohort" in report:
            require(report["cohort"] in paths, "Attach the measured cohort as an input")
            data = read(project.local(report["cohort"]))
            require(data.get("window") == report["window"], "Cohort and activation windows differ")
            report["observed"] = dict(cohort(data), source=data["source"], eligible=data["eligible"],
                                      activated=data["activated"], retention_window=data.get("retention_window"))
    if key == "pr":
        require(isinstance(report["url"], str), "Expected a remote PR URL")
        url = urlparse(report["url"])
        require(url.scheme == "https" and url.hostname and not url.username, "Invalid remote PR URL")
        status = project.git("status", "--porcelain", "--", ".")
        require(run["revision"]["head"] and status.returncode == 0 and not status.stdout,
                "PR needs a clean committed revision")
    if key == "deploy":
        raise ValueError("Only release verify can pass deploy")


def remember(project, run, key, data, evidence):
    domain = MEMORY[key]
    record = dict(domain=domain, run=run["id"], date=now(), decision=data["decision"],
                  why=data["why"], shape=data.get("shape"), valid_while=data.get("valid_while", "inputs unchanged"),
                  evidence=evidence)
    name = f"runs/{run['id']}/decisions/{key}.json"
    project.save(name, record)
    log = "lessons.md" if key == "improve" else "memory.md"
    path = project.state(log)
    old = path.read_text() if path.exists() else ""
    line = f"- {record['date']} [{domain}] {record['decision']} — {record['why']} ({evidence})\n"
    if key == "improve":
        line += f"  {data['lesson']} → {data['action']}\n"
    project.save(log, old + line)
    return ".ingenify/" + name


def record(project, run, step, report, checks, inputs):
    key = step["id"]
    eid = uuid.uuid4().hex
    filename = f"runs/{run['id']}/evidence/{key}-{eid}.json"
    item = dict(version=1, id=eid, run=run["id"], step=key, summary=report["summary"], report=report,
                revision=run["revision"], created=now(), checks=checks, inputs=inputs)
    if key in MEMORY:
        decision = remember(project, run, key, report, filename)
        inputs[decision] = checksum(project.local(decision))
    validate("evidence", item)
    project.save(filename, item)
    step.update(status="passed", evidence=filename, digest=checksum(project.state(filename)))
    step.pop("reason", None)
    step.pop("checks", None)
    if key == "outcome":
        run["needs_ui"] = report["needs_ui"]
        ui = step_for(run, "interface")
        if not run["needs_ui"]:
            ui.update(status="skipped", reason="No user interface")
        else:
            ui.pop("reason", None)
    persist(project, run)
    return item


def submit(project, run, key, report_path, argv=None, expected_exit=1, authorized_reruns=()):
    step = next_step(run)
    require(run["status"] == "active" and step and step["id"] == key, "Wrong step or inactive run")
    require(key != "deploy", "Use release commands")
    path = project.local(report_path)
    require(path.parent == project.state(f"runs/{run['id']}/reports") and path.name == f"{key}.json",
            "Use a step-specific report inside the current run's reports directory")
    report = read(path)
    check_report(project, run, key, report)
    inputs = {str(path.relative_to(project.root)): checksum(path)}
    for name in report.get("inputs", []):
        inputs[name] = checksum(project.local(name))
    must_run = key in {"red", "repro", "test", "pr"} or (key == "baseline" and run["route"] != "feature")
    require(bool(argv) == must_run, "A command is required only for an executable gate")
    step.update(status="running")
    persist(project, run)
    checks = []
    try:
        if must_run:
            measured = key == "test" or (key == "baseline" and run["route"] == "performance")
            check, out = run_command(project, argv, capture=key == "pr" or measured)
            checks.append(check)
            if key in ("red", "repro"):
                require(0 < expected_exit < 126 and check["exit"] == expected_exit,
                        "Expected failure did not reproduce")
            else:
                require(check["exit"] == 0, "Verification command failed")
            if measured:
                measured_result(project, run, key, report, check, out)
            if key == "pr":
                pr = json.loads(out)
                require(isinstance(pr, dict) and pr["url"] == report["url"] and pr["headRefOid"] == run["revision"]["head"]
                        and pr["state"] == "OPEN" and pr["isDraft"] is False, "Remote PR mismatch")
            if key == "test":
                for prev in run["steps"]:
                    if prev["id"] in {"repro", "red"}:
                        original = proof(project, run, prev["id"])["checks"][0]["argv"]
                        if all(c["argv"] != original for c in checks):
                            # Only re-run the red command the operator explicitly approved.
                            require(prev["id"] in authorized_reruns and original in report.get("rerun", []),
                                    f"Review the original argv, include it in rerun and pass --rerun {prev['id']}")
                            repeated, _ = run_command(project, original)
                            checks.append(repeated)
                            require(repeated["exit"] == 0, "Original reproduction still fails")
                ci = proof(project, run, "ci")["report"]
                for case, binding in ci.get("case_sources", {}).items():
                    require(source_digest(binding, lambda p: checksum(project.local(p))) == check["sources"][case],
                            "Receipt source changed during verification")
                for case, path in ci.get("case_artifacts", {}).items():
                    sha = check["artifacts"][case]
                    require(inputs.get(path, sha) == sha and checksum(project.local(path)) == sha,
                            "Test artifact changed during verification")
                    inputs[path] = sha
        if key in QUALITY or must_run:
            require(run["revision"] == project.revision(), "Source changed during verification")
        return record(project, run, step, report, checks, inputs)
    except (OSError, ValueError, KeyError) as exc:
        step.update(status="failed", reason=str(exc), checks=checks)
        persist(project, run)
        raise
