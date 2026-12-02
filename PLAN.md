# PLAN

One task per builder run. The builder takes the first unchecked task, completes it, ticks it and commits. A task that cannot be finished is split into smaller tasks here.

Milestone M2 Foundations, Linux part. Tasks that need a K2 server are listed at the end and are not run here.

## Validation layer (C#, .NET 10)

- [x] T1 Create the solution: `compiler/K2Generator.sln`, class library `compiler/K2Generator.Spec` (net10.0), test project `tests/K2Generator.Spec.Tests` (xUnit). `dotnet build` and `dotnet test` run green with one placeholder test.
- [x] T1a Make plain `dotnet test` work from the repository root (it has no project file there; today it must be run as `dotnet test compiler/K2Generator.sln`), or state the command in README.md.
- [x] T1b Update `Microsoft.NET.Test.Sdk` in the test project: `dotnet test` warns that VSTEST_ARTIFACTS_DIRECTORY is not found because the package is outdated.
- [x] T1c The VSTEST_ARTIFACTS_DIRECTORY warning remains after T1b. Microsoft.NET.Test.Sdk 18.12.0 (the newest stable release on 02/12/2026) did not remove it. Neither did coverlet.collector 10.1.1 or xunit.runner.visualstudio 4.0.1, so those were not kept. The `--diag` logs show testhost 18.12.0 and the SDK's vstest.console 18.7.1-hotfix (SDK 10.0.404), and the message does not appear in those logs. It seems to come from the `dotnet test` side of the SDK. Find out what sets the variable (a newer SDK, a `global.json`, or moving to Microsoft.Testing.Platform) or record that it can be ignored. The tests pass either way.
- [ ] T2 Model classes for the specification (application, entity, field, association, view, form) and a loader that reads a JSON file with System.Text.Json. Test: every `scenarios/*/reference.json` loads.
- [ ] T3 Schema check against `schema/appspec.schema.json` (rule 1 of `spec/SPEC.md`). Use a maintained JSON Schema library for .NET, named in the commit message. Tests: one valid scenario, one file per type of schema error.
- [ ] T4 Consistency checks, rules 2 to 5. Tests mirror `consistency_errors` in `model/k2spec.py`.
- [ ] T5 View and form checks, rules 6 and 7. Tests with a valid views and forms example from `spec/BRD.md` and broken variants.
- [ ] T6 Command line tool `k2gen validate <file>`: prints one error per line with its JSON path, exit code 0 or 1. Test: runs over all visible scenarios with exit code 0.
- [ ] T7 Cross-check: a script in `tests/` runs the C# validator and `model/k2spec.py` on the same 20 scenarios and on 20 broken variants, and fails on any disagreement.

## Model line (Python)

- [ ] M1 Write `model/baseline.md` with the 11/11/2026 result (qwen2.5:3b, 30% correct, field F1 0.85) and the run commands for the shortlisted models.

## Needs a Windows build K2 server (not run on this machine)

- [ ] K1 Spike: create one SmartObject through SourceCode.SmartObjects.Authoring from a .NET Framework 4.8 console app.
- [ ] K2 Spike: load the SourceCode assemblies from a .NET 10 process.
- [ ] K3 Spike: export one category as .kspx with New-Package.

## Needs a person (not run by the builder)

- [ ] T1d When a .NET 10 SDK newer than 10.0.404 is installed on the box, check whether the VSTEST_ARTIFACTS_DIRECTORY message is gone and update the note in README.md. The builder had no network access to check this in T1c. Root cause is in README.md ("Build and test the C# code").
