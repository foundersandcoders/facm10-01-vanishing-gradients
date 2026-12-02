# K2 Generator: baseline evaluation kit

Measures how well a local language model turns a description of a business application into a data model
specification, with no fine-tuning. The result decides which model to embed and whether fine-tuning is needed.

Version 0.1, 11/11/2026. All test content is synthetic. No customer material is used.

## What is in the kit

| Path | Content |
| --- | --- |
| `schema/datamodel.schema.json` | The data-model part of the application specification, as a JSON Schema |
| `schema/conventions.md` | The naming and typing rules, given to the model as its system prompt |
| `build_cases.py` | Source of the 30 test applications. Writes `data/cases.jsonl` |
| `data/cases.jsonl` | 30 applications, each with an English and a French description and a reference specification |
| `run_baseline.py` | Sends the descriptions to a model and saves its raw outputs |
| `score.py` | Compares the outputs with the references and prints one table |
| `k2spec.py` | Shared code: schema check, consistency check, scoring |
| `results/` | One file per run, raw outputs included, so any run can be scored again later |

The kit uses the Python standard library only. Python 3.9 or later.

## Test set

| Split | Cases | Use |
| --- | --- | --- |
| `examples` | 20 | Library of worked examples. The runner retrieves the closest ones and shows them to the model |
| `heldout` | 10 | Never shown to a model. All reported scores come from this split |

Each case is run twice, once in English and once in French: 20 scored outputs per model.

## How to run

The model must be served through an OpenAI-compatible endpoint. Ollama and llama.cpp both provide one.

```
python build_cases.py
python run_baseline.py --model ministral-3:8b
python run_baseline.py --model ministral-3:8b --shots 0
python score.py
python score.py --details
```

| Option | Meaning | Default |
| --- | --- | --- |
| `--model` | Model name as the endpoint knows it | required |
| `--base-url` | Endpoint address | `http://localhost:11434/v1` (Ollama) |
| `--shots` | Number of retrieved examples placed in the prompt | 3 |
| `--format` | `json_schema` constrains the output to the schema. `json_object` and `none` relax it | `json_schema` |
| `--split` | `heldout`, `examples` or `all` | `heldout` |
| `--lang` | `en`, `fr` or `both` | `both` |
| `--mock` | `perfect` or `noisy`: fabricates outputs to test the kit with no model | off |

## How a run is scored

| Column | Meaning |
| --- | --- |
| Correct (strict) | Share of outputs that are valid, consistent and identical to the reference: same entities, fields, types, required flags and associations. Names must equal the reference name or a listed alias |
| Correct (lenient) | Same, and close names are accepted. An entity with a different name is accepted when at least half of its fields match |
| Field F1 | Agreement on fields, lenient reading |
| Type acc. | Share of matched fields with the right type |
| Required acc. | Share of matched fields with the right required flag |
| Schema valid | Share of outputs that parse and conform to the schema |
| Median s | Median time per output, prompt processing included |
| Tokens/s | Output tokens divided by total time per output |

The lenient reading answers "would this specification build the right application". The strict reading adds
"and does it follow the naming conventions". Both are reported.

An output that is not valid counts as wrong, and every field of its reference counts as missed.

## Decision rule

1. Run each candidate model with `--shots 3`.
2. A model passes when Correct (lenient) on the held-out split reaches the threshold set in the product requirements
   (85% proposed).
3. Fine-tune when no model small enough for the target servers passes.

## Limits of this version

- 10 held-out cases give 20 outputs per model. One output is worth 5 points, so small differences are noise.
- Descriptions state every field. Real requests are vaguer. A second test set with vague requests is needed
  before a release decision.
- The kit scores the specification. It does not deploy to K2. Deployment checks arrive with the compiler.
- Views and forms are outside this version.
