# FIX-095 Extraction rules reliability order

** Branch**: `FIX-095-extraction-rules-reliability-order` | **Date**: 2026-08-14 | ** Specification**: `specs/FIX-095-extraction-rules-reliability-order/spec.md`  
**Input data**: specification from `specs/FIX-095-extraction-rules-reliability-order/spec.md`

## Summary

Move extraction reliability instructions before machine-readable/structured JSON blocks in source sample prompt and existing `test` DB prompt bodies, preserving parser/runtime behavior and prompt JSON contents.

## Technical context

**Language/version**: C# / .NET 8  
**Basic dependencies**: ASP.NET Core MVC, EF Core, xUnit, Playwright UI tests, SQL Server/sqlcmd  
**Warehouse**: MS SQL prompt body text cleanup only; no schema changes  
**Testing**: `Portal.Tests`, `Portal.UiTests`, project builds, read-only SQL verification  
**Target platform**: ASP.NET Core web application  
**Type of project**: ASP.NET Core MVC modular monolith  
**Productivity objectives**: no special requirements  
**Limitations**: preserve `Dialog Settings` at the end, preserve JSON contents, do not change parser semantics  
**Scale/volume**: small prompt ordering cleanup plus DB text update

## Constitutional review

- **Architecture of MVC/Razor**: PASS - no production UI architecture changes.
- **BRD Product.Name counted**: PASS - supports reliable AI intake prompt authoring.
- **Feature Backlog item selected**: PASS - related `FB-053` and `FB-059`.
- **Feature Backlog Closeout Planned**: NOT APPLICABLE.
- **Bug Backlog item selected for bugfix**: PASS - `docs/Bug-Backlog.md` item `FIX-095`.
- **Spec/branch naming complies with FB/FIX rule n**: PASS - `FIX-095-extraction-rules-reliability-order`.
- **Dedicated git branch created for bugfix**: PASS - current branch `FIX-095-extraction-rules-reliability-order`.
- **Final commit for bugfix scheduled**: PASS - `fix(FIX-095): order extraction reliability rules`.
- **MVP/US market/out-of-scope checked**: PASS.
- **UI/navigation agreed to plan**: PASS - no UI layout change.
- **Visual style of INSPINIA/Bootstrap/Font Awesome saved**: NOT APPLICABLE.
- **Portal UI Conventions Complied with**: NOT APPLICABLE.
- **UILib examples reviewed for UI/navigation**: NOT APPLICABLE.
- **UI tests for UI changes scheduled**: NOT APPLICABLE; bugfix diagnostic UI trace planned.
- **Pre-fix UI reproduction for bugfix executed/planned**: PASS - `Portal.UiTests/FIX-095-extraction-rules-reliability-order.cs`.
- **Post-fix UI regression scheduled for bugfix**: PASS.
- **Playwright browser-launch contract saved**: PASS - test uses `UiBrowserLauncher`.
- **No accidental complication/distributed components**: PASS.
- **Security/config/data Rules Complied with**: PASS - no secrets/config changes.
- **`.env.example` Updated for New Connections/Integrations**: NOT APPLICABLE.
- **Database Project: Source of Truth for Schema**: NOT APPLICABLE - no schema changes.
- **Database project does not include environment-specific SQL security bindings**: NOT APPLICABLE.
- **SSDT/MSBuild check selected correctly**: NOT APPLICABLE - no Database project/full solution schema change.
- **Business settings/tariffs are stored in the database**: NOT APPLICABLE.
- **Schema sync with remote target database planned**: NOT APPLICABLE.
- **EF Core Models and Database Project aligned**: NOT APPLICABLE.
- **Logging and error handling planned**: PASS - SQL verification recorded in quickstart.
- **Runtime service debug panel applied correctly**: NOT APPLICABLE.
- **Tests/tests added or scheduled**: PASS.
- **Documentation and specifications in Russian**: PASS.

## Structure of the project

### Documentation of this feature

```text
specs/FIX-095-extraction-rules-reliability-order/
├── spec.md
├── plan.md
├── quickstart.md
└── tasks.md
```

### Source code from the repository root

```text
docs/sample_prompt.txt
Portal.Tests/Chats/FIX095_ExtractionRulesOrderingTests.cs
Portal.UiTests/FIX-095-extraction-rules-reliability-order.cs
```

**Decision on structure**: no production runtime code changes; prompt sample, tests and DB text cleanup only.

## Phase 0: Research

- Existing source seed templates do not contain `Reliability rules`; affected rich prompts are stored in DB rows.
- `test` DB pre-check found affected rows in `SystemPromptTemplates`, `ChatTemplates`, and Quick Setup snapshots.
- No parser/runtime change is required.

## Phase 1: Design

**Data model**: no model change.  
**Contracts**: prompt authoring convention only; structured JSON fields unchanged.  
**Quick start/checkout**: see `quickstart.md`; pre UI diagnostic, source sample/test update, local and remote DB cleanup, backend/build/UI verification.  
**Backlog closeout**: close `FIX-095` after checks and commit.  
**Agent context**: update `AGENTS.md` plan pointer.

## Tracking complexity

| Violation | Why? | Why a simpler option was rejected |
|-----------|--------------|----------------------------------------|
| No. | Not applicable. | Not applicable. |
