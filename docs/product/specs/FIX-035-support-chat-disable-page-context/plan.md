# FIX-035 Support chat disable page context

** Branch**: `FIX-035-support-chat-disable-page-context` | **Date**: 2026-06-14 | ** Specification**: `specs/FIX-035-support-chat-disable-page-context/spec.md`
**Input data**: owner request to temporarily disable current page content in support-chat model context because RAG still refuses `What is the secret phrase?`.

## Summary

Temporarily keep browser page snapshot intake/sanitization for diagnostics, but do not pass page HTML to LiteLLM provider messages or top-level `current_page`. Update support prompt and Debug Panel metadata to make provider page-context state explicit.

## Technical context

**Language/version**: C# / .NET 8, JavaScript support-chat client remains unchanged
**Basic dependencies**: ASP.NET Core MVC, SignalR Debug Panel, Serilog, xUnit, Playwright
**Warehouse**: no Database changes; Debug Panel runtime memory only
**Testing**: xUnit `Portal.Tests`, Playwright `Portal.UiTests`
**Target platform**: ASP.NET Core web application
**Type of project**: ASP.NET Core MVC modular monolith
**Productivity objectives**: fewer provider prompt bytes; no additional runtime overhead
**Limitations**: preserve endpoint/model/tools/vector store/key handling; no raw page HTML in diagnostics
**Scale/volume**: support-chat provider request builder, prompt builder, diagnostics, tests and Spec Kit docs

## Constitutional review

- **Architecture of MVC/Razor**: PASS, service-only request shaping plus existing Debug Panel.
- **BRD Product.Name counted**: PASS, support/RAG troubleshooting.
- **Feature Backlog item selected**: PASS, related `FB-046` and `FB-038`.
- **Feature Backlog Closeout Planned**: NOT APPLICABLE.
- **Bug Backlog item selected for bugfix**: PASS, `FIX-035`.
- **Spec/branch naming complies with FB/FIX rule n**: PASS, `FIX-035-support-chat-disable-page-context`.
- **Dedicated git branch created for bugfix**: PASS, current branch is `FIX-035-support-chat-disable-page-context`.
- **Final commit for bugfix scheduled**: PASS, `fix(FIX-035): support-chat-disable-page-context`.
- **MVP/US market/out-of-scope checked**: PASS.
- **UI/navigation agreed to plan**: PASS, no new UI control; owner requested diagnostic behavior.
- **Visual style of INSPINIA/Bootstrap/Font Awesome saved**: NOT APPLICABLE.
- **Portal UI Conventions Complied with**: NOT APPLICABLE.
- **UILib examples reviewed for UI/navigation**: NOT APPLICABLE, no new UI pattern.
- **UI tests for UI changes scheduled**: PASS, Debug Panel trace in `Portal.UiTests/FIX-035-support-chat-disable-page-context.cs`.
- **Pre-fix UI reproduction for bugfix executed/planned**: PASS, fail on current page provider context enabled/flags absent.
- **Post-fix UI regression scheduled for bugfix**: PASS, same filter.
- **Playwright browser-launch contract saved**: PASS, use `UiBrowserLauncher`.
- **No accidental complication/distributed components**: PASS.
- **Security/config/data Rules Complied with**: PASS, sanitizer retained and provider page HTML omitted.
- **`.env.example` Updated for New Connections/Integrations**: NOT APPLICABLE.
- **Database Project: Source of Truth for Schema**: NOT APPLICABLE.
- **Business settings/tariffs are stored in the database**: NOT APPLICABLE.
- **Schema sync with remote target database planned**: NOT APPLICABLE.
- **EF Core Models and Database Project aligned**: NOT APPLICABLE.
- **Logging and error handling planned**: PASS.
- **Runtime service debug panel applied correctly**: PASS, sanitized flags only.
- **Tests/tests added or scheduled**: PASS.
- **Documentation and specifications in Russian**: PASS.

## Structure of the project

```text
Portal/Services/SupportChat/
Portal/Services/Diagnostics/ServiceDebugMessageStore.cs
Portal.Tests/SupportChat/FB046_SupportChatRagTests.cs
Portal.Tests/Diagnostics/FB038_ServiceDebugPanelTests.cs
Portal.UiTests/FIX-035-support-chat-disable-page-context.cs
specs/FIX-035-support-chat-disable-page-context/
```

**Decision on structure**: keep diagnostic toggle hardcoded as temporary request-shape behavior in support-chat service; no new config.

## Phase 0: Research

- Current implementation sends page HTML twice to provider: as system message and top-level `current_page`.
- `SupportBotStreamingClient` already ignores null JSON properties, so `current_page` can be omitted by making the request property nullable and setting it to null.
- Debug Panel already emits request-prepared diagnostics; add explicit provider page-context flags there.
- Debug Panel detail storage must keep enough fields for endpoint/model/tools/vector store plus provider page-context flags; increase detail cap from 12 to 16 and cover it with a backend test.

## Phase 1: Design

**Data model**: no persisted models. `SupportBotRequest.CurrentPage` becomes nullable provider DTO property.

**Contracts**: provider request continues to include `model`, `stream`, `messages`, `tools`; `current_page` omitted while diagnostic mode is active.

**Quick start/checkout**: see `quickstart.md`.

**Backlog closeout**: close `FIX-035` after pre/post UI trace, backend tests, build, no-secret check and commit.

**Agent context**: update `AGENTS.md` to this plan path.
