#!/usr/bin/env python3
"""Run Ingenify in the target project. All paths refer to --project."""
import argparse
import json
import sys
from pathlib import Path

sys.dont_write_bytecode = True

from runtime.board import waves
from runtime.evidence import cohort, submit
from runtime.flow import require, routes
from runtime.release import ADAPTERS, detect, doctor, init_profile, release
from runtime.state import control, handoff, load_run, migrate, next_step, persist, restore, start
from runtime.storage import Project, read


def parser():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--project", type=Path, default=Path.cwd())
    cli.add_argument("--expect", type=int, help="Require this run sequence before writing")
    cmds = cli.add_subparsers(dest="cmd", required=True)
    cmds.add_parser("doctor")
    editorial = cmds.add_parser("writing-check", help="Compare protected literals in two UTF-8 project files")
    editorial.add_argument("original")
    editorial.add_argument("revision")
    cmds.add_parser("validate")
    cmds.add_parser("dashboard")
    cmds.add_parser("metrics").add_argument("file")
    runs = cmds.add_parser("run").add_subparsers(dest="action", required=True)
    begin = runs.add_parser("start")
    begin.add_argument("flow", choices=routes)
    begin.add_argument("route")
    begin.add_argument("goal")
    begin.add_argument("--pr", action="store_true")
    begin.add_argument("--until", default="security")
    begin.add_argument("--scope-reason", choices=("complex", "ambiguous", "high-impact", "explicit"))
    begin.add_argument("--approved-through", help="Record the stop explicitly accepted in conversation")
    for action in ("pause", "archive", "cancel", "migrate", "status", "next"):
        runs.add_parser(action)
    resume = runs.add_parser("resume")
    resume.add_argument("--until")
    resume.add_argument("--approved-through", help="Reconfirm a changed stop for a scoped run")
    runs.add_parser("restore").add_argument("id")
    runs.add_parser("invalidate").add_argument("step")
    runs.add_parser("block").add_argument("reason")
    ev = cmds.add_parser("evidence")
    ev.add_argument("step")
    ev.add_argument("report")
    ev.add_argument("--expected-exit", type=int, default=1)
    ev.add_argument("--rerun", action="append", choices=("repro", "red"), default=[],
                    help="Allow a reviewed reproduction command to run again during test")
    board = cmds.add_parser("waves")
    board.add_argument("board")
    board.add_argument("--limit", type=int, default=1)
    board.add_argument("--budget", type=int, help="Remaining budget in the board's integer cost units")
    board.add_argument("--retry", action="store_true")
    dep = cmds.add_parser("release")
    dep.add_argument("action", choices=("detect", "init", "validate", "prepare", "preview", "apply", "verify", "rollback"))
    dep.add_argument("--adapter", choices=ADAPTERS, help="Deployment profile for release init")
    dep.add_argument("--confirm")
    return cli


def execute(args, command):
    p = Project(args.project)
    cmd = args.cmd
    action = getattr(args, "action", None)
    require(not command or cmd == "evidence", "Unexpected trailing command")
    if cmd == "doctor":
        return doctor(p)
    if cmd == "writing-check":
        from runtime.writing import compare
        return compare(*(p.local(name).read_text(encoding="utf-8") for name in (args.original, args.revision)))
    if cmd == "metrics":
        return cohort(read(p.local(args.file)))
    if cmd == "release" and action == "detect":
        return detect(p)
    if cmd == "waves":
        return waves(read(p.local(args.board)), args.limit, args.retry, args.budget)
    if cmd == "validate" or action in ("status", "next"):
        run = load_run(p, args.expect)
        if action == "next":
            return handoff(run)
        if cmd == "validate":
            require(all(s["status"] not in {"stale", "failed", "blocked", "running"} for s in run["steps"]),
                    "Run needs attention, inspect run status")
        return {"run": run, "next": next_step(run)}
    if action == "start":
        require(args.route in routes[args.flow], "Not a writable route. Answer investigations and reviews in chat.")
        require(not (args.scope_reason or args.approved_through) or
                (args.scope_reason and args.approved_through == args.until),
                "Wait for scope approval through the requested stop before starting")
    with p.writer():
        if cmd == "release" and action == "init":
            return init_profile(p, args.adapter)
        if action == "start":
            run = start(p, args.flow, args.route, args.goal, args.until, args.pr, scope_reason=args.scope_reason,
                        approved_through=args.approved_through)
            p.save("capabilities.json", doctor(p))
            return run
        if action == "migrate":
            return migrate(p)
        if action == "restore":
            return restore(p, args.id)
        run = load_run(p, args.expect)
        if action == "block":
            step = next_step(run)
            require(run["status"] == "active" and step, "No active step")
            step.update(status="blocked", reason=args.reason)
            persist(p, run)
            return step
        if cmd == "run":
            return control(p, action, run, getattr(args, "until", None), getattr(args, "step", None),
                           approved_through=getattr(args, "approved_through", None))
        if cmd == "evidence":
            return submit(p, run, args.step, args.report, command, args.expected_exit, args.rerun)
        if cmd == "release":
            return release(p, run, action, args.confirm)
        if cmd == "dashboard":
            from runtime.dashboard import render
            return render(p, run)


def main():
    args = sys.argv[1:]
    split = args.index("--") if "--" in args else len(args)
    try:
        result = execute(parser().parse_args(args[:split]), args[split+1:])
        print(json.dumps(result, indent=2, ensure_ascii=False))
    except (OSError, ValueError, KeyError, TypeError) as error:
        print(f"Ingenify: {error}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
