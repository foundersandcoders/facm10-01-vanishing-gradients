"""Scores result files produced by run_baseline.py and prints one comparison table.

    python score.py                      scores every file in results/
    python score.py results/a.jsonl ...  scores the files named
    python score.py --details            also lists every difference found, case by case

Three readings of correctness are reported.
    strict   names must equal the reference name or one of its listed aliases
    lenient  close names are also accepted (for example Employee for EmployeeName)
    structure  names are ignored: same entities by field types and required flags, same associations
"""
import argparse
import json
import statistics
from pathlib import Path

import k2spec


def score_file(path, cases, schema):
    rows = [json.loads(line) for line in Path(path).read_text(encoding="utf-8").splitlines() if line.strip()]
    scored = []
    for row in rows:
        case = cases[row["case_id"]]
        rec = dict(row, json_valid=False, schema_valid=False, consistent=False, strict=None, lenient=None,
                   structure=False, problems=[])
        if row.get("error"):
            rec["problems"].append(row["error"])
        else:
            spec, err = k2spec.parse_output(row.get("raw"))
            if err:
                rec["problems"].append(err)
            else:
                rec["json_valid"] = True
                errs = k2spec.schema_errors(spec, schema)
                if errs:
                    rec["problems"].extend(errs[:5])
                else:
                    rec["schema_valid"] = True
                    cons = k2spec.consistency_errors(spec)
                    rec["consistent"] = not cons
                    rec["problems"].extend(cons)
                    rec["strict"] = k2spec.score_spec(spec, case, lenient=False)
                    rec["lenient"] = k2spec.score_spec(spec, case, lenient=True)
                    rec["structure"] = rec["consistent"] and k2spec.structure_matches(spec, case["reference"])
        scored.append(rec)
    return scored


def summarise(scored, cases):
    n = len(scored)
    if n == 0:
        return None
    out = {"n": n,
           "json_valid": sum(r["json_valid"] for r in scored) / n,
           "schema_valid": sum(r["schema_valid"] for r in scored) / n,
           "consistent": sum(r["consistent"] for r in scored) / n,
           "structure_correct": sum(r["structure"] for r in scored) / n}
    for mode in ("strict", "lenient"):
        tot = dict.fromkeys(["entity_tp", "entity_fp", "entity_fn", "field_tp", "field_fp", "field_fn", "type_ok",
                             "required_ok", "assoc_tp", "assoc_fp", "assoc_fn"], 0)
        correct = 0
        for r in scored:
            s = r[mode]
            if s is None:  # unusable output: every reference item counts as missed
                ref = cases[r["case_id"]]["reference"]
                tot["entity_fn"] += len(ref["entities"])
                tot["field_fn"] += sum(len(e["fields"]) for e in ref["entities"])
                tot["assoc_fn"] += len(ref["associations"])
                continue
            for k in tot:
                tot[k] += s[k]
            correct += int(s["correct"] and r["consistent"])
        out[mode] = {
            "spec_correct": correct / n,
            "entity_f1": k2spec.f1(tot["entity_tp"], tot["entity_fp"], tot["entity_fn"]),
            "field_f1": k2spec.f1(tot["field_tp"], tot["field_fp"], tot["field_fn"]),
            "type_accuracy": tot["type_ok"] / tot["field_tp"] if tot["field_tp"] else 0.0,
            "required_accuracy": tot["required_ok"] / tot["field_tp"] if tot["field_tp"] else 0.0,
            "assoc_f1": k2spec.f1(tot["assoc_tp"], tot["assoc_fp"], tot["assoc_fn"])
            if (tot["assoc_tp"] + tot["assoc_fp"] + tot["assoc_fn"]) else 1.0,
        }
    lat = [r["latency_s"] for r in scored if r.get("latency_s")]
    tps = [r["completion_tokens"] / r["latency_s"] for r in scored
           if r.get("latency_s") and r.get("completion_tokens")]
    out["latency_median_s"] = statistics.median(lat) if lat else None
    out["latency_max_s"] = max(lat) if lat else None
    out["tokens_per_s"] = statistics.median(tps) if tps else None
    return out


def pct(x):
    return "n/a" if x is None else f"{100 * x:.0f}%"


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("files", nargs="*")
    ap.add_argument("--details", action="store_true")
    ap.add_argument("--json", help="also write the summaries to this file")
    args = ap.parse_args()

    cases = {c["id"]: c for c in k2spec.load_cases()}
    schema = k2spec.load_schema()
    files = [Path(f) for f in args.files] or sorted((k2spec.ROOT / "results").glob("*.jsonl"))
    if not files:
        raise SystemExit("no result files found. Run run_baseline.py first.")

    summaries = {}
    header = ("| Run | Lang | N | Correct (strict) | Correct (lenient) | Correct (structure) | Field F1 | Type acc. | "
              "Required acc. | Schema valid | Median s | Tokens/s |")
    print(header)
    print("|" + "---|" * 12)
    for path in files:
        scored = score_file(path, cases, schema)
        for lang in ("all", "en", "fr"):
            subset = [r for r in scored if lang == "all" or r["lang"] == lang]
            s = summarise(subset, cases)
            if not s:
                continue
            summaries[f"{path.stem}|{lang}"] = s
            lat = "n/a" if s["latency_median_s"] is None else f"{s['latency_median_s']:.0f}"
            tps = "n/a" if s["tokens_per_s"] is None else f"{s['tokens_per_s']:.1f}"
            print(f"| {path.stem} | {lang} | {s['n']} | {pct(s['strict']['spec_correct'])} | "
                  f"{pct(s['lenient']['spec_correct'])} | {pct(s['structure_correct'])} | "
                  f"{s['lenient']['field_f1']:.2f} | "
                  f"{pct(s['lenient']['type_accuracy'])} | {pct(s['lenient']['required_accuracy'])} | "
                  f"{pct(s['schema_valid'])} | {lat} | {tps} |")
        if args.details:
            print()
            for r in scored:
                notes = list(r["problems"]) + (r["lenient"]["notes"] if r["lenient"] else [])
                mark = "ok  " if (r["lenient"] and r["lenient"]["correct"] and r["consistent"]) else "FAIL"
                print(f"  {mark} {r['case_id']:<20} {r['lang']}  " + "; ".join(notes))
            print()
    if args.json:
        Path(args.json).write_text(json.dumps(summaries, indent=2), encoding="utf-8")


if __name__ == "__main__":
    main()
