#!/usr/bin/env python3
"""Every JSON file under data/ may only use keys from schema/aggregates.schema.json,
must not use any banned key, must stay under the size and array caps, and must
validate against the schema when the jsonschema package is installed."""
import glob, json, os, re, subprocess, sys

ROOT = subprocess.check_output(["git", "rev-parse", "--show-toplevel"], text=True).strip()
SCHEMA = os.path.join(ROOT, "schema/aggregates.schema.json")
MAX_BYTES = 256 * 1024
MAX_ARRAY = 400
BANNED = re.compile(r"^(rounds?|events?|ticks?|frames?|x|y|z|pos|positions?|coords?|coordinates?|"
                    r"player.*|.*playerid.*|.*_id|.*Id|ids?|timestamps?|seconds?|time|killer|victim|"
                    r"health|armor|inventory|loadout.*|raw.*|series_?state|state|actions?)$", re.I)

def schema_keys(node, out):
    if isinstance(node, dict):
        for k, v in node.get("properties", {}).items():
            out.add(k)
        for v in node.values():
            schema_keys(v, out)
    elif isinstance(node, list):
        for v in node:
            schema_keys(v, out)
    return out

def walk(obj, path, allowed, bad):
    if isinstance(obj, dict):
        for k, v in obj.items():
            if k not in allowed:
                bad.append(f"{path}: key not in schema: {k}")
            if BANNED.match(k):
                bad.append(f"{path}: banned key: {k}")
            walk(v, f"{path}.{k}", allowed, bad)
    elif isinstance(obj, list):
        if len(obj) > MAX_ARRAY:
            bad.append(f"{path}: array longer than {MAX_ARRAY}")
        for i, v in enumerate(obj):
            walk(v, f"{path}[{i}]", allowed, bad)

def main():
    schema = json.load(open(SCHEMA))
    allowed = schema_keys(schema, set())
    try:
        import jsonschema
    except ImportError:
        jsonschema = None
        print("note: jsonschema not installed, key and size checks only")
    bad = []
    files = sorted(glob.glob(os.path.join(ROOT, "data/**/*.json"), recursive=True))
    for f in files:
        rel = os.path.relpath(f, ROOT)
        if os.path.getsize(f) > MAX_BYTES:
            bad.append(f"{rel}: over {MAX_BYTES} bytes")
        try:
            doc = json.load(open(f))
        except Exception as e:
            bad.append(f"{rel}: not valid JSON ({e})"); continue
        walk(doc, rel, allowed, bad)
        if jsonschema:
            for err in jsonschema.Draft202012Validator(schema).iter_errors(doc):
                bad.append(f"{rel}: schema: {err.message[:200]}")
    if bad:
        print("\n".join(bad)); sys.exit(1)
    print(f"json ok ({len(files)} files)")

main()
