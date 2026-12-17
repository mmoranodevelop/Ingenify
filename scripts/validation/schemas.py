"""Development checks only. The shipped runtime has no third-party dependencies."""
import argparse
import json
import subprocess
from pathlib import Path

import yaml
from jsonschema import Draft202012Validator
from jsonschema.validators import validator_for

ROOT = Path(__file__).resolve().parents[2]
REMOTE = {
    "plugin.json": "https://agent-plugins.org/schemas/1.0.0/plugin.schema.json",
    ".antigravity-plugin/plugin.json": "https://antigravity.google/schemas/v1/plugin.json",
}
PACKAGES = {"plugin.json": ("grok", "openai"), ".antigravity-plugin/plugin.json": ("antigravity",)}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--official", action="store_true", help="Download public manifest schemas")
    args = parser.parse_args()
    for path in sorted((ROOT / "schemas").glob("*.json")):
        schema = json.loads(path.read_text())
        Draft202012Validator.check_schema(schema)
        if path.stem == "infrastructure":
            Draft202012Validator(schema).validate(json.loads(
                (ROOT / "templates/deployment/infrastructure.json").read_text()))
    for pattern in ("skills/*/SKILL.md", "rules/*.md", "agents/*.md"):
        for path in ROOT.glob(pattern):
            head = yaml.safe_load(path.read_text().split("---\n", 2)[1])
            if not isinstance(head, dict) or not isinstance(head.get("description"), str):
                raise ValueError(f"Invalid front matter in {path}")
    for pattern in (".github/workflows/*.yml", "templates/ci/*.yml"):
        for path in ROOT.glob(pattern):
            if not isinstance(yaml.safe_load(path.read_text()), dict):
                raise ValueError(f"Invalid workflow in {path}")
    print("Local JSON schemas and YAML passed")
    if args.official:
        for name, url in REMOTE.items():
            schema = json.loads(subprocess.check_output(
                ["curl", "-q", "-fsSL", "--proto", "=https", "--max-time", "25", url]))
            validator = validator_for(schema)
            validator.check_schema(schema)
            for directory in [ROOT / "manifests", *(ROOT / "plugins" / host for host in PACKAGES[name])]:
                validator(schema).validate(json.loads((directory / name).read_text()))
            print("Passed", url, "source and", ", ".join(PACKAGES[name]))


if __name__ == "__main__":
    main()
