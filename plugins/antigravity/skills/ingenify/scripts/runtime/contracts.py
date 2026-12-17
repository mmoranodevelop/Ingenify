"""Validation shared by the runtime, checker and release packaging."""
import json
from .flow import ROOT, require


def validate(name, value):
    schema = json.loads((ROOT / "schemas" / f"{name}.json").read_text(encoding="utf-8"))
    check(schema, value, name)


def check(schema, value, path):
    # The versioned schemas use this small, tested subset of Draft 2020-12.
    types = {"object": dict, "array": list, "string": str, "integer": int,
             "boolean": bool, "null": type(None)}
    if "type" in schema:
        kinds = schema["type"]
        require(type(value) in [types[k] for k in (kinds if isinstance(kinds, list) else [kinds])],
                f"{path}: wrong type")
    if "enum" in schema:
        require(value in schema["enum"], f"{path}: invalid value")
    if "const" in schema:
        require(value == schema["const"], f"{path}: wrong version")
    if "minimum" in schema:
        require(value >= schema["minimum"], f"{path}: below minimum")
    if isinstance(value, dict):
        for key in schema.get("required", []):
            require(key in value, f"{path}: missing {key}")
        for key, rule in schema.get("properties", {}).items():
            if key in value:
                check(rule, value[key], path + "." + key)
    if isinstance(value, list):
        require(len(value) >= schema.get("minItems", 0), f"{path}: empty list")
        if "items" in schema:
            for i, item in enumerate(value):
                check(schema["items"], item, f"{path}[{i}]")
    if isinstance(value, str):
        require(len(value.strip()) >= schema.get("minLength", 0), f"{path}: empty text")
