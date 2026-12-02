# K2 Generator factory: rules for every agent

- The specification is the asset. `spec/BRD.md` and `spec/SPEC.md` describe what to build. Do not change them; if they are wrong or unclear, write the question in `QUESTIONS.md` and stop the task.
- Never edit an existing test to make it pass. Add tests, do not weaken them.
- Never hard-code a scenario name, a scenario result or an expected error count in product code.
- The held-out scenarios are outside this repository on purpose. Do not look for them.
- No customer data, server address, account name or credential goes into this repository. All scenarios are synthetic. Keep API keys in `.env`, never commit them.
- One task per run. Small commits. The commit message starts with the task id.
- C# code targets .NET 10 unless the task says .NET Framework 4.8. If `dotnet` is missing, install the .NET 10 SDK with `curl -fsSL https://dot.net/v1/dotnet-install.sh | bash -s -- --channel 10.0` and add `~/.dotnet` to PATH.
- The test command is `dotnet test compiler/K2Generator.sln`, run from the repository root. The factory runs it as a gate after every builder run.
- UK English in comments, documentation and error messages.

## Layout

```text
spec/        BRD.md (business requirements) and SPEC.md (build contract)
schema/      appspec.schema.json (full spec), datamodel.schema.json, conventions.md
scenarios/   20 visible scenarios: description.en.md, description.fr.md, reference.json, aliases.json
compiler/    C# source
tests/       C# tests and cross-check scripts
model/       evaluation kit for the local model (Python, standard library)
factory/     loop.sh (builder loop) and review.sh (reviewer)
PLAN.md      task list
PROMPT.md    the fixed instruction for each builder run
```
