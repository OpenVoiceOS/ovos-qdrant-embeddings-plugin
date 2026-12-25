#!/usr/bin/env python3
"""Compare the tables and examples in README.md and docs/ with the source files.

Standard library only. The package is read as text and never imported.
"""
import ast
import json
import re
import sys
import tomllib
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
PAGES = ["README.md", "docs/index.md", "docs/configuration.md", "docs/usage.md"]

errors = []
tree = ast.parse((ROOT / "ovos_qdrant_embeddings" / "__init__.py").read_text(encoding="utf-8"))
cls = next(n for n in tree.body if isinstance(n, ast.ClassDef) and n.name == "QdrantEmbeddingsDB")
methods = {n.name: n for n in cls.body if isinstance(n, ast.FunctionDef)}
project = tomllib.loads((ROOT / "pyproject.toml").read_text(encoding="utf-8"))["project"]
entry_point = next(iter(project["entry-points"]["opm.embeddings"]))


def config_keys():
    """Each key that __init__ reads, with its default as the pages write it."""
    keys, required = {}, set()
    for node in ast.walk(methods["__init__"]):
        if isinstance(node, ast.Call) and ast.unparse(node.func) == "self.config.get":
            keys[node.args[0].value] = str(node.args[1].value) if len(node.args) > 1 else "none"
        elif isinstance(node, ast.Subscript) and ast.unparse(node.value) == "self.config":
            keys.setdefault(node.slice.value, "none")
        elif isinstance(node, ast.If) and any(isinstance(n, ast.Raise) for n in node.body):
            match = re.fullmatch(r"self\.(\w+) is None", ast.unparse(node.test))
            if match:
                required.add(match[1])
    return keys | {key: "required" for key in required}


def metrics():
    found = {}
    for node in ast.walk(methods["_map_distance_metric"]):
        if isinstance(node, ast.If):
            found[node.test.comparators[0].value] = ast.unparse(node.body[0].value)
    return found


def params(name):
    args = methods[name].args
    return [a.arg for a in args.args[1:]]


def signature(name):
    args = methods[name].args
    names = params(name)
    defaults = [None] * (len(names) - len(args.defaults)) + [ast.unparse(d) for d in args.defaults]
    return f"{name}({', '.join(n if d is None else f'{n}={d}' for n, d in zip(names, defaults))})"


def error_behaviour(name):
    swallows = any(
        isinstance(node, ast.Try)
        and not any(isinstance(n, ast.Raise) for h in node.handlers for n in ast.walk(h))
        for node in ast.walk(methods[name])
    )
    return "prints it" if swallows else "raises"


def tables(text):
    """Yield (header cells, rows) for each markdown table."""
    block = []
    for line in text.splitlines() + [""]:
        if line.startswith("|"):
            block.append([c.strip().strip("`") for c in line.strip().strip("|").split("|")])
        elif block:
            yield block[0], block[2:]
            block = []


def compare(label, page_value, source_value):
    print(f"compared {label}: {len(source_value)} entries")
    if page_value != source_value:
        errors.append(f"{label}: page {page_value} != source {source_value}")


def check_python(page, code):
    for node in ast.walk(ast.parse(code)):
        if isinstance(node, ast.ImportFrom) and node.module == "ovos_qdrant_embeddings":
            errors.extend(f"{page}: unknown import {a.name}" for a in node.names if a.name != cls.name)
        if not isinstance(node, ast.Call):
            continue
        func = ast.unparse(node.func)
        if func == cls.name:
            for kw in node.keywords:
                check_config(page, ast.literal_eval(kw.value))
        elif func.startswith("db."):
            name = func[3:]
            if name not in methods or name.startswith("_"):
                errors.append(f"{page}: unknown method {name}")
                continue
            accepted = params(name)
            if len(node.args) > len(accepted):
                errors.append(f"{page}: too many arguments for {name}")
            errors.extend(f"{page}: {name} has no argument {k.arg}" for k in node.keywords if k.arg not in accepted)


def check_config(page, config):
    errors.extend(f"{page}: unknown configuration key {k}" for k in config if k not in config_keys())
    if "vector_size" not in config:
        errors.append(f"{page}: configuration without vector_size")
    if config.get("distance_metric", "cosine") not in metrics():
        errors.append(f"{page}: unknown distance_metric {config['distance_metric']}")


def check_json(page, value):
    if not isinstance(value, dict):
        return
    if "embeddings_db_plugin" in value:
        if value["embeddings_db_plugin"] != entry_point:
            errors.append(f"{page}: embeddings_db_plugin is not {entry_point}")
        check_config(page, value["embeddings_db_config"])
    for child in value.values():
        check_json(page, child)


seen = set()
for page in PAGES:
    text = (ROOT / page).read_text(encoding="utf-8")
    for header, rows in tables(text):
        if header[0] == "Key":
            column = header.index("Default")
            compare(f"{page} configuration keys", {r[0]: r[column].strip("`") for r in rows}, config_keys())
            seen.add((page, "keys"))
        elif header == ["Value", "Qdrant distance"]:
            compare(f"{page} distance metrics", {r[0]: r[1] for r in rows}, metrics())
            seen.add((page, "metrics"))
        elif header[0] == "distance_metric":
            compare(f"{page} score table metrics", sorted(r[0] for r in rows), sorted(metrics()))
            seen.add((page, "scores"))
        elif header[0] == "Method":
            public = [n for n in methods if not n.startswith("_")]
            compare(f"{page} methods", {r[0]: r[1] for r in rows},
                    {signature(n): error_behaviour(n) for n in public})
            seen.add((page, "methods"))
    blocks = re.findall(r"^```(\w+)\n(.*?)^```", text, re.S | re.M)
    for language, code in blocks:
        if language == "python":
            check_python(page, code)
        elif language == "json":
            check_json(page, json.loads(code))
        elif language == "bash" and "uv pip install" in code and project["name"] not in code:
            errors.append(f"{page}: install command without {project['name']}")
    print(f"checked {page}: {len(blocks)} code blocks")

expected = {("README.md", "keys"), ("docs/configuration.md", "keys"), ("docs/configuration.md", "metrics"),
            ("docs/usage.md", "scores"), ("docs/usage.md", "methods")}
errors.extend(f"missing table: {page} {kind}" for page, kind in sorted(expected - seen))

for error in errors:
    print("FAIL", error)
print(f"pages: {len(PAGES)}, differences: {len(errors)}")
sys.exit(1 if errors else 0)
