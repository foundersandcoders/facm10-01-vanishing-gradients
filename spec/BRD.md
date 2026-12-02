# K2 Generator: business requirements document

Nov 11, 2026 · @Youness

## Summary

K2 Generator turns a plain-language description of a business application into a standard Nintex K2 package, with no internet access at any step. This document asks AMO to approve a two-week technical spike, followed by a version 1 limited to data objects, views and one form.

| Item | Position |
| --- | --- |
| Product | A description goes in. A K2 package (.kspx file) comes out, holding the SmartObjects, views and form of the application. The customer deploys it with the standard K2 tools |
| How | A local language model writes an application specification in JSON. A deterministic compiler written in C# on .NET creates the components through the K2 design-time APIs on a build K2 server, then exports them as a package |
| Constraint | Runs fully offline, with an open-weight model fine-tuned for this one task |
| How it is built | By a software factory: coding agents working in loops from written specifications, with every change verified on a K2 test server |
| Origin | The idea was set by AMO. Youness Sebbari is drafting the requirements |
| First user | AMO delivery teams, on K2 projects sold at a fixed price |

Working name: K2 Generator. Status: draft for review.

## Problem and opportunity

A K2 application is assembled by hand in the K2 Designer: every SmartObject, view, form and rule is configured one at a time. Customers who run K2 on premises usually cannot send their data to a cloud AI service, and the AI builders Nintex has announced target its cloud platform.

**Sourced facts**

- Nintex announced AI generators for forms, workflows and connectors on [Nintex Automation CE](https://www.businesswire.com/news/home/20250408112037/en), its cloud platform.
- [K2 5.9.1](https://community.nintex.com/news-18/now-available-nintex-automation-k2-5-9-1-73969) added a locally hosted AI engine for runtime actions such as sentiment analysis and severity scoring. The announcements found describe no generation of K2 applications.
- Nintex positions K2 for organisations that need [on-premises deployment and data sovereignty](https://www.nintex.com/resources/nintex-automation-k2-release-5-9-1/).
- AMO's own K2 AI demo (build log, October to November 2026) was assembled through the Designer screen by screen, and some Designer actions could not be automated through the browser.

**Opportunity (AMO assessment, to validate)**

| Route | Value |
| --- | --- |
| AMO delivery | K2 projects sold at a fixed price and produced in less time |
| Migration | Legacy forms (InfoPath, Access, Excel) rebuilt as K2 applications |
| Licence to other K2 partners | A smaller, later option. The buyers are limited to K2 customers and partners |

**Figures still needed from AMO**

- [ ] Average days spent today on a K2 application of 5 to 10 screens
- [ ] Number of K2 projects delivered per year
- [ ] Share of K2 customers running without internet access

## Users and use cases

The first users are AMO's own K2 consultants. Customer administrators come later, once the product has been proven on AMO projects.

| User | Need | Priority |
| --- | --- | --- |
| AMO K2 consultant | Start a project from a generated first version in place of an empty Designer | Version 1 |
| AMO solution architect | Review and correct the data model and screens before anything is created on the server | Version 1 |
| AMO pre-sales | Show a prospect a working prototype built from the notes of a discovery workshop | Version 1 |
| Customer K2 administrator | Build simple applications in-house on an isolated server | Later |

**Use cases**

1. Generate a new application from a written description.
2. Correct the specification and regenerate.
3. Add a field, a view or an entity to an application the product generated.
4. Remove a generated application cleanly.
5. Later: rebuild a legacy form (InfoPath, Access, Excel) as a K2 application.

## Scope

Version 1 covers the parts of K2 whose design-time APIs are documented with samples: SmartObjects, generated views and a form. Rules beyond the standard behaviours and workflows wait for version 2.

| Area | Version 1 | Version 2 | Out of scope |
| --- | --- | --- | --- |
| Data | SmartBox SmartObjects, properties, associations | SmartObjects on SQL and REST service instances | Changes to customer databases |
| Screens | List and item views generated from SmartObjects, one form holding them | Custom layouts, style profile, several forms | Replacing the K2 Designer |
| Behaviour | Standard behaviours: list loads on open, a click loads the item, save refreshes the list | Custom rules, conditional formatting |  |
| Process |  | Workflows, task forms |  |
| Delivery | A K2 package (.kspx) built on a build K2 server and deployed by the customer with the standard K2 tools | Direct generation on a target server, with no package | Packages holding SharePoint artefacts |
| Access | Generation limited to one K2 category | Roles and per-role visibility |  |
| Input | Text description in English or French with supporting documents attached (Word, PDF, Excel, CSV, images), manual editing of the specification | Import of legacy form definitions | Voice input |
| Platform | Nintex Automation K2 on premises, offline, target K2 version selected per application |  | Nintex Automation CE |
| AI at runtime |  |  | Sentiment, translation and similar actions, which the K2 Intelligence Engine already provides |

## How the product works

The language model writes a specification and never touches K2. A compiler with no AI in it reads that specification, creates the components on a build K2 server and exports them as a package.

1. **Describe.** The user selects the K2 version of the target server, then types what the application must hold and show, in English or French, and attaches any supporting documents: Word or PDF specifications, Excel lists, CSV extracts, screenshots of existing screens, photos of whiteboards. The product reads them locally and passes their content to the model with the description.
2. **Specify.** The local model produces an application specification in JSON. Constrained decoding forces the output to match the schema.
3. **Clarify.** When a required detail is missing, the product asks a question before it continues.
4. **Review.** The user reads the specification as a list of entities, fields and screens, and edits it.
5. **Validate.** The product checks the specification against the schema and K2 naming rules.
6. **Compile.** The compiler, written in C#, calls the K2 design-time APIs and creates the SmartObjects, views and form in one category of the build K2 server. Views and forms reach K2 as XML definitions.
7. **Verify.** The product calls each SmartObject method, opens the form and writes a report.
8. **Package.** The product exports the category as a standard K2 package, a .kspx file.
9. **Deploy.** The customer's K2 administrator deploys the package on the target server with K2 Package and Deployment or its PowerShell commands.
10. **Hand over.** The consultant continues in the K2 Designer from a working first version.

&#91;embedded content: user workflow · 10 steps, 2 decisions, 1 user approval\]

A missing detail sends a question back to the user, and a failed validation returns to review. In manual mode the user writes the specification by hand and enters the flow at Review and edit.

The build K2 server is a K2 server used to assemble and test generated applications. It sits at AMO or in the customer's non-production environment and runs the same K2 version as the target server.

| Design choice | Consequence |
| --- | --- |
| The model outputs a specification, the compiler outputs K2 components | The same specification always produces the same application |
| The specification is the unit of review | A person approves a readable document before anything is created |
| The compiler is ordinary code | It is tested once by the factory and behaves the same on every server |
| The model does one narrow task | A small model is enough, and the product runs on an ordinary server |
| The specification can be written by hand | The product still works with no model installed |
| The output is a standard K2 package | Nothing new is installed on the production server. The customer deploys with its usual process |
| Components are created through the K2 APIs | They open and stay editable in the K2 Designer (to confirm in the spike) |

## Functional requirements

Seventeen requirements are listed. Twelve are mandatory for version 1.

| ID | Requirement | Priority |
| --- | --- | --- |
| FR1 | Accept a text description in English or French | Must |
| FR2 | Produce an application specification that conforms to the published schema | Must |
| FR3 | Ask a clarifying question when an entity, a field type or a key is missing | Should |
| FR4 | Show the specification for review and editing before any component is created | Must |
| FR5 | Validate the specification against the schema and K2 naming rules, and report each error in plain language | Must |
| FR6 | Compile the specification into SmartObjects, views and a form through the K2 design-time APIs | Must |
| FR7 | Create the components in one named category of the build K2 server and never modify a component the product did not create | Must |
| FR8 | Run post-deployment checks and produce a report listing each component and its result | Must |
| FR9 | Regenerate from an edited specification without creating duplicates | Should |
| FR10 | Export the specification and the generation log for audit | Must |
| FR11 | Work in manual mode, where the specification is written or edited by hand with no model | Must |
| FR12 | Remove a generated application and leave no component behind | Should |
| FR13 | Apply configurable naming and structure conventions | Should |
| FR14 | Export the generated category, with its dependencies, as a K2 package (.kspx) and its deployment configuration file | Must |
| FR15 | Generate directly on a target server, with no package | Later |
| FR16 | Accept supporting documents attached to the description (Word, PDF, Excel, CSV, images such as screenshots of existing screens or photos of whiteboards) and use their content as context for the specification, read locally with no internet access | Must |
| FR17 | Ask for the K2 version of the target server at the start, then select the matching .NET runtime, SourceCode assemblies and build K2 server from that version's profile | Must |

## Non-functional requirements

The product makes no outbound network call at any point: installation, generation, verification and packaging all run on the build K2 server.

| Area | Requirement |
| --- | --- |
| Offline operation | One installation package holding the application, the compiler and the model weights. No licence check, telemetry or download at runtime |
| Determinism | The same specification produces the same components on every run |
| Security | The product acts with the K2 rights of the signed-in user. It connects with Windows authentication or OAuth, which [Nintex recommends over Basic authentication](https://help.nintex.com/en-US/nintexautomation/devref/5.9/Content/Designtime/Design-time-APIs-Intro.htm) for the K2 API |
| Data protection | Descriptions, specifications and logs stay on the server. No credential is stored in plain text |
| Auditability | Every generation records who asked, the description, the specification, the components created and the check results |
| Reversibility | Every generated application can be removed by the product |
| Compatibility | Target K2 version to be fixed during the spike. The build server and the target server run the same K2 version and updates. AMO's release note announced K2 5.10, the next long-term support release, for late 2026. [K2 5.9.1 is a short-term support release, supported until 31/03/2027](https://community.nintex.com/news-18/now-available-nintex-automation-k2-5-9-1-73969) |
| Operating system | Windows Server, as used for K2. AMO's test server runs Windows Server 2019 |
| Model licence | Apache 2.0 or MIT, permitting commercial redistribution inside the package |
| Languages | Interface and input in English and French |

**Performance targets (proposed, to confirm in the spike)**

| Step | Target with a GPU | Target on CPU only |
| --- | --- | --- |
| Description to specification | Under 60 seconds | Under 5 minutes |
| Compile and deploy an application of 5 entities | Under 2 minutes | Under 2 minutes |

## Application specification schema

The schema is the contract between the model, the reviewer and the compiler. Anything it cannot describe will never be generated, which makes it the first artefact to write and the one a person must approve.

| Element | Version 1 content |
| --- | --- |
| `application` | Name, K2 category, schema version |
| `entities` | Name, key, fields with name, type and required flag |
| `associations` | Parent entity, child entity, cardinality |
| `views` | Type (list or item), entity, fields shown, sort order |
| `forms` | Name, views included, standard behaviours switched on |

Field types in version 1: text, long text, number, decimal, date, date and time, yes or no, automatic key. The mapping to K2 property types is confirmed during the spike.

```json
{
  "schemaVersion": "0.1",
  "application": { "name": "Leave Requests", "category": "Generated/LeaveRequests" },
  "entities": [
    {
      "name": "LeaveRequest",
      "key": "Id",
      "fields": [
        { "name": "Id", "type": "autoKey" },
        { "name": "Employee", "type": "text", "required": true },
        { "name": "StartDate", "type": "date", "required": true },
        { "name": "EndDate", "type": "date", "required": true },
        { "name": "Status", "type": "text", "required": true }
      ]
    }
  ],
  "views": [
    { "name": "LeaveRequest List", "type": "list", "entity": "LeaveRequest", "fields": ["Employee", "StartDate", "EndDate", "Status"], "sortBy": "StartDate" },
    { "name": "LeaveRequest Item", "type": "item", "entity": "LeaveRequest", "fields": ["Employee", "StartDate", "EndDate", "Status"] }
  ],
  "forms": [
    { "name": "Leave Requests", "views": ["LeaveRequest List", "LeaveRequest Item"], "behaviours": ["loadListOnOpen", "loadItemOnListClick", "refreshListOnSave"] }
  ]
}
```

**Schema rules**

- The schema is versioned. Each specification states the version it follows.
- The schema stays small. Guidance on constrained decoding advises that [every optional field and nested object enlarges the model's decision space](https://docs.liquid.ai/deployment/on-device/llama-cpp/structured-output.md), so generation is split into focused calls: entities first, then views, then the form.
- Version 2 adds `rules`, `roles` and `workflow` as separate sections.

## Local model

The embedded model has one job: turn a description into a specification that matches the schema. The factory selects it by measurement and ships the smallest model that passes the threshold.

**What the evidence says**

- llama.cpp can constrain generation to a JSON schema, and [the output is then guaranteed to parse](https://docs.liquid.ai/deployment/on-device/llama-cpp/structured-output.md).
- A published study reports that a [fine-tuned Mistral-7B with constrained decoding reached 99.5% schema accuracy and 94.0% content similarity](https://arxiv.org/html/2505.04016v1).
- A public example fine-tuned a 7B model with LoRA on [1,127 training pairs and evaluated it on 60 held-out examples](https://huggingface.co/jgeiser/account-intelligence-7b-v1) for a structured JSON task.
- Valid JSON can still carry the wrong content. One paper on this is titled ["Valid JSON, Wrong Answer"](https://github.com/validjson/valid-json-wrong-answer). Evaluation therefore measures deployed behaviour, and schema validity is treated as a minimum.

**Shortlist to benchmark (model cards and comparison articles read on 11/11/2026, to recheck on selection day)**

| Model | Parameters | Memory at 4-bit | Licence | Reason on the list |
| --- | --- | --- | --- | --- |
| [Ministral 3 8B](https://www.lmstudio.ai/models/ministral) | 8.4B plus a vision encoder | About 5 to 6 GB | Apache 2.0 | French and English, native JSON output, French vendor |
| [Qwen3.5-9B](https://vdf.ai/blog/best-local-llm-by-vram/) | 9.7B | 5.6 GB | Apache 2.0 | Highest vendor-reported tool-calling scores in its size class |
| [Granite 4.2 8B](https://vdf.ai/blog/best-local-llm-by-vram/) | 8.8B | 5.4 GB | Apache 2.0 | IBM model for enterprise tool use, tool calling tested in 12 languages |
| [Qwen3.5-4B](https://vdf.ai/blog/best-local-llm-by-vram/) | 4.7B | 2.7 GB | Apache 2.0 | Candidate for servers with no GPU |
| [Gemma 4 E4B](https://vdf.ai/blog/best-small-language-models/) | About 4.5B effective | 4.6 GB | Apache 2.0 | Candidate for servers with no GPU, native function calling |
| [Ministral 3 14B](https://vdf.ai/blog/best-local-llm-by-vram/) | 13.9B | 8.2 GB | Apache 2.0 | Upper option where a GPU exists |

The embedded model sits in the 4 to 9 billion parameter class, since a K2 server usually has no GPU (assumption to confirm with AMO customers). The shortlist covers French, American and Chinese vendors. A customer whose policy excludes one origin still has a tested option.

Training data is generated at AMO by a frontier model. [GLM-5.2](https://datanorth.ai/news/zhipu-ai-releases-glm-5-2) is an open-weight option for that role, under the MIT licence. At 753 billion parameters it is too large to embed.

**Fine-tuning decision: staged, and settled by measurement**

1. Build the baseline with no fine-tuning: base model, constrained decoding, a system prompt and two to four reference specifications retrieved from the scenario library as examples.
2. Score the baseline on the held-out descriptions.
3. Fine-tune with LoRA when the baseline misses the threshold, or when a smaller model is needed for servers with no GPU.

Expected outcome (AMO estimate, to verify): the 8 to 9 billion parameter models pass or come close on simple applications with no fine-tuning. The 4 billion parameter models need fine-tuning to reach the same score.

**Evidence behind the staged approach**

- Structure is the easy part. In a [benchmark of 21 models on structured output](https://arxiv.org/html/2604.25359v1), IBM Granite 4.0 produced valid JSON at a rate of 0.983 and scored 0.736 on value accuracy.
- Fine-tuning helps most on small models. In a [text-to-SQL benchmark](https://arxiv.org/pdf/2406.11434), the closest published analogue to this task, tuned models beat few-shot prompting, and the gap narrowed as model size grew.
- A small dataset is not enough. With about 150 examples, [fine-tuning had limited value for an open-weight 8B model](https://arxiv.org/pdf/2508.04063) on a JSON output task. The data target above is set well beyond that.
- Fine-tuning removes the examples from the prompt. On a CPU the prompt is slow to process, so a shorter prompt reduces waiting time (AMO assessment).

**Speed with no GPU**

| Model class at 4-bit | Reported speed | Time for a 1,000-token specification (estimate) |
| --- | --- | --- |
| 7 to 8 billion parameters | [3 to 4.5 tokens per second on a 4-core Xeon](https://dev.to/manoir_yantai_f22f01340f0/-running-llms-on-cpu-in-2026-real-benchmarks-from-a-4-core-xeon-server-a-4-57c6), [5 to 10 on a modern 8-core CPU](https://docs.aspose.com/llm/net/use-cases/cpu-only-deployment/) | About 2 to 5 minutes |
| 3 to 4 billion parameters | [10 to 20 tokens per second on a modern 8-core CPU](https://docs.aspose.com/llm/net/use-cases/cpu-only-deployment/) | About 1 to 2 minutes |

The smaller class is the one that meets the performance target on CPU with margin, which is the main reason fine-tuning is likely to be needed.

**First measurement (11/11/2026)**

A 3 billion parameter model with no fine-tuning produced a correct data model for 30% of the held-out requests, against a proposed threshold of 85%. It is one model and 20 outputs, so it is an indication.

| Run | Outputs | Correct | Schema valid | Field F1 | Median time |
| --- | --- | --- | --- | --- | --- |
| qwen2.5:3b, 3 retrieved examples, output constrained to the schema, laptop processor | 20 | 30% | 100% | 0.85 | 31 s |
| English requests only | 10 | 50% | 100% | 0.92 | 27 s |
| French requests only | 10 | 10% | 100% | 0.76 | 33 s |

- Every output matched the schema. All errors are in the content, which is what the published benchmark predicted.
- Applications with one entity: 4 correct of 8. Applications with two or three entities: 2 correct of 12. The usual failure is a child entity that is missing.
- French requests score far lower. Six of the ten French outputs name a field with a different English word than the reference, and a reviewer may accept some of them.
- The test used a model already installed on the laptop. The five shortlisted models have not been run yet.

The evaluation kit (schema, 30 test applications in English and French, runner, scorer) is in `k2gen-eval`. The full note is in the project as `AMO-Internal-K2 Generator Baseline Evaluation-EN-20261111.md`.

**Training data pipeline**

1. A frontier model at AMO writes pairs of description and specification, in English and French, across the reference scenarios and variations of them.
2. Each specification is compiled and deployed on the K2 test server.
3. Only pairs whose application deploys and passes its checks are kept.
4. Three candidate models are fine-tuned with LoRA on the same data.
5. Each is scored on held-out descriptions never used in training.

First data target: 2,000 to 5,000 accepted pairs (estimate, sized from the public example above).

**Retraining triggers:** a new schema version, a new K2 version, or a better open-weight model.

## The software factory

The factory is the system that builds K2 Generator: written specifications go in, tested software comes out, and people approve at two points only.

&#91;embedded content: factory line · 6 stations, 2 human gates, 1 feedback loop\]

Failures found by the reviewer or by the hidden tests return to the build loops. Nothing reaches a release without passing the held-out scenarios.

**Stations**

| Station | What happens | Done by | Output |
| --- | --- | --- | --- |
| 1. Specs | Product specification, schema and stage specifications are written and approved | People, with agent drafts | `SPEC.md`, schema, one specification per component |
| 2. Scenarios | Reference applications with expected results. A share is held out | People label, an agent expands | Visible and held-out scenario sets |
| 3. Build loops | One task per run, in a fresh context. The plan file and git history carry the memory | Builder agents | Commits that pass the in-loop checks |
| 4. Review | A second agent with a fresh context compares each change with the specification and rejects edited tests or hard-coded results | Reviewer agent | Accept or reject |
| 5. Evaluation | The full product runs against the held-out scenarios on the K2 test server | Automatic | Scores per release |
| 6. Release | A person reads the scores, tries the build on one real case and approves | People | Signed release package |

**Two production lines**

| Line | Builds | Loop verified by |
| --- | --- | --- |
| Compiler line | The C# compiler, the validation layer and the user interface | Unit tests, contract tests, deployment tests on K2 |
| Model line | Training data, fine-tuned candidates, the selected model | Held-out descriptions scored by deployed behaviour |

**Operating rules**

- The specification is the asset. A failure is corrected in the specification, the scenarios or the prompt, and the loop runs again.
- Builders never read the held-out scenarios. [StrongDM moved its scenarios outside the codebase as a holdout set after agents returned true to pass narrow tests](https://thenewstack.io/?p=22841529).
- Each loop has a maximum number of iterations and a spending limit.
- Loops run in a sandbox whose network access is limited to the K2 test server. No customer data and no production credential enter it.
- Version 1 keeps a person on every release. The level of autonomy rises only as far as the evaluation can verify.

**Repository layout**

```text
spec/        SPEC.md and one specification per component
schema/      application specification schema, versioned
scenarios/   visible scenarios: description, reference specification, expected checks
compiler/    C# source built by the agents
tests/       unit, contract and deployment tests
model/       data generation, fine-tuning and evaluation scripts
PLAN.md      task list, updated at each run
PROMPT.md    fixed instruction given to every builder run
```

The held-out scenarios live in a separate store that the builder agents cannot access.

## Verification and acceptance

A real K2 server is the judge: a generated application is correct when it deploys, its data methods work and its form opens and behaves as specified. This is built before the product code.

| Layer | Check | Run |
| --- | --- | --- |
| 1. Schema | The specification conforms to the schema | Every loop |
| 2. Compile | The compiler finishes with no K2 API error | Every loop |
| 3. Data | Create, read, update, delete and list succeed on each SmartObject | Every loop |
| 4. Screens | The form opens at runtime in an automated browser. The list loads, a click loads the item, a save persists | Every loop |
| 5. Regeneration | A second run of the same specification creates no duplicate | Every loop |
| 6. Removal | Removing the application leaves no component in the category | Every loop |
| 7. Containment | No component exists outside the target category | Every loop, hard gate |
| 8. Package | The category is exported as a .kspx. The package deploys on a second K2 server of the same version, and layers 3 and 4 pass there | Each release candidate |
| 9. Held-out scenarios | The same checks on scenarios the builders have never seen | Each release candidate |

**Scenario set**

- 20 reference applications, for example leave requests, purchase requests, expenses, incident log, asset register, visitor log, training requests and supplier onboarding.
- Each has a description in English and French, a reference specification and its expected checks.
- 15 are visible to the builders and 5 are held out.
- All data is synthetic.

**Acceptance thresholds (proposed, to be fixed after the first baseline run)**

| Subject | Measure | Threshold |
| --- | --- | --- |
| Compiler | Checks passed on visible scenarios | 100% |
| Compiler | Checks passed on held-out scenarios | 90% or more |
| Model | Held-out descriptions whose specification deploys and passes its checks | 85% or more |
| Both | Components created outside the target category | 0 |

**Environment**

- The K2 test server is reset between runs, by a removal script or a virtual machine snapshot.
- Test files are read-only for builder agents.
- One K2 server allows one deployment test at a time. A second test server doubles the factory's throughput and is required for the package check.

## Technical feasibility

Nintex documents C# libraries that create and deploy SmartObjects, views and forms, and PowerShell commands that package and deploy them. Views and forms are sent to K2 as XML definitions. Custom rules and workflows are not covered by the pages found, and the first spike settles that question.

| Capability | API and evidence | Status |
| --- | --- | --- |
| Create and publish SmartObjects | [SmartObject authoring](https://help.nintex.com/en-US/nintexautomation/devref/5.9/Content/Designtime/SmO-Authoring.html): build, modify, create associations, advanced methods. The [official sample](https://github.com/K2Documentation/K2Documentation.Samples.SmartObjects.Authoring) creates three SmartObjects by code, publishes them and adds associations. Assemblies include `SourceCode.SmartObjects.Authoring`, `SourceCode.SmartObjects.Management` and `SourceCode.Framework` | Documented with samples |
| Generate views | [Forms samples](https://help.nintex.com/en-us/k2five/devref/5.6/Content/Forms/FormsSamples.htm): `AutoGenerator.Generate` builds a view from an existing SmartObject, `View.ToXml()` returns its XML definition and `FormsManager.DeployViews` sends that XML to a category. The [5.4 page](https://help.nintex.com/en-US/k2five/devref/5.4/Content/Forms/FormsSamples.htm) lists the view types Capture, CaptureList, Content and List | Documented with samples |
| Generate a form | The same page generates a form from existing views with `FormGenerator`, then `Form.ToXml()` and `FormsManager.DeployForms`. Behaviour options include loading the form on a list click and refreshing the list on load | Documented with samples |
| Deploy a definition saved as a file | `DeployViews` and `DeployForms` take the definition as XML. No page read shows a definition loaded from disk | Plausible, to prove in the spike |
| SmartObject definition files | A [community answer from 2014](https://community.nintex.com/archive-25/k2-export-to-sodx-or-publish-smartobject-42963) describes the .sodx file as SmartObject XML that can be copied to another environment and deployed from K2 Studio | Older tooling, to check on the target version |
| Custom rules and layouts | No sample found in the pages read | To prove in the spike |
| Workflows | The [design-time overview](https://help.nintex.com/en-US/nintexautomation/devref/5.9/Content/Designtime/Design-time-APIs-Intro.htm) names workflows, and its section list covers SmartObjects and forms only | Open, version 2 |
| Create a package | A package (.kspx) is built from components that exist on a K2 server. The [PowerShell snap-in creates one with `New-Package`](https://help.nintex.com/en-US/k2five/userguide/5.6/Content/PackageAndDeploy/CreatePackageUsingPowershell.htm), selecting a whole category with its dependencies. A [community example does the same in C#](https://community.nintex.com/nintex-automation-k2-3/k2-five-automate-deployment-using-sourcecode-deployment-management-issue-11327) with `PackageDeploymentManager`, `session.PackageItems` and `session.Model.Save` | Documented for PowerShell. C# route to prove in the spike |
| Deploy a package | [`Deploy-Package`](https://help.nintex.com/en-us/k2five/userguide/5.6/Content/PackageAndDeploy/Powershell-Automated-Deployment.html) deploys a .kspx by script. A configuration file sets the action for each component. Packages holding SharePoint artefacts need the Package and Deployment tool | Documented |
| Version match | The same community thread states that the source and target servers must be on the same K2 version, with the same updates applied | To confirm with Nintex |

The product is written in C#, the language of the K2 authoring libraries. C# is the programming language and .NET is the platform that runs it, so the choice is C# on .NET, with two .NET runtimes. The output of the product is the package file. The C# code stays inside the product.

**Language and runtime**

| Part | Language | Runtime | Reason |
| --- | --- | --- | --- |
| K2 compiler and packager | C# | Set by the target K2 version: .NET Framework 4.8 for K2 5.7 to 5.9.1 | The SourceCode authoring and deployment assemblies are .NET Framework libraries. Nintex Automation K2 5.7 to 5.9.1 supports .NET Framework 4.6.1 to 4.8 ([compatibility matrix](https://help.nintex.com/en-US/platform/K2Support/ProductCompatibilityMatrix.htm)) |
| Application: user interface, document reading, validation, local model host | C# | .NET 10 (long-term support) | One language across the product and the AMO K2 team. Hosts the local model through llama.cpp bindings and reads Word, Excel, PDF and image files offline |
| Model data generation, fine-tuning, evaluation | Python | Python 3 | Fine-tuning tooling is published in Python. These scripts run at AMO and do not ship with the product |

The .NET 10 runtime and the library choices are AMO recommendations, to confirm in the spike. Assumption: if the SourceCode assemblies load and run under .NET 10, the compiler moves to .NET 10 and the product uses one runtime.

**Target K2 version.** The user selects the K2 version of the customer's target server at the start of each application. The software factory holds one profile per supported K2 version: the .NET runtime, the matching SourceCode assemblies and a build K2 server of that version. The compiler runs with that profile, so the user never chooses a .NET version. A package deploys only on a server of the same K2 version with the same updates, so each supported version needs its own build K2 server.

**Spike (two weeks, on AMO's K2 test server)**

- [ ] Create by code one SmartObject with five properties
- [ ] Create a second SmartObject and an association between the two
- [ ] Generate a list view and an item view from the first SmartObject
- [ ] Generate a form holding both views and open it at runtime
- [ ] Remove everything by code
- [ ] Establish whether a custom rule can be added through the API
- [ ] Record the exact K2 version, assemblies and authentication used

* [ ] Save a view definition as an XML file, then deploy it from that file
* [ ] Export the generated category as a .kspx with `New-Package`, then with C#
* [ ] Deploy that package on a second K2 server of the same version and open the form there
* [ ] Open a generated view in the K2 Designer, edit it and save it
* [ ] Load the SourceCode assemblies from a .NET 10 process and create one SmartObject
* [ ] Read a Word file, an Excel file, a PDF and a screenshot offline, and fit their extracted content in the model context with the description
* [ ] Run the compiler from a K2 version profile and confirm it picks the right runtime, assemblies and build server

Exit: a go or no-go decision for version 1, and a confirmed scope for the schema.

## Competitive context

No offer found generates K2 SmartForms applications from a description on an offline server. Nintex itself is the most likely source of a future competitor.

| Offer | What it does | Works offline | Generates K2 applications |
| --- | --- | --- | --- |
| [Nintex Automation CE AI generators](https://www.businesswire.com/news/home/20250408112037/en) | Generates forms, workflows and connectors from natural language on the cloud platform | No | No, CE only |
| [K2 Intelligence Engine, K2 5.9.1](https://www.nintex.com/blog/new-at-nintex-q2-2026-agentic-orchestration-built-in-ai-and-a-more-unified-platform/) | Locally hosted model for runtime actions in forms and workflows: sentiment analysis and severity scoring. [AMO's own release note](https://www.amoconsultancy.com/nintex-automation-k2-5-9-1-release/) lists language detection, translation, sentiment analysis and summarisation | Yes | No |
| K2 Designer | Generates default views and a form from one existing SmartObject (from AMO's K2 practice, to confirm) | Yes | Partly: one object at a time, after the data model exists |
| General coding agents driving the Designer through a browser | Clicks through the Designer screens | No | Fragile: AMO's build log records Designer actions that automation could not perform |

**Position**

K2 Generator covers the step before the Designer: from a description to a complete data model and its screens, reviewed as one specification, built with no internet access and delivered as a standard K2 package.

**Signals to watch**

- Nintex states that its K2 roadmap will [expand native AI actions and ease connection to external models through SmartObjects](https://www.nintex.com/blog/new-at-nintex-q2-2026-agentic-orchestration-built-in-ai-and-a-more-unified-platform/).
- JSON property support is announced for SmartObjects under the "Smarter SmartObjects" initiative, according to [AMO's release note](https://www.amoconsultancy.com/nintex-automation-k2-5-9-1-release/).
- An extension of the CE generators to K2 would overlap with this product. AMO's partner contact at Nintex is the place to ask.

## Risks and open questions

The largest risk is technical and is resolved in two weeks: whether the forms authoring API can express what version 1 needs. Likelihood and impact below are AMO estimates.

| Risk | Likelihood | Impact | Response |
| --- | --- | --- | --- |
| The forms authoring API cannot create custom rules or layouts | Medium | High | Spike first. Version 1 uses only the documented generation with standard behaviours |
| A package is refused because the build server and the target server differ in version or updates | Medium | High | Record the K2 version and update history of each customer server. Keep one build server per supported version |
| Nintex ships its own generator for K2 | Medium | High | Ask Nintex through the partner channel. Keep the schema and scenario set as reusable assets |
| A small local model misreads vague descriptions | High | Medium | Clarifying questions, mandatory review of the specification, manual mode |
| Agents pass tests without solving the task | Medium | High | Held-out scenarios, read-only tests, reviewer agent |
| One K2 test server slows the loops | High | Medium | Run cheap checks first, add a second test server |
| K2 version changes break the compiler | Medium | Medium | Pin the target version, rerun the scenario set on each K2 release |
| Licence terms restrict embedding a model or automating the design-time APIs | Low | High | Read the model licence and the Nintex licence terms before the spike ends |
| Protected time is not available | Medium | High | Agree weekly hours with AMO and align the build with the apprenticeship Employer Project |

**Open questions**

- [ ] Which K2 version is the target?
- [ ] Can the K2 Intelligence Engine host this model? AMO's release note describes the engine as API first and extendable to other models, fine-tuned ones included. To test in the spike.
- [ ] Do AMO's K2 customers have a GPU on or near the K2 server?
- [ ] Who at AMO owns the product decisions and approves releases?
- [ ] Who owns the intellectual property, and how is the apprenticeship evidence shared with Founders and Coders?
- [ ] Can a consultant edit generated components in the Designer and regenerate later without losing those edits?
- [ ] Is the product sold, licensed to partners or kept as an internal accelerator?

* [ ] Where does the build K2 server sit: at AMO, or in each customer's non-production environment?
* [ ] Does a customer accept a package built outside its own environment?

## Milestones

Seven milestones lead to a pilot on an AMO internal application. Durations are estimates and assume part-time work, to be confirmed after the spike.

| Milestone | Content | Exit criterion | Estimated duration |
| --- | --- | --- | --- |
| M0 Approval | Scope, time allocation, test server access, licence review | Written approval from AMO | 1 week |
| M1 Spike | The spike tasks listed under Technical feasibility | Go or no-go | 2 weeks |
| M2 Foundations | `SPEC.md`, schema version 0.1, five scenarios, verification layers 1 to 3 | The leave request scenario is described and its data checks run | 3 weeks |
| M3 First loop | The factory builds the SmartObject part of the compiler | Five scenarios pass layers 1 to 3 with no hand-written compiler code | 2 weeks |
| M4 Screens | Views, form and package export, verification layers 4 to 9, twenty scenarios | Thresholds met on visible and held-out scenarios | 4 weeks |
| M5 Model | Data generation, fine-tuning of three candidates, selection | Model threshold met on held-out descriptions | 4 weeks |
| M6 Pilot | Offline installation on a build server with no internet access. One AMO internal application generated, packaged and deployed on a second server | A consultant generates and keeps a first version | 3 weeks |

Total: about 19 weeks of work (estimate). With a start in mid-November 2026 and the Christmas break, M0 to M4 end around early March 2027 (estimate). M5 and M6 then sit inside the apprenticeship Employer Project, which runs from 24/03/2027 to 09/06/2027.

## Success metrics

The product is judged on time saved on real K2 projects, and the factory on the share of its output that passes checks it has never seen. Targets are proposals until a baseline exists.

| Subject | Metric | Proposed target | Measured by |
| --- | --- | --- | --- |
| Product | Time from description to a package ready to deploy | Under 30 minutes | Generation log |
| Product | Generated components still in use at the end of the project | 70% or more | Review at project close |
| Product | Days saved per K2 project | To set once AMO supplies the baseline | Project timesheets |
| Model | Held-out descriptions that deploy and pass their checks | 85% or more | Evaluation run |
| Factory | Checks passed on held-out scenarios per release | 90% or more | Evaluation run |
| Factory | Failures found after a release (escape rate) | Falling release after release | Issue log |
| Factory | Cost in tokens per accepted change | Tracked from the first loop | Loop logs |
| Factory | Changes rejected by the reviewer agent | Tracked from the first loop | Loop logs |
| Adoption | AMO K2 projects started with the product | 2 in the six months after the pilot | Project records |

## Sources

Pages and search extracts consulted on 11/11/2026 and 12/11/2026. Items marked as estimates, proposals or AMO assessments in the text are not sourced.

**Nintex K2 platform**

- [Design-time (Authoring) APIs and Services, K2 5.9 developer reference](https://help.nintex.com/en-US/nintexautomation/devref/5.9/Content/Designtime/Design-time-APIs-Intro.htm)
- [About Authoring SmartObjects, K2 5.9](https://help.nintex.com/en-US/nintexautomation/devref/5.9/Content/Designtime/SmO-Authoring.html)
- [About Authoring SmartForms, K2 5.9](https://help.nintex.com/en-US/nintexautomation/devref/5.9/Content/Forms/FormsAPIs.htm)
- [Generating Forms and Views with C#, K2 5.4](https://help.nintex.com/en-US/k2five/devref/5.4/Content/Forms/FormsSamples.htm) (search extract)
- [Deploy K2 Packages Using PowerShell](https://help.nintex.com/en-us/k2blackpearl/userguide/4.7/Content/PackageAndDeploy/Powershell_Automated_Deployment.html) (search extract)
- [Now Available: Nintex Automation K2 (5.9.1)](https://community.nintex.com/news-18/now-available-nintex-automation-k2-5-9-1-73969) (search extract)
- [New at Nintex Q2 2026](https://www.nintex.com/blog/new-at-nintex-q2-2026-agentic-orchestration-built-in-ai-and-a-more-unified-platform/) (search extract)
- [Nintex Automation K2 Release 5.9.1 webinar](https://www.nintex.com/resources/nintex-automation-k2-release-5-9-1/) (search extract)
- [Nintex Unveils New Generative AI Capabilities, Business Wire, 08/04/2025](https://www.businesswire.com/news/home/20250408112037/en) (search extract)
- [AMO Consultancy: Nintex Automation K2 5.9.1 release](https://www.amoconsultancy.com/nintex-automation-k2-5-9-1-release/) (search extract)

* [Generating Forms and Views with C#, K2 Five 5.6](https://help.nintex.com/en-us/k2five/devref/5.6/Content/Forms/FormsSamples.htm)
* [Authoring SmartObjects with code, K2 Five 5.4](https://help.nintex.com/en-US/k2five/devref/5.4/Content/Designtime/SmO-Create.html)
* [SmartObjects authoring sample, K2Documentation on GitHub](https://github.com/K2Documentation/K2Documentation.Samples.SmartObjects.Authoring) (README only)
* [Create K2 Packages using PowerShell, K2 Five 5.6](https://help.nintex.com/en-US/k2five/userguide/5.6/Content/PackageAndDeploy/CreatePackageUsingPowershell.htm)
* [Deploying K2 Packages using PowerShell, K2 Five 5.6](https://help.nintex.com/en-us/k2five/userguide/5.6/Content/PackageAndDeploy/Powershell-Automated-Deployment.html)
* [Nintex community: automate deployment using SourceCode.Deployment.Management](https://community.nintex.com/nintex-automation-k2-3/k2-five-automate-deployment-using-sourcecode-deployment-management-issue-11327)
* [Nintex community: export to SODX or publish SmartObject](https://community.nintex.com/archive-25/k2-export-to-sodx-or-publish-smartobject-42963)

**Software factory practice**

- [StrongDM AI: Software Factory](https://factory.strongdm.ai/) (search extract)
- [Simon Willison on the StrongDM Software Factory, 07/02/2026](https://simonwillison.net/2026/Feb/7/software-factory) (search extract)
- [The New Stack on held-out scenarios and escape rate](https://thenewstack.io/?p=22841529) (search extract)

**Local models and structured output**

- [Structured output with llama.cpp, Liquid AI documentation](https://docs.liquid.ai/deployment/on-device/llama-cpp/structured-output.md) (search extract)
- [SLOT: Structuring the Output of Large Language Models, arXiv 2505.04016](https://arxiv.org/html/2505.04016v1) (search extract)
- [account-intelligence-7b-v1 model card, Hugging Face](https://huggingface.co/jgeiser/account-intelligence-7b-v1) (search extract)
- [Valid JSON, Wrong Answer, code repository](https://github.com/validjson/valid-json-wrong-answer) (search extract)
- [Best Open-Weight LLMs 2026, Sysart](https://sysart.consulting/insights/best-open-weight-llms-2026/) (search extract)
- [Best Open-Source LLMs in 2026, AceCloud](https://acecloud.ai/blog/best-open-source-llms/) (search extract)
- [Zhipu AI releases GLM-5.2, DataNorth](https://datanorth.ai/news/zhipu-ai-releases-glm-5-2) (search extract)

* [Ministral 3 model family, LM Studio](https://www.lmstudio.ai/models/ministral) (search extract)
* [Best Local LLM by VRAM, VDF](https://vdf.ai/blog/best-local-llm-by-vram/) and [Best Small Language Models, VDF](https://vdf.ai/blog/best-small-language-models/) (search extracts)
* [The Structured Output Benchmark, arXiv 2604.25359](https://arxiv.org/html/2604.25359v1) (search extract)
* [DB-GPT-Hub: benchmarking text-to-SQL, arXiv 2406.11434](https://arxiv.org/pdf/2406.11434) (search extract)
* [Fine-tuning for Better Few Shot Prompting, arXiv 2508.04063](https://arxiv.org/pdf/2508.04063) (search extract)
* [Running LLMs on CPU in 2026, DEV Community](https://dev.to/manoir_yantai_f22f01340f0/-running-llms-on-cpu-in-2026-real-benchmarks-from-a-4-core-xeon-server-a-4-57c6) (search extract)
* [CPU-only deployment, Aspose.LLM documentation](https://docs.aspose.com/llm/net/use-cases/cpu-only-deployment/) (search extract)

**Internal**

- AMO K2 AI demo build log, October to November 2026
- Founders and Coders progress audit, 21/10/2026 (Employer Project dates)
