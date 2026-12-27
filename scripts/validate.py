#!/usr/bin/env python3
"""Check data/toponyms.json against the schema, plus the rules a schema cannot express.

Usage: python scripts/validate.py [FILE]
Exits with 1 and lists the problems if anything is wrong.
"""
import json
import sys
from pathlib import Path

from jsonschema import Draft202012Validator

ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / "data" / "toponyms.json"
SCHEMA = ROOT / "schema" / "toponyms.schema.json"


def load(path):
    """Read strict JSON: repeated keys and NaN/Infinity are errors."""

    def unique(pairs):
        keys = [k for k, _ in pairs]
        if len(keys) != len(set(keys)):
            raise ValueError(f"repeated key among {sorted(keys)}")
        return dict(pairs)

    def constant(name):
        raise ValueError(f"{name} is not valid JSON")

    text = Path(path).read_text(encoding="utf-8")
    return json.loads(text, object_pairs_hook=unique, parse_constant=constant)


def schema_errors(data, schema=None):
    schema = schema or load(SCHEMA)
    Draft202012Validator.check_schema(schema)
    return [f"{e.json_path}: {e.message[:300]}" for e in Draft202012Validator(schema).iter_errors(data)]


def box_errors(where, item):
    box, point = item.get("box"), item.get("coordinates")
    if not box:
        return []
    out = []
    if not (box["west"] < box["east"] and box["south"] < box["north"]):
        out.append(f"{where}: the box is empty or upside down")
    if not (box["west"] <= point["lon"] <= box["east"] and box["south"] <= point["lat"] <= box["north"]):
        out.append(f"{where}: the point is outside its box")
    return out


def rule_errors(data):
    """Rules across fields and places. Expects data that already fits the schema."""
    out, meta, places = [], data["metadata"], data["places"]
    names = {p["id"]: p["toponym"] for p in places}
    claims = [c for p in places for c in p["claims"]]
    if len(names) != len(places):
        out.append("place ids are not unique")
    if len({c["id"] for c in claims}) != len(claims):
        out.append("claim ids are not unique")
    if meta["places"] != len(places) or meta["claims"] != len(claims):
        out.append("metadata counts do not match the data")

    for p in places:
        pid, own = p["id"], [c["id"] for c in p["claims"]]
        out += box_errors(pid, p)
        for sub in p["location"].get("places", []):
            out += box_errors(f"{pid} / {sub['name']}", sub)
        if (p["box"] is None) != (p["location"]["box_basis"] is None):
            out.append(f"{pid}: box and box_basis must be given together")
        if set(p["origin_categories"]) != {c["origin_category"] for c in p["claims"]}:
            out.append(f"{pid}: origin_categories differ from its claims")
        if set(p["origin_languages"]) != {x for c in p["claims"] for x in c["origin_languages"]}:
            out.append(f"{pid}: origin_languages differ from its claims")
        if (p["agreement"] == "single_claim") != (len(own) == 1):
            out.append(f"{pid}: agreement does not fit the number of claims")
        grouped = [i for g in p["explanation_groups"] for i in g["claim_ids"]]
        if len(own) > 1 and sorted(grouped) != sorted(own):
            out.append(f"{pid}: explanation_groups must hold every claim exactly once")
        for m in p["possible_matches"]:
            if m["id"] == pid or names.get(m["id"]) != m["toponym"]:
                out.append(f"{pid}: possible match {m['id']} is wrong")
        for c in p["claims"]:
            if c["root"] and not set(c["root"]["languages"]) <= set(c["origin_languages"]):
                out.append(f"{c['id']}: root languages missing from origin_languages")
            henry = c["source"]["dataset"] == "henry"
            if henry != ("book" in c["source"]) or henry != ("passage_fr" in c["verification"]):
                out.append(f"{c['id']}: book details belong to Abbé Henry claims only")
    return out


def vocabulary_errors(data, schema=None):
    """The lists published in the metadata and the ones in the schema must be the same."""
    defs, voc = (schema or load(SCHEMA))["$defs"], data["metadata"]["vocabularies"]
    pairs = {
        "types": (voc["types"], defs["type"]["enum"]),
        "subtypes": ([s for v in voc["types"].values() for s in v], defs["subtype"]["enum"]),
        "origin_categories": (voc["origin_categories"], defs["category"]["enum"]),
        "languages": (voc["languages"], defs["language"]["enum"]),
    }
    return [f"{k}: metadata and schema lists differ" for k, (a, b) in pairs.items() if sorted(a) != sorted(b)]


def validate(data):
    return schema_errors(data) or rule_errors(data) + vocabulary_errors(data)


def main():
    path = sys.argv[1] if len(sys.argv) > 1 else DATA
    try:
        data = load(path)
    except ValueError as e:
        sys.exit(f"Not valid JSON: {e}")
    errors = validate(data)
    for e in errors[:50]:
        print("ERROR", e)
    if errors:
        sys.exit(f"{len(errors)} problem(s) found")
    print(f"OK: {len(data['places'])} places, {data['metadata']['claims']} explanations")


if __name__ == "__main__":
    main()
