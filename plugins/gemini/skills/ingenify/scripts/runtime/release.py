"""Reviewed project commands. Detection never launches provider tools."""
import json
import os
import re
import shutil
from dataclasses import dataclass

from .contracts import validate
from .evidence import record, run_command
from .flow import ROOT, require
from .state import next_step, persist, proof
from .storage import checksum, digest, now, read


@dataclass(frozen=True)
class Adapter:
    markers: tuple
    checks: str

    def detect(self, root):
        return [name for name in self.markers if (root / name).exists()]

    def validate(self, config, project):
        validate("infrastructure", config)
        require(config["release_version"] != "replace-with-build-id", "Set an actual build id")
        cmds = config["commands"]
        if config["migrations"]:
            require(all(isinstance(cmds.get(k), list) and cmds[k] and all(type(a) is str and a for a in cmds[k])
                        for k in ("backup", "migration_status")), "Missing backup or migration check")
        require(cmds["preview"] != cmds["apply"], "Preview must be non-production")
        require(cmds["rollback"] != cmds["apply"], "Declare a distinct recovery command")
        for operation, argv in cmds.items():
            require(operation in {"apply", "rollback", "preview", "health", "version", "smoke",
                                  "backup", "migration_status"}, "Unexpected release operation")
            require(isinstance(argv, list) and argv and all(type(a) is str and a for a in argv),
                    f"Invalid {operation} command")
            tool = argv[0]
            if os.path.dirname(tool) and not os.path.isabs(tool):
                tool = str(project.local(tool))
            require(shutil.which(tool), f"{operation} command unavailable")
            if operation not in {"apply", "rollback"}:
                require(argv not in (cmds["apply"], cmds["rollback"]), "Checks cannot be release commands")
        require(all(re.fullmatch(r"[a-zA-Z_][a-zA-Z0-9_]*", key) for key in config["credentials"]),
                "Supply credential names only")
        missing = [key for key in config["credentials"] if not os.environ.get(key)]
        require(not missing, f"Missing credential names: {missing}")

    def execute(self, project, config, operation):
        command = config["commands"][operation]
        env = dict(os.environ, INGENIFY_TARGET=config["target"], INGENIFY_ARTIFACT=config["artifact"],
                   INGENIFY_VERSION=config["release_version"])
        check, output = run_command(project, command, capture=operation == "version", env=env)
        check.update(operation=operation, at=now())
        if operation == "version":
            check["matches"] = output.decode(errors="replace").strip() == config["release_version"]
        return check


ADAPTERS = {
    "existing-pipeline": Adapter((".github/workflows", ".gitlab-ci.yml", "Jenkinsfile", "azure-pipelines.yml"),
                                 "Verify pipeline ref, protected environment and final job status."),
    "container": Adapter(("Dockerfile", "compose.yaml", "compose.yml", "docker-compose.yml"),
                         "Pin image digest, registry, persistent volumes and previous image."),
    "linux-service": Adapter(("systemd", "deploy/systemd", "Procfile"),
                             "Check service account, unit, artifact path and previous release link."),
    "managed-platform": Adapter(("vercel.json", "render.yaml", "fly.toml", "netlify.toml"),
                                "Verify project, account, environment and deployment id."),
    "kubernetes": Adapter(("Chart.yaml", "kustomization.yaml", "k8s", "helm"),
                          "Verify cluster context, namespace, rollout and history."),
    "static": Adapter(("index.html", "public/index.html", "dist/index.html"),
                      "Verify output directory, origin, routes and cache policy."),
    "custom": Adapter((), "Obtain the customer's documented commands and verification surface."),
}


def detect(project):
    return {name: {"found": adapter.detect(project.root), "check": adapter.checks}
            for name, adapter in ADAPTERS.items()}


def init_profile(project, adapter):
    """Only collect local hints. Never guess a deployment target or run a command."""
    require(adapter in ADAPTERS, "Choose an adapter after inspecting release detect")
    require(not project.state("infrastructure.json").exists(), "Profile already exists, review it in place")
    data = read(ROOT / "templates/deployment/infrastructure.json")
    markers = detect(project)
    modes = {"container": "image", "static": "static assets", "linux-service": "native"}
    runtimes = {"package.json": "Node.js", "pyproject.toml": "Python", "go.mod": "Go", "pom.xml": "Java",
                "Gemfile": "Ruby", "composer.json": "PHP", "Cargo.toml": "Rust"}
    found = [lang for name, lang in runtimes.items() if (project.root / name).is_file()]
    data.update(adapter=adapter, target="", environment="", hosting="", packaging=modes.get(adapter, ""),
                artifact="", release_version="", runtime=", ".join(found),
                services=[], pipeline=", ".join(markers["existing-pipeline"]["found"]),
                build="", tests="", monitoring="", recovery="", migrations=None,
                markers=markers[adapter]["found"], commands={key: [] for key in data["commands"]})
    project.save("infrastructure.json", data)
    return {"draft": ".ingenify/infrastructure.json", "profile": data, "check": ADAPTERS[adapter].checks}


def doctor(project):
    tools = ("git", "gh", "python3", "docker", "kubectl", "helm", "systemctl", "node",
             "claude", "codex", "grok", "agy", "gemini", "cursor")
    return {"version": 1, "tools": {name: bool(shutil.which(name)) for name in tools},
            "writable": os.access(project.root, os.W_OK), "adapters": detect(project),
            "unknown_until_confirmed": ["network", "subagents", "credentials", "remote access", "deployment"]}


def candidate(project, run):
    cfg = project.load("infrastructure.json")
    require(cfg.get("adapter") in ADAPTERS, "Unknown deployment adapter")
    adapter = ADAPTERS[cfg["adapter"]]
    adapter.validate(cfg, project)
    if run["flow"] == "new-project":
        for step in run["steps"]:
            if step["id"] in {"idea", "experiment"} and step["status"] == "passed":
                decision = proof(project, run, step["id"])["report"]
                if decision.get("demand_status") == "pilot_only":
                    require(cfg.get("environment") == "staging" and cfg["target"] == "local-staging"
                            and cfg["hosting"] == "local", "A pilot is limited to local staging")
    artifact = project.local(cfg["artifact"])
    require(artifact.is_file() and artifact.stat().st_size, "Supply the built artifact or immutable image digest file")
    approved_inputs = {step["id"]: step["digest"] for step in run["steps"]
                       if step["status"] == "passed" and step["id"] not in ("deploy", "launch", "improve")}
    spec = {"revision": run["revision"], "run": run["id"], "target": cfg["target"], "proofs": approved_inputs,
            "attempt": run.get("release_attempt", 1),
            "release_version": cfg["release_version"], "environment": cfg["environment"],
            "artifact_sha256": checksum(artifact), "config_sha256": checksum(project.state("infrastructure.json"))}
    return cfg, adapter, dict(spec, id=digest(json.dumps(spec, sort_keys=True).encode()))


def save_release(project, run):
    rel = run["release"]
    project.save(f"releases/{rel['id']}.json", rel)
    persist(project, run)


def release(project, run, action, confirm=None):
    step = next_step(run)
    require(run["status"] == "active" and step and step["id"] == "deploy", "Complete all prior gates first")
    config, adapter, spec = candidate(project, run)
    if action == "validate":
        return spec
    rel = run.get("release", {})
    if action == "prepare":
        if rel.get("id") != spec["id"] or rel.get("invalidated"):
            require(rel.get("status") not in {"applying", "rolling_back", "deployed_unverified",
                                              "verification_failed", "apply_failed", "rollback_failed"},
                    "Reconcile the previous deployment before preparing a replacement")
            rel = dict(spec, status="prepared", checks=[], created=now())
            run["release"] = rel
            save_release(project, run)
        return dict(rel, commands=config["commands"], checklist=adapter.checks,
                    migrations=config["migrations"], profile=config)
    require(rel.get("id") == spec["id"] and not rel.get("invalidated"),
            "Target, configuration, artifact or revision changed. Prepare again")
    require(confirm == spec["id"], "Review the plan and supply its exact --confirm id")
    allowed = {
        "preview": {"prepared", "preview_failed", "ready"},
        "apply": {"ready"},
        "verify": {"deployed_unverified", "verification_failed"},
        "rollback": {"deployed_unverified", "verification_failed", "apply_failed", "applying"},
    }
    require(action in allowed and rel["status"] in allowed[action], f"Cannot {action} from {rel['status']}")
    operations = {
        "preview": ["preview"],
        "apply": (["backup"] if config["migrations"] else []) + ["apply"],
        "verify": ["health", "version", "smoke"] + (["migration_status"] if config["migrations"] else []),
        "rollback": ["rollback"],
    }
    if action in ("apply", "rollback"):
        if action == "apply":
            require(rel["checks"] and rel["checks"][-1]["operation"] == "preview"
                    and rel["checks"][-1]["exit"] == 0, "No successful preview")
        rel["status"] = "applying" if action == "apply" else "rolling_back"
        rel.setdefault("approvals", []).append({"operation": action, "id": confirm, "at": now()})
        step.update(status="running")
        save_release(project, run)
    op = None
    try:
        if action == "verify":
            require(any(a["operation"] == "apply" and a["id"] == spec["id"] for a in rel.get("approvals", []))
                    and any(c["operation"] == "apply" and c["exit"] == 0 for c in rel["checks"]),
                    "Missing successful apply receipt")
        for op in operations[action]:
            require(project.revision() == spec["revision"] and candidate(project, run)[2] == spec,
                    "Release inputs changed during execution")
            result = adapter.execute(project, config, op)
            rel["checks"].append(result)
            require(result["exit"] == 0 and result.get("matches", True), f"{op} check failed")
        require(project.revision() == spec["revision"] and candidate(project, run)[2] == spec,
                "Release inputs changed during execution")
    except (ValueError, OSError) as exc:
        rel["status"] = {"preview": "preview_failed", "apply": "apply_failed",
                         "verify": "verification_failed", "rollback": "rollback_failed"}[action]
        if action == "verify" and (op == "health" or "unavailable" in str(exc)):
            rel["status"] = "deployed_unverified"
        step.update(status="failed", reason=str(exc))
        save_release(project, run)
        raise
    verified = "staging_verified" if config.get("environment") == "staging" else "live_verified"
    rel["status"] = {"preview": "ready", "apply": "deployed_unverified", "verify": verified,
                     "rollback": "rolled_back"}[action]
    step.update(status="blocked", reason=rel["status"])
    if action == "verify":
        inputs = {config["artifact"]: spec["artifact_sha256"], ".ingenify/infrastructure.json": spec["config_sha256"]}
        record(project, run, step, {"summary": verified, "release_id": spec["id"]}, rel["checks"], inputs)
    save_release(project, run)
    return rel
