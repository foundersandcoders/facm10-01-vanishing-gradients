"""Runs one model over the test cases and writes its raw outputs.

The model is reached through an OpenAI-compatible chat endpoint, which both
llama.cpp (llama-server) and Ollama provide. Nothing leaves the machine when
the endpoint is local.

Examples
    python run_baseline.py --model ministral-3:8b --base-url http://localhost:11434/v1
    python run_baseline.py --model qwen3.5:9b --shots 0 --tag zero-shot
    python run_baseline.py --mock noisy --model mock          (no model needed, tests the pipeline)
"""
import argparse
import json
import math
import re
import time
import urllib.error
import urllib.request
from collections import Counter
from pathlib import Path

import k2spec


def tokens(text):
    return re.findall(r"[a-zà-ÿ0-9]+", text.lower())


class Retriever:
    """TF-IDF cosine over the example descriptions. Small on purpose: twenty documents."""

    def __init__(self, examples, lang):
        self.examples, self.key = examples, f"description_{lang}"
        docs = [Counter(tokens(e[self.key])) for e in examples]
        df = Counter(t for d in docs for t in d)
        self.idf = {t: math.log((1 + len(docs)) / (1 + n)) + 1 for t, n in df.items()}
        self.vecs = [self._vec(d) for d in docs]

    def _vec(self, counts):
        v = {t: c * self.idf.get(t, 1.0) for t, c in counts.items()}
        n = math.sqrt(sum(x * x for x in v.values())) or 1.0
        return {t: x / n for t, x in v.items()}

    def top(self, text, k, exclude_id=None):
        q = self._vec(Counter(tokens(text)))
        scored = []
        for ex, v in zip(self.examples, self.vecs):
            if ex["id"] == exclude_id:
                continue
            scored.append((sum(q[t] * v.get(t, 0.0) for t in q), ex["id"], ex))
        scored.sort(key=lambda s: (-s[0], s[1]))
        return [ex for _, _, ex in scored[:k]]


def build_messages(conventions, shots, description, lang):
    messages = [{"role": "system", "content": conventions}]
    for ex in reversed(shots):  # most similar example sits closest to the question
        messages.append({"role": "user", "content": ex[f"description_{lang}"]})
        messages.append({"role": "assistant", "content": json.dumps(ex["reference"], ensure_ascii=False)})
    messages.append({"role": "user", "content": description})
    return messages


def call_model(args, messages, schema):
    body = {"model": args.model, "messages": messages, "temperature": 0, "seed": 0,
            "max_tokens": args.max_tokens, "stream": False}
    if args.format == "json_schema":
        body["response_format"] = {"type": "json_schema",
                                   "json_schema": {"name": "data_model", "strict": True, "schema": schema}}
    elif args.format == "json_object":
        body["response_format"] = {"type": "json_object"}
    req = urllib.request.Request(args.base_url.rstrip("/") + "/chat/completions",
                                 data=json.dumps(body).encode("utf-8"),
                                 headers={"Content-Type": "application/json",
                                          "Authorization": f"Bearer {args.api_key}"})
    start = time.time()
    with urllib.request.urlopen(req, timeout=args.timeout) as resp:
        data = json.loads(resp.read().decode("utf-8"))
    elapsed = time.time() - start
    usage = data.get("usage") or {}
    return data["choices"][0]["message"].get("content"), elapsed, usage


def mock_output(mode, case, index):
    """Stands in for a model. 'perfect' returns the reference, 'noisy' damages it in known ways."""
    spec = json.loads(json.dumps(case["reference"]))
    if mode == "perfect" or index % 6 == 0:
        return json.dumps(spec)
    kind = index % 6
    last = spec["entities"][-1]["fields"]
    if kind == 1:  # wrong type on one field
        target = next((f for f in last if f["type"] == "decimal"), last[-1])
        target["type"] = "number" if target["type"] != "number" else "text"
    elif kind == 2:  # a field is dropped
        last.pop()
    elif kind == 3:  # a field is renamed beyond recognition and one is invented
        last[-1]["name"] = "Zzz"
        last.append({"name": "InventedField", "type": "text", "required": False})
    elif kind == 4:  # not JSON at all
        return "Here is the data model you asked for: " + json.dumps(spec)[:80]
    elif kind == 5:  # JSON that breaks the schema
        last[-1]["type"] = "money"
    return json.dumps(spec)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--model", required=True, help="model name as the endpoint knows it")
    ap.add_argument("--base-url", default="http://localhost:11434/v1")
    ap.add_argument("--api-key", default="local")
    ap.add_argument("--split", default="heldout", choices=["heldout", "examples", "all"])
    ap.add_argument("--lang", default="both", choices=["en", "fr", "both"])
    ap.add_argument("--shots", type=int, default=3, help="number of retrieved examples, 0 for none")
    ap.add_argument("--format", default="json_schema", choices=["json_schema", "json_object", "none"],
                    help="json_schema constrains the output to the schema")
    ap.add_argument("--max-tokens", type=int, default=2000)
    ap.add_argument("--timeout", type=int, default=900)
    ap.add_argument("--tag", default="", help="label added to the output file name")
    ap.add_argument("--mock", choices=["perfect", "noisy"], help="skip the model and fabricate outputs")
    ap.add_argument("--limit", type=int, default=0, help="run only the first N cases")
    args = ap.parse_args()

    cases = k2spec.load_cases()
    examples = [c for c in cases if c["split"] == "examples"]
    targets = [c for c in cases if args.split in ("all", c["split"])]
    if args.limit:
        targets = targets[: args.limit]
    langs = ["en", "fr"] if args.lang == "both" else [args.lang]
    schema, conventions = k2spec.load_schema(), k2spec.load_conventions()
    retrievers = {lang: Retriever(examples, lang) for lang in langs}

    safe = re.sub(r"[^A-Za-z0-9_.-]+", "_", args.model)
    name = "_".join(x for x in [safe, f"{args.shots}shot", args.format, args.tag] if x)
    out_path = k2spec.ROOT / "results" / f"{name}.jsonl"
    out_path.parent.mkdir(exist_ok=True)

    print(f"model {args.model} | {len(targets)} cases x {len(langs)} languages | {args.shots} examples | "
          f"format {args.format}")
    with out_path.open("w", encoding="utf-8") as fh:
        n = 0
        for case in targets:
            for lang in langs:
                description = case[f"description_{lang}"]
                shots = retrievers[lang].top(description, args.shots, exclude_id=case["id"]) if args.shots else []
                row = {"case_id": case["id"], "split": case["split"], "lang": lang, "model": args.model,
                       "shots": args.shots, "shot_ids": [s["id"] for s in shots], "format": args.format,
                       "raw": None, "latency_s": None, "prompt_tokens": None, "completion_tokens": None,
                       "error": None}
                try:
                    if args.mock:
                        row["raw"], row["latency_s"] = mock_output(args.mock, case, n), 0.0
                    else:
                        raw, elapsed, usage = call_model(args, build_messages(conventions, shots, description, lang),
                                                         schema)
                        row.update(raw=raw, latency_s=round(elapsed, 2),
                                   prompt_tokens=usage.get("prompt_tokens"),
                                   completion_tokens=usage.get("completion_tokens"))
                except urllib.error.HTTPError as exc:
                    row["error"] = f"HTTP {exc.code}: {exc.read().decode('utf-8', 'replace')[:300]}"
                except Exception as exc:  # noqa: BLE001
                    row["error"] = f"{type(exc).__name__}: {exc}"
                fh.write(json.dumps(row, ensure_ascii=False) + "\n")
                fh.flush()
                n += 1
                status = row["error"] or f"{row['latency_s']} s"
                print(f"  [{n:>3}] {case['id']:<20} {lang}  {status}")
    print(f"wrote {out_path}")


if __name__ == "__main__":
    main()
