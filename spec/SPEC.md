# K2 Generator: build specification for the factory

The full business requirements are in `spec/BRD.md` (exported from the shared document on 02/12/2026, revision 63). This file is the part the builder agents work from. When the two disagree, the BRD wins and this file is corrected.

## Product in one paragraph

K2 Generator turns a description of a business application, in English or French, into a Nintex K2 application: SmartObjects, views and a form. A local language model writes an application specification (JSON, `schema/appspec.schema.json`). A person reviews it. A deterministic C# compiler creates the components on a build K2 server through the K2 design-time APIs, verifies them and exports a `.kspx` package. The customer's administrator deploys the package. No internet access at the customer.

## Components and where they can be built

| Component | Language and runtime (BRD, Technical feasibility) | Can be built and tested on the team box |
| --- | --- | --- |
| Validation layer (FR5) | C#, .NET 10 | Yes |
| Specification loader and naming conventions (FR2, FR13) | C#, .NET 10 | Yes |
| Compiler and packager (FR6, FR7, FR14) | C#, .NET Framework 4.8, SourceCode assemblies | Compiles against interfaces only. Runs on a Windows build K2 server |
| Application UI, document reading, local model host (FR4, FR16) | C#, .NET 10 | Partly. Document reading yes, UI later |
| Model line: data generation, fine-tuning, evaluation | Python 3 | Yes (`model/`) |

## Version 0.1 contract for the validation layer

Input: a JSON file. Output: a list of errors in plain English, each with a JSON path. Exit code 0 when the list is empty.

Rules, in this order:

1. The file parses as JSON and conforms to `schema/appspec.schema.json`.
2. Entity names are unique (case-insensitive). Field names are unique within an entity.
3. Each entity has exactly one `autoKey` field, named as its `key`, and it is the first field.
4. Each association names two existing, different entities, and is listed once.
5. The child of an association has a `number` field named `<Parent>Id`.
6. Each view names an existing entity, and each of its fields and its `sortBy` exist on that entity.
7. Each form names existing views.
8. Names follow `schema/conventions.md`.

The checks in `model/k2spec.py` (`schema_errors`, `consistency_errors`) implement rules 1 to 5 in Python. They are the reference behaviour for the C# version.

## Definition of done for any task

- `dotnet test` passes.
- Every visible scenario in `scenarios/*/reference.json` validates with no error.
- Each rule has at least one test with a broken specification that returns the expected error.
- No test was edited to make it pass. No result is hard-coded.
