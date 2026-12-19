# FIX-044 runtime model name settings

** Branch**: `FIX-044-runtime-model-name-settings` | **Date**: 2026-06-23 | ** Specification**: [spec.md](./spec.md)
**Input data**: specification from `/specs/FIX-044-runtime-model-name-settings/spec.md`

## Summary

Fix observability mismatch: runtime must record configured `LiteLlmProviderSettings.Model` in `ChatSessionAiRuns.ModelName` and `LiteLlmStreamRequest.Model` before Debug Panellogging. Do not change prompt contract, provider payload selection, calendar or parsing behavior.

## Technical context

**Language/version**: C# / .NET 8
**Basic dependencies**: ASP.NET Core MVC, EF Core, LiteLLM streaming client, Playwright UI tests
**Warehouse**: existing MS SQL/EF Core entities, no schema changes
**Testing**: xUnit/FluentAssertions for `Portal.Tests`; Playwright for `Portal.UiTests` diagnostic trace
**Target platform**: ASP.NET Core web application
**Type of project**: ASP.NET Core MVC modular monolith
**Productivity objectives**: no special performance goals; one additional settings resolve per LLM turn is acceptable
**Limitations**: keep scope limited to model-name diagnostics
**Scale/volume**: `ChatOrchestrationService`, focused tests, FIX docs/backlog

## Constitutional review

- **Architecture of MVC/Razor**: PASS - no new UI architecture.
- **BRD Product.Name counted**: PASS - improves AI runtime diagnostics.
- **Feature Backlog item selected**: PASS - related `FB-008`, `FB-049`, `FB-053`.
- **Feature Backlog Closeout Planned**: NOT APPLICABLE.
- **Bug Backlog item selected for bugfix**: PASS - `docs/Bug-Backlog.md` item `FIX-044`.
- **Spec/branch naming complies with FB/FIX rule n**: PASS - `FIX-044-runtime-model-name-settings`.
- **Dedicated git branch created for bugfix**: PASS - current branch `FIX-044-runtime-model-name-settings`.
- **Final commit for bugfix scheduled**: PASS - `fix(FIX-044): runtime model name settings`.
- **MVP/US market/out-of-scope checked**: PASS.
- **UI/navigation agreed to plan**: PASS - no UI layout/navigation changes.
- **Visual style of INSPINIA/Bootstrap/Font Awesome saved**: PASS.
- **Portal UI Conventions Complied with**: NOT APPLICABLE.
- **UILib examples reviewed for UI/navigation**: NOT APPLICABLE.
- **UI tests for UI changes scheduled**: NOT APPLICABLE; diagnostic UI trace planned for bugfix.
- **Pre-fix UI reproduction for bugfix executed/planned**: PASS - `Portal.UiTests/FIX-044-runtime-model-name-settings.cs`.
- **Post-fix UI regression scheduled for bugfix**: PASS - same test.
- **Playwright browser-launch contract saved**: PASS - test uses `UiBrowserLauncher`.
- **No accidental complication/distributed components**: PASS.
- **Security/config/data Rules Complied with**: PASS - no secrets, no new config.
- **`.env.example` Updated for New Connections/Integrations**: NOT APPLICABLE.
- **Database Project: Source of Truth for Schema**: NOT APPLICABLE.
- **Business settings/tariffs are stored in the database**: NOT APPLICABLE for this config-backed resolver.
- **Schema sync with remote target database planned**: NOT APPLICABLE.
- **EF Core Models and Database Project aligned**: NOT APPLICABLE.
- **Logging and error handling planned**: PASS - existing debug logs corrected.
- **Runtime service debug panel applied correctly**: PASS - persistent Session Debug Panel only.
- **Tests/tests added or scheduled**: PASS.
- **Documentation and specifications in Russian**: PASS.

## Structure of the project

### Documentation of this feature

```text
specs/FIX-044-runtime-model-name-settings/
├── spec.md
├── plan.md
├── quickstart.md
└── tasks.md
```

### Source code from the repository root

```text
Portal/Services/ChatAi/ChatOrchestrationService.cs
Portal.Tests/ChatAi/ChatOrchestrationStreamingTests.cs
Portal.UiTests/FIX-044-runtime-model-name-settings.cs
docs/Bug-Backlog.md
```

**Decision on structure**: The fix remains in ChatAi orchestration boundary, where AI run metadata and LLM request debug entries are created.

## Phase 0: Research

- Decision: use existing `ILiteLlmProviderSettingsResolver` instead of duplicating config lookup.
- Decision: resolve model name before creating `ChatSessionAiRun` and before request debug logging.
- Decision: no Database changes; existing run/debug rows receive corrected values going forward.

## Phase 1: Design

**Data model**: no schema/model changes.

**Contracts**: no public API changes. Internal constructor accepts resolver dependency.

**Quick start/checkout**: see [quickstart.md](./quickstart.md).

**Backlog closeout**: not applicable.

**Agent context**: no AGENTS update required for this narrow bugfix.

## Tracking complexity

| Violation | Why? | Why a simpler option was rejected |
|-----------|--------------|----------------------------------------|
| None | N/A | N/A |
