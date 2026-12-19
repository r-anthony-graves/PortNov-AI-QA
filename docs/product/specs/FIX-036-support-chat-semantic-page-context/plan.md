# FIX-036 Support chat semantic page context

** Branch**: `FIX-036-support-chat-semantic-page-context` | **Date**: 2026-06-14 | ** Specification**: `specs/FIX-036-support-chat-semantic-page-context/spec.md`
**Input data**: owner request to implement option 3 semantic current-page context and Debug Panel outgoing/incoming message viewing.

## Summary

Replace raw/full current-page context with a compact semantic snapshot of visible UI facts, send it as an optional provider system block, keep top-level `current_page` omitted, and expose bounded outgoing/incoming provider messages in Debug Panel for diagnostics.

## Technical context

**Language/version**: C# / .NET 8, JavaScript support-chat client
**Basic dependencies**: ASP.NET Core MVC, SignalR Debug Panel, Serilog, xUnit, Playwright, Bootstrap/INSPINIA
**Warehouse**: no Database changes; Debug Panel runtime memory only
**Testing**: xUnit `Portal.Tests`, Playwright `Portal.UiTests`
**Target platform**: ASP.NET Core web application
**Type of project**: ASP.NET Core MVC modular monolith
**Productivity objectives**: reduce provider prompt bytes vs raw HTML; bounded semantic snapshot and debug payload snippets
**Limitations**: preserve endpoint/model/tools/vector store/key handling; no raw page HTML/API keys in Debug Panel
**Scale/volume**: support-chat browser snapshot builder, request builder, prompt diagnostics, Debug Panel detail formatting/storage and tests

## Constitutional review

- **Architecture of MVC/Razor**: PASS, service/client/debug-panel updates only.
- **BRD Product.Name counted**: PASS, support/RAG troubleshooting.
- **Feature Backlog item selected**: PASS, related `FB-046` and `FB-038`.
- **Feature Backlog Closeout Planned**: NOT APPLICABLE.
- **Bug Backlog item selected for bugfix**: PASS, `FIX-036`.
- **Spec/branch naming complies with FB/FIX rule n**: PASS, `FIX-036-support-chat-semantic-page-context`.
- **Dedicated git branch created for bugfix**: PASS, current branch is `FIX-036-support-chat-semantic-page-context`.
- **Final commit for bugfix scheduled**: PASS, `fix(FIX-036): support-chat-semantic-page-context`.
- **MVP/US market/out-of-scope checked**: PASS.
- **UI/navigation agreed to plan**: PASS, owner selected option 3 and no new navigation.
- **Visual style of INSPINIA/Bootstrap/Font Awesome saved**: PASS, existing Debug Panel details only.
- **Portal UI Conventions Complied with**: PASS, no new confirmation/notification/tabs; existing Debug Panel pattern retained.
- **UILib examples reviewed for UI/navigation**: NOT APPLICABLE, no new UI/navigation pattern.
- **UI tests for UI changes scheduled**: PASS, `Portal.UiTests/FIX-036-support-chat-semantic-page-context.cs`.
- **Pre-fix UI reproduction for bugfix executed/planned**: PASS, expected fail before production change.
- **Post-fix UI regression scheduled for bugfix**: PASS, same filter.
- **Playwright browser-launch contract saved**: PASS, use `UiBrowserLauncher`.
- **No accidental complication/distributed components**: PASS.
- **Security/config/data Rules Complied with**: PASS, bounded sanitized debug/runtime-only.
- **`.env.example` Updated for New Connections/Integrations**: NOT APPLICABLE.
- **Database Project: Source of Truth for Schema**: NOT APPLICABLE.
- **Business settings/tariffs are stored in the database**: NOT APPLICABLE.
- **Schema sync with remote target database planned**: NOT APPLICABLE.
- **EF Core Models and Database Project aligned**: NOT APPLICABLE.
- **Logging and error handling planned**: PASS.
- **Runtime service debug panel applied correctly**: PASS, sanitized runtime-only details.
- **Tests/tests added or scheduled**: PASS.
- **Documentation and specifications in Russian**: PASS.

## Structure of the project

```text
Portal/wwwroot/js/script.js
Portal/wwwroot/css/style.css
Portal/Views/Shared/Components/ServiceDebugPanel/Default.cshtml
Portal/Services/Diagnostics/ServiceDebugMessageStore.cs
Portal/Services/SupportChat/
Portal.Tests/Diagnostics/FB038_ServiceDebugPanelTests.cs
Portal.Tests/SupportChat/FB046_SupportChatRagTests.cs
Portal.UiTests/FIX-036-support-chat-semantic-page-context.cs
specs/FIX-036-support-chat-semantic-page-context/
```

**Decision on structure**: keep semantic page snapshot in existing support-chat client/service flow; no new service boundary or config.

## Phase 0: Research

- Current client sends cloned HTML via `CurrentPage`; FIX-035 then omits it from provider request.
- Browser-side semantic extraction can remove support chat/debug panel/script/style/hidden fields before data leaves the page and keep existing backend sanitizer as defense-in-depth.
- Provider request should add a second system message only when semantic snapshot is non-empty; top-level `current_page` remains null.
- Debug Panel currently has bounded details and can render multiline values if CSS preserves whitespace; increase detail value cap only enough for bounded payload snippets.

## Phase 1: Design

**Data model**: no persisted models. `SupportChatCurrentPageSanitizationResult` may expose semantic snapshot length/content. `SupportBotRequest.CurrentPage` remains nullable and null in service-created requests.

**Contracts**: browser `CurrentPage` field carries semantic text snapshot; provider `messages` includes system prompt, optional current-page semantic system block, bounded history, current user message; `tools` unchanged.

**Quick start/checkout**: see `quickstart.md`.

**Backlog closeout**: close `FIX-036` after pre/post UI trace, backend tests, build, no-secret check and commit.

**Agent context**: `AGENTS.md` points to this plan.
