# FIX-094 Remove prompt section version

** Branch**: `FIX-094-remove-prompt-section-version` | **Date**: 2026-08-14 | ** Specification**: `specs/FIX-094-remove-prompt-section-version/spec.md`  
**Input data**: specification from `specs/FIX-094-remove-prompt-section-version/spec.md`

## Summary

Remove unsupported prompt-section version marker from runtime parser, runtime state context, tests and prompt contract documentation while preserving all supported machine-readable declarations.

## Technical context

**Language/version**: C# / .NET 8  
**Basic dependencies**: ASP.NET Core MVC, EF Core, xUnit, FluentAssertions, Playwright UI tests  
**Warehouse**: no schema/data model changes; existing stored prompt text remains compatible because unknown JSON properties are ignored  
**Testing**: `Portal.Tests`, `Portal.UiTests`, project builds  
**Target platform**: ASP.NET Core web application  
**Type of project**: ASP.NET Core MVC modular monolith  
**Productivity objectives**: no special requirements  
**Limitations**: keep FB-053 runtime envelope and server action contracts stable; do not introduce prompt-section versioning replacement  
**Scale/volume**: small runtime contract cleanup plus docs/tests

## Constitutional review

- **Architecture of MVC/Razor**: PASS - production UI unchanged; runtime service cleanup only.
- **BRD Product.Name counted**: PASS - keeps MVP prompt configuration simpler and less misleading.
- **Feature Backlog item selected**: PASS - related `FB-053: Single prompt orchestration`.
- **Feature Backlog Closeout Planned**: NOT APPLICABLE.
- **Bug Backlog item selected for bugfix**: PASS - `docs/Bug-Backlog.md` item `FIX-094`.
- **Spec/branch naming complies with FB/FIX rule n**: PASS - `FIX-094-remove-prompt-section-version`.
- **Dedicated git branch created for bugfix**: PASS - current branch `FIX-094-remove-prompt-section-version`.
- **Final commit for bugfix scheduled**: PASS - `fix(FIX-094): remove prompt section version`, stage only fix files.
- **MVP/US market/out-of-scope checked**: PASS.
- **UI/navigation agreed to plan**: PASS - no UI change; nearest diagnostic trace selected.
- **Visual style of INSPINIA/Bootstrap/Font Awesome saved**: NOT APPLICABLE.
- **Portal UI Conventions Complied with**: NOT APPLICABLE.
- **UILib examples reviewed for UI/navigation**: NOT APPLICABLE.
- **UI tests for UI changes scheduled**: NOT APPLICABLE; diagnostic UI test planned for bugfix process.
- **Pre-fix UI reproduction for bugfix executed/planned**: PASS - `Portal.UiTests/FIX-094-remove-prompt-section-version.cs`, filter `FullyQualifiedName~FIX_094_remove_prompt_section_version`.
- **Post-fix UI regression scheduled for bugfix**: PASS - same diagnostic filter.
- **Playwright browser-launch contract saved**: PASS - test uses `UiBrowserLauncher`.
- **No accidental complication/distributed components**: PASS.
- **Security/config/data Rules Complied with**: PASS - no secrets/config/schema changes.
- **`.env.example` Updated for New Connections/Integrations**: NOT APPLICABLE.
- **Database Project: Source of Truth for Schema**: NOT APPLICABLE.
- **Database project does not include environment-specific SQL security bindings**: NOT APPLICABLE.
- **SSDT/MSBuild check selected correctly**: NOT APPLICABLE - no Database project/full-solution schema change.
- **Business settings/tariffs are stored in the database**: NOT APPLICABLE.
- **Schema sync with remote target database planned**: NOT APPLICABLE.
- **EF Core Models and Database Project aligned**: NOT APPLICABLE.
- **Logging and error handling planned**: PASS - no new logging needed.
- **Runtime service debug panel applied correctly**: NOT APPLICABLE.
- **Tests/tests added or scheduled**: PASS.
- **Documentation and specifications in Russian**: PASS.

## Structure of the project

### Documentation of this feature

```text
specs/FIX-094-remove-prompt-section-version/
├── spec.md
├── plan.md
├── quickstart.md
└── tasks.md
```

### Source code from the repository root

```text
Portal/Services/ChatAi/
├── ChatRuntimePromptDeclarationParser.cs
└── ChatRuntimePromptContractBuilder.cs

Portal.Tests/ChatAi/
Portal.UiTests/FIX-094-remove-prompt-section-version.cs
docs/
```

**Decision on structure**: keep the existing parser/builder types; remove only the unsupported version field and update focused tests/docs.

## Phase 0: Research

- No unresolved technical alternatives. Existing parser already ignores unsupported JSON properties except explicitly parsing `prompt_section_version`.
- No UI/navigation alternative. UI diagnostic is process evidence only.
- No Database/schema uncertainty.

## Phase 1: Design

**Data model**: runtime record `MachineReadablePromptDeclarations` drops `PromptSectionVersion`. No EF/Database model change.  
**Contracts**: `prompt_declarations` JSON emitted to the model excludes version marker; supported server declarations remain unchanged.  
**Quick start/checkout**: see `quickstart.md`; run pre-fix UI diagnostic, implement, focused backend tests, builds, post-fix UI diagnostic, no-schema scan.  
**Backlog closeout**: close `FIX-094` only after recorded checks and commit.  
**Agent context**: update `AGENTS.md` plan pointer to this plan.

## Tracking complexity

| Violation | Why? | Why a simpler option was rejected |
|-----------|--------------|----------------------------------------|
| No. | Not applicable. | Not applicable. |
