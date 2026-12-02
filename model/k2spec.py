"""Shared helpers for the K2 Generator baseline evaluation.

Standard library only, so the kit runs on any machine with Python 3.9 or later.
"""
import json
import os
import re
from difflib import SequenceMatcher
from pathlib import Path

ROOT = Path(__file__).parent
SCHEMA_PATH = ROOT / "schema" / "datamodel.schema.json"
CONVENTIONS_PATH = ROOT / "schema" / "conventions.md"
CASES_PATH = Path(os.environ.get("K2GEN_CASES", ROOT / "data" / "cases.jsonl"))


def load_schema():
    return json.loads(SCHEMA_PATH.read_text(encoding="utf-8"))


def load_conventions():
    return CONVENTIONS_PATH.read_text(encoding="utf-8").strip()


def load_cases():
    with CASES_PATH.open(encoding="utf-8") as fh:
        return [json.loads(line) for line in fh if line.strip()]


# ------------------------------------------------------------ schema check

_TYPES = {"object": dict, "array": list, "string": str, "boolean": bool}


def schema_errors(value, schema, path="$"):
    """Validates the subset of JSON Schema used by datamodel.schema.json. Returns a list of messages."""
    errs = []
    t = schema.get("type")
    if t:
        py = _TYPES[t]
        if not isinstance(value, py) or (t != "boolean" and isinstance(value, bool)):
            return [f"{path}: expected {t}"]
    if "enum" in schema and value not in schema["enum"]:
        errs.append(f"{path}: {value!r} is not one of {schema['enum']}")
    if isinstance(value, str):
        if "pattern" in schema and not re.search(schema["pattern"], value):
            errs.append(f"{path}: {value!r} does not match {schema['pattern']}")
        if len(value) < schema.get("minLength", 0):
            errs.append(f"{path}: too short")
        if len(value) > schema.get("maxLength", 10 ** 9):
            errs.append(f"{path}: too long")
    if isinstance(value, dict):
        props = schema.get("properties", {})
        for key in schema.get("required", []):
            if key not in value:
                errs.append(f"{path}: missing key {key!r}")
        for key, sub in value.items():
            if key in props:
                errs.extend(schema_errors(sub, props[key], f"{path}.{key}"))
            elif schema.get("additionalProperties") is False:
                errs.append(f"{path}: unexpected key {key!r}")
    if isinstance(value, list):
        if len(value) < schema.get("minItems", 0):
            errs.append(f"{path}: fewer than {schema['minItems']} items")
        if len(value) > schema.get("maxItems", 10 ** 9):
            errs.append(f"{path}: more than {schema['maxItems']} items")
        if "items" in schema:
            for i, item in enumerate(value):
                errs.extend(schema_errors(item, schema["items"], f"{path}[{i}]"))
    return errs


def consistency_errors(spec):
    """Checks a schema-valid spec for the rules a compiler needs before it can create anything."""
    errs = []
    names = [e["name"] for e in spec["entities"]]
    if len(set(n.lower() for n in names)) != len(names):
        errs.append("duplicate entity name")
    by_name = {e["name"]: e for e in spec["entities"]}
    for e in spec["entities"]:
        fnames = [f["name"] for f in e["fields"]]
        if len(set(n.lower() for n in fnames)) != len(fnames):
            errs.append(f"{e['name']}: duplicate field name")
        keys = [f for f in e["fields"] if f["type"] == "autoKey"]
        if len(keys) != 1 or keys[0]["name"] != e["key"]:
            errs.append(f"{e['name']}: must have exactly one autoKey field named {e['key']}")
    pairs = set()
    for a in spec["associations"]:
        p, c = a["parent"], a["child"]
        if p not in by_name or c not in by_name:
            errs.append(f"association {p} to {c}: unknown entity")
            continue
        if p == c:
            errs.append(f"association {p} to {c}: an entity cannot be its own parent")
        if (p, c) in pairs:
            errs.append(f"association {p} to {c}: listed twice")
        pairs.add((p, c))
        fk = [f for f in by_name[c]["fields"] if f["name"] == p + "Id"]
        if not fk or fk[0]["type"] != "number":
            errs.append(f"{c}: missing number field {p}Id for its parent")
    return errs


def parse_output(raw):
    """Returns (spec or None, error). Accepts a JSON object, optionally wrapped in a code fence."""
    if raw is None:
        return None, "no output"
    text = raw.strip()
    fence = re.match(r"^```(?:json)?\s*(.*?)\s*```$", text, re.S)
    if fence:
        text = fence.group(1)
    try:
        obj = json.loads(text)
    except Exception as exc:  # noqa: BLE001
        return None, f"invalid JSON: {exc}"
    if not isinstance(obj, dict):
        return None, "JSON is not an object"
    return obj, None


# ----------------------------------------------------------------- scoring

def norm(name):
    return re.sub(r"[^a-z0-9]", "", str(name).lower())


def _fuzzy(a, b):
    if a == b:
        return 1.0
    if min(len(a), len(b)) >= 4 and (a in b or b in a):
        return 0.9
    return SequenceMatcher(None, a, b).ratio()


def _match(ref_items, pred_names, lenient, threshold):
    """ref_items: list of (ref_name, accepted_normalised_names). Returns {ref_name: pred_name}."""
    mapping, used = {}, set()
    for ref_name, accepted in ref_items:
        for p in pred_names:
            if p not in used and norm(p) in accepted:
                mapping[ref_name] = p
                used.add(p)
                break
    if lenient:
        scored = []
        for ref_name, accepted in ref_items:
            if ref_name in mapping:
                continue
            for p in pred_names:
                if p in used:
                    continue
                s = max(_fuzzy(norm(p), a) for a in accepted)
                if s >= threshold:
                    scored.append((s, ref_name, p))
        for s, ref_name, p in sorted(scored, reverse=True):
            if ref_name not in mapping and p not in used:
                mapping[ref_name] = p
                used.add(p)
    return mapping


def _match_by_fields(emap, ref_entities, pred_entities, aliases):
    """Lenient reading only: pairs entities whose names differ when at least half of their fields agree."""
    used, scored = set(emap.values()), []
    for rname, rent in ref_entities.items():
        if rname in emap:
            continue
        accepted = [{norm(f["name"])} | {norm(a) for a in aliases.get(f"{rname}.{f['name']}", [])}
                    for f in rent["fields"] if f["type"] != "autoKey"]
        for pname, pent in pred_entities.items():
            if pname in used:
                continue
            pnames = {norm(f["name"]) for f in pent["fields"]}
            hits = sum(1 for acc in accepted if acc & pnames)
            if accepted and hits / len(accepted) >= 0.5:
                scored.append((hits / len(accepted), rname, pname))
    for _, rname, pname in sorted(scored, reverse=True):
        if rname not in emap and pname not in used:
            emap[rname] = pname
            used.add(pname)
    return emap


def score_spec(pred, case, lenient=False):
    """Compares a predicted spec with the reference. pred must be schema-valid."""
    ref, aliases = case["reference"], case.get("aliases", {})
    ref_entities = {e["name"]: e for e in ref["entities"]}
    pred_entities = {e["name"]: e for e in pred["entities"]}
    parent_of = {a["child"]: a["parent"] for a in ref["associations"]}

    ent_items = [(n, {norm(n)} | {norm(a) for a in aliases.get(n, [])}) for n in ref_entities]
    emap = _match(ent_items, list(pred_entities), lenient, 0.75)
    if lenient:
        emap = _match_by_fields(emap, ref_entities, pred_entities, aliases)

    out = dict(entity_tp=len(emap), entity_fn=len(ref_entities) - len(emap),
               entity_fp=len(pred_entities) - len(emap),
               field_tp=0, field_fn=0, field_fp=0, type_ok=0, required_ok=0,
               assoc_tp=0, assoc_fn=0, assoc_fp=0, cardinality_ok=0, notes=[])

    for rname, rent in ref_entities.items():
        if rname not in emap:
            out["field_fn"] += len(rent["fields"])
            out["notes"].append(f"missing entity {rname}")
            continue
        pent = pred_entities[emap[rname]]
        items = []
        for f in rent["fields"]:
            accepted = {norm(f["name"])} | {norm(a) for a in aliases.get(f"{rname}.{f['name']}", [])}
            parent = parent_of.get(rname)
            if parent and f["name"] == parent + "Id":
                accepted |= {norm(a) + "id" for a in aliases.get(parent, [])}
                if parent in emap:
                    accepted.add(norm(emap[parent]) + "id")
            items.append((f["name"], accepted))
        pfields = {f["name"]: f for f in pent["fields"]}
        fmap = _match(items, list(pfields), lenient, 0.8)
        out["field_tp"] += len(fmap)
        out["field_fn"] += len(rent["fields"]) - len(fmap)
        out["field_fp"] += len(pfields) - len(fmap)
        for f in rent["fields"]:
            if f["name"] not in fmap:
                out["notes"].append(f"missing field {rname}.{f['name']}")
                continue
            pf = pfields[fmap[f["name"]]]
            if pf["type"] == f["type"]:
                out["type_ok"] += 1
            else:
                out["notes"].append(f"type {rname}.{f['name']}: {pf['type']} instead of {f['type']}")
            if pf["required"] == f["required"]:
                out["required_ok"] += 1
            else:
                out["notes"].append(f"required {rname}.{f['name']}: {pf['required']} instead of {f['required']}")
        for extra in set(pfields) - set(fmap.values()):
            out["notes"].append(f"extra field {emap[rname]}.{extra}")

    for extra in set(pred_entities) - set(emap.values()):
        out["field_fp"] += len(pred_entities[extra]["fields"])
        out["notes"].append(f"extra entity {extra}")

    back = {v: k for k, v in emap.items()}
    ref_pairs = {(a["parent"], a["child"]): a["cardinality"] for a in ref["associations"]}
    seen = set()
    for a in pred["associations"]:
        pair = (back.get(a["parent"]), back.get(a["child"]))
        if pair in ref_pairs and pair not in seen:
            seen.add(pair)
            out["assoc_tp"] += 1
            out["cardinality_ok"] += int(a["cardinality"] == ref_pairs[pair])
        else:
            out["assoc_fp"] += 1
            out["notes"].append(f"extra association {a['parent']} to {a['child']}")
    out["assoc_fn"] = len(ref_pairs) - len(seen)
    for pair in set(ref_pairs) - seen:
        out["notes"].append(f"missing association {pair[0]} to {pair[1]}")

    out["correct"] = (
        out["entity_fn"] == 0 and out["entity_fp"] == 0
        and out["field_fn"] == 0 and out["field_fp"] == 0
        and out["type_ok"] == out["field_tp"] and out["required_ok"] == out["field_tp"]
        and out["assoc_fn"] == 0 and out["assoc_fp"] == 0 and out["cardinality_ok"] == out["assoc_tp"]
    )
    return out


def f1(tp, fp, fn):
    return 0.0 if tp == 0 else 2 * tp / (2 * tp + fp + fn)


def structure_matches(pred, ref):
    """Name-blind reading: same entities by field types and required flags, same number and kind of associations."""
    def shape(spec):
        ents = sorted(tuple(sorted((f["type"], f["required"]) for f in e["fields"])) for e in spec["entities"])
        return ents, sorted(a["cardinality"] for a in spec["associations"])
    return shape(pred) == shape(ref)
