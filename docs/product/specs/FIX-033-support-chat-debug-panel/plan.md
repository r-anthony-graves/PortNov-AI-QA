# FIX-033 Support chat debug panel diagnostics

** Branch**: `FIX-033-support-chat-debug-panel` | **Date**: 2026-06-14 | ** Specification**: `specs/FIX-033-support-chat-debug-panel/spec.md`
**Input data**: owner request to add Debug Panel diagnostics after RAG answer still reports missing tools.

## Summary

Add sanitized support-chat runtime diagnostics to the existing FB-038 Debug Panel through `IServiceDebugMessageSink`. Emit messages at request acceptance, provider request preparation, provider completion and provider failure paths, without changing LiteLLM payload behavior.

## Technical context

**Language/version**: C# / .NET 8
**Basic dependencies**: ASP.NET Core MVC, Razor Views, SignalR Debug Panel, Serilog, Bootstrap/INSPINIA, Font Awesome
**Warehouse**: no Database changes; existing Debug Panel in-memory buffer only
**Testing**: xUnit `Portal.Tests`, Playwright `Portal.UiTests`
**Target platform**: ASP.NET Core web application
**Type of project**: ASP.NET Core MVC modular monolith
**Productivity objectives**: low overhead; capped message/detail sizes already enforced by Debug Panel store
**Limitations**: no secrets, no raw current-page HTML, no raw user prompt, no DB persistence
**Scale/volume**: one support-chat service, resolver metadata, tests and Spec Kit docs

## Constitutional review

- **Architecture of MVC/Razor**: PASS, reuse existing service and view component.
- **BRD Product.Name counted**: PASS, support/RAG troubleshooting.
- **Feature Backlog item selected**: PASS, related `FB-046` and `FB-038`.
- **Feature Backlog Closeout Planned**: NOT APPLICABLE.
- **Bug Backlog item selected for bugfix**: PASS, `FIX-033`.
- **Spec/branch naming complies with FB/FIX rule n**: PASS, `FIX-033-support-chat-debug-panel`.
- **Dedicated git branch created for bugfix**: PASS, current branch is `FIX-033-support-chat-debug-panel`.
- **Final commit for bugfix scheduled**: PASS, `fix(FIX-033): support-chat-debug-panel`.
- **MVP/US market/out-of-scope checked**: PASS.
- **UI/navigation agreed to plan**: PASS, owner requested Debug Panel.
- **Visual style of INSPINIA/Bootstrap/Font Awesome saved**: PASS, no new UI component.
- **Portal UI Conventions Complied with**: PASS, existing Debug Panel pattern.
- **UILib examples reviewed for UI/navigation**: NOT APPLICABLE, no new UI pattern.
- **UI tests for UI changes scheduled**: PASS, `Portal.UiTests/FIX-033-support-chat-debug-panel.cs`.
- **Pre-fix UI reproduction for bugfix executed/planned**: PASS, fail on missing Debug Panel support-chat diagnostic.
- **Post-fix UI regression scheduled for bugfix**: PASS, same filter.
- **Playwright browser-launch contract saved**: PASS, use `UiBrowserLauncher`.
- **No accidental complication/distributed components**: PASS.
- **Security/config/data Rules Complied with**: PASS, sanitized details only.
- **`.env.example` Updated for New Connections/Integrations**: NOT APPLICABLE.
- **Database Project: Source of Truth for Schema**: NOT APPLICABLE.
- **Business settings/tariffs are stored in the database**: NOT APPLICABLE.
- **Schema sync with remote target database planned**: NOT APPLICABLE.
- **EF Core Models and Database Project aligned**: NOT APPLICABLE.
- **Logging and error handling planned**: PASS.
- **Runtime service debug panel applied correctly**: PASS, existing FB-038 sink/live updates/runtime-only.
- **Tests/tests added or scheduled**: PASS.
- **Documentation and specifications in Russian**: PASS.

## Structure of the project

```text
Portal/Services/SupportChat/
Portal/Services/Diagnostics/
Portal.Tests/SupportChat/
Portal.UiTests/FIX-033-support-chat-debug-panel.cs
specs/FIX-033-support-chat-debug-panel/
```

**Decision on structure**: keep diagnostics close to support-chat runtime; no new controller/view.

## Phase 0: Research

- Existing Debug Panel sink already enforces login pattern, runtime-only storage, detail caps and SignalR updates.
- Support chat stream can emit request-prepared diagnostics before provider response, so UI test does not depend on LiteLLM success.

## Phase 1: Design

**Data model**: add non-persisted `BotOptions.ApiKeySource` metadata only.

**Contracts**: no public route changes. Debug Panel message source `SupportChat`; details include endpoint/model/key-source/tools/vector-store/counts/status.

**Quick start/checkout**: see `quickstart.md`.

**Backlog closeout**: close `FIX-033` after pre/post UI trace, backend tests, build, no-secret check and commit.

**Agent context**: update `AGENTS.md` to this plan path.
