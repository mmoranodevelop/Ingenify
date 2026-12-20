#!/usr/bin/env python3
"""Check source contracts independently from host packaging and scenario tests."""
import json
import re
import sys
from pathlib import Path

from runtime.flow import ROOT, check_flows, require
from runtime.storage import read

MANIFESTS = ("plugin.json", ".claude-plugin/plugin.json", ".cursor-plugin/plugin.json",
             ".antigravity-plugin/plugin.json", "gemini-extension.json")
ROUTERS = {"ingenify", "ingenify-scale"}
DIRECTORY = "skills/ingenify/references/catalog.json"
INTERNAL = 'metadata: {internal: "true"}'
SUPPORT = {"start", "memory", "explain-code", "catch-up", "setup", "model-setup", "dashboard",
           "clarify-request", "writing", "stacks", "plain-code", "design-contest", "split-work", "principles", "revise-skill"}
ROLES = {"lead", "sampler", "designer", "planner", "maker", "reviewer", "tester", "releaser", "scale"}
STACKS = "JavaScript TypeScript Angular React Next.js Rust Python Java Kotlin Flutter Electron Go Swift C# Vue Svelte PHP Ruby".split()


def metadata(path, name):
    text = path.read_text(encoding="utf-8")
    top, header, body = text.split("---\n", 2)
    require(not top and body.strip(), f"{name}: missing body or front matter")
    pairs = [line.partition(":") for line in header.splitlines() if line.strip()]
    require(all(sep and k for k, sep, _ in pairs), f"{name}: malformed front matter")
    fields = {k: v.strip() for k, _, v in pairs}
    require(len(pairs) == len(fields) and fields["name"] == name, f"Invalid name or duplicate keys: {name}")
    require(1 <= len(fields["description"].strip('"')) <= 1024, f"Invalid description: {name}")
    return body


def validate_manifest(path):
    data = read(path)
    require(data["name"] == "ingenify" and re.fullmatch(r"(?:0|[1-9][0-9]*)(?:\.(?:0|[1-9][0-9]*)){2}", data["version"]), f"Invalid identity: {path}")
    require(isinstance(data["description"], str) and data["description"].strip(), "Missing description")
    if path.name == "gemini-extension.json":
        require(data["contextFileName"] == "GEMINI.md", "Invalid Gemini entry")
        return data
    require(data["repository"] == data["homepage"] == "https://github.com/mmoranodevelop/Ingenify",
            f"Wrong repository: {path}")
    require(data["license"] == "MIT", "Unexpected license")
    if path.parent.name == ".antigravity-plugin":
        require(data["$schema"] == "https://antigravity.google/schemas/v1/plugin.json", "Antigravity schema")
        require(data["author"] and data["displayName"] == "Ingenify" and data["logo"] == "assets/logo.svg",
                "Incomplete Antigravity listing")
        require(0 < len(data["suggestedPrompts"]) <= 3 and all(p.strip() for p in data["suggestedPrompts"]),
                "Antigravity suggestedPrompts")
    elif path.parent.name == ".claude-plugin":
        require(data["icon"] == "./assets/logo.png", "Invalid Claude icon")
    elif path.parent.name == ".cursor-plugin":
        require(data["logo"] == "assets/logo.svg" and
                all(data[k] == f"./{k}/" for k in ("skills", "agents", "rules")), "Invalid Cursor paths")
    else:
        require(data["$schema"] == "https://agent-plugins.org/schemas/1.0.0/plugin.schema.json", "Agent Plugins schema")
        ui = data["extensions"]["com.openai"]["interface"]
        require(data["extensions"]["com.openai"]["onboardingSkill"] == "./skills/ingenify/SKILL.md",
                "Unknown onboarding skill")
        require(ui["displayName"] == "Ingenify" and ui["developerName"] == data["author"]["name"]
                and 0 < len(ui["longDescription"].strip()) <= 4000, "Invalid listing details")
        require(ui["privacyPolicyURL"] == data["homepage"] + "/blob/main/PRIVACY.md" and
                ui["supportURL"] == data["homepage"] + "/issues", "Invalid policy or support URL")
        require(0 < len(ui["shortDescription"]) <= 30 and ui["category"] == "Developer Tools", "Invalid OpenAI listing")
        require(0 < len(ui["defaultPrompt"]) <= 3 and all(s.strip() and len(s) <= 128 for s in ui["defaultPrompt"]), "Invalid prompts")
        require(ui["logo"] == "./assets/logo.png" and ui["composerIcon"] == "./assets/icon.png", "Invalid OpenAI assets")
        require(ui["websiteURL"] == data["homepage"], "Wrong website")
    return data


def catalog(root):
    doc = read(root / "skills/ingenify/references/flows.json")
    check_flows(doc)
    names = ROUTERS | SUPPORT | {s["skill"] for flow in doc["flows"].values() for s in flow["steps"]}
    index = read(root / DIRECTORY)
    require(isinstance(index, dict) and set(index) == names, "Incomplete skill catalog")
    for name, row in index.items():
        require(isinstance(row, dict), f"Invalid skill catalog entry: {name}")
        fields = {"needs"} if "needs" in row else {"group", "search", "example"}
        require(set(row) == fields and
                all(isinstance(s, str) and s.strip() and "\n" not in s for s in row.values()),
                f"Invalid skill catalog entry: {name}")
    require(ROUTERS <= direct_names(index), "Missing routers")
    return index


def direct_names(index):
    return {name for name, row in index.items() if "needs" not in row}


def validate_source(root):
    names = set(catalog(root))
    setup = root / "skills/setup-ingenify/SKILL.md"
    require({p.parent.name for p in (root/"skills").glob("*/SKILL.md")} == names | {"setup-ingenify"},
            "Unregistered or missing skill")
    metadata(setup, "setup-ingenify")
    require(INTERNAL not in setup.read_text(), "Setup must be discoverable")
    for name in sorted(names):
        directory = root / "skills" / name
        body = metadata(directory / "SKILL.md", name)
        require((directory / "SKILL.md").read_text(encoding="utf-8").splitlines()[1] == INTERNAL,
                f"Source procedure must stay internal: {name}")
        require((directory / "references/example.md").is_file(), f"Missing example for {name}")
        for ref in re.findall(r"`((?:templates|skills)/[a-z0-9_./-]+\.(?:md|json|py))`", body):
            require((root / ref).is_file(), f"Broken reference {name}: {ref}")
    for name in sorted(ROLES):
        body = metadata(root / "agents" / f"{name}.md", name)
        targets = re.findall(r"skills/([a-z-]+)/SKILL.md", body)
        require(targets and set(targets) <= names and len(body) < 1200, f"Invalid agent mapping: {name}")
    require(not any((root / f).exists() for f in MANIFESTS),
            "The repository root is a catalog. Keep source manifests in manifests/.")
    manifests = [validate_manifest(root / "manifests" / f) for f in MANIFESTS]
    for key in ("version", "description"):
        require(len({m[key] for m in manifests}) == 1, f"Manifest {key} mismatch")
    for doc in ("README.md", "docs/install.md", "docs/reference.md", "docs/portability.md",
                "docs/adoption.md", "docs/chat.md", "CHANGELOG.md",
                "SECURITY.md", "PRIVACY.md"):
        path = root / doc
        for ref in re.findall(r"\]\(([^):#\s]+)(?:#[^)]*)?\)", path.read_text(encoding="utf-8")):
            target = (path.parent / ref).resolve()
            require(target.is_relative_to(root) and target != root and target.exists() and
                    target.relative_to(root).parts[0] not in ("dist", "beta", ".ingenify") and
                    not target.is_relative_to(root / "docs/local"), f"Invalid public link in {doc}: {ref}")
    cards = (root/"skills/stacks/references/stacks.md").read_text()
    sections = re.split(r"^## (.+)$", cards, flags=re.M)
    blocks = dict(zip(sections[1::2], sections[2::2]))
    require(set(blocks) == set(STACKS), "Stack cards missing")
    for name, card in blocks.items():
        require(re.search(r"```\w*\n[^\n`]+[\s\S]*?```", card), f"Missing example for {name}")
    for filename in ("README.md", "LICENSE", "NOTICE", "docs/reference.md", "docs/portability.md",
                     "docs/explanation.md", "scripts/ingenify.py", "skills/ingenify/references/operations.md",
                     "templates/deployment/adapters.md", "skills/interface-design/references/ui-rules.md",
                     "skills/dashboard/assets/board.html", "assets/logo.svg", "assets/icon.png", "assets/logo.png"):
        require((root/filename).is_file(), f"Missing {filename}")


def check(root):
    try:
        validate_source(root)
    except (OSError, ValueError, TypeError, KeyError, AttributeError) as error:
        return [str(error)]
    return []


if __name__ == "__main__":
    errors = check(Path(sys.argv[1]).resolve() if len(sys.argv) > 1 else ROOT)
    if errors:
        sys.exit("\n".join(errors))
    print("Ingenify source checks passed")
