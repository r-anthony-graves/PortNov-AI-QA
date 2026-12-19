# FIX-034 Support chat debug clear

** Branch**: `FIX-034-support-chat-debug-clear` | **Date**: 2026-06-14 | ** Specification**: `specs/FIX-034-support-chat-debug-clear/spec.md`
**Input data**: owner request to add Debug Panel clear-history action and temporarily remove support prompt secret-refusal rule.

## Summary

Add a compact Debug Panel action that clears support-chat browser session history through existing client-side storage helpers, with confirmation and notification. Temporarily remove the broad `Never reveal...` sentence from the support-chat system prompt while preserving DOM sanitizer and no-secret diagnostics.

## Technical context

**Language/version**: C# / .NET 8, JavaScript/jQuery
**Basic dependencies**: ASP.NET Core MVC/Razor, Bootstrap/INSPINIA, Font Awesome, Playwright UI tests
**Warehouse**: browser `sessionStorage` only for support-chat history; no Database changes
**Testing**: xUnit `Portal.Tests`, Playwright `Portal.UiTests`
**Target platform**: ASP.NET Core web application
**Type of project**: ASP.NET Core MVC modular monolith
**Productivity objectives**: constant-time client clear for bounded 50-message session transcript
**Limitations**: no new framework, no backend persistence, keep Debug Panel runtime messages untouched
**Scale/volume**: one ViewComponent view, shared JS/CSS, prompt builder, tests and Spec Kit docs

## Constitutional review

- **Architecture of MVC/Razor**: PASS, reuse existing ViewComponent and shared JS.
- **BRD Product.Name counted**: PASS, support/RAG troubleshooting.
- **Feature Backlog item selected**: PASS, related `FB-045`, `FB-046`, `FB-038`.
- **Feature Backlog Closeout Planned**: NOT APPLICABLE.
- **Bug Backlog item selected for bugfix**: PASS, `FIX-034`.
- **Spec/branch naming complies with FB/FIX rule n**: PASS, `FIX-034-support-chat-debug-clear`.
- **Dedicated git branch created for bugfix**: PASS, current branch is `FIX-034-support-chat-debug-clear`.
- **Final commit for bugfix scheduled**: PASS, `fix(FIX-034): support-chat-debug-clear`.
- **MVP/US market/out-of-scope checked**: PASS.
- **UI/navigation agreed to plan**: PASS, owner requested Debug Panel button.
- **Visual style of INSPINIA/Bootstrap/Font Awesome saved**: PASS.
- **Portal UI Conventions Complied with**: PASS, confirmation dialog and notifications.
- **UILib examples reviewed for UI/navigation**: PASS, `UILib/buttons.html`, `UILib/chat_view.html`, `UILib/modal_window.html`, `UILib/notifications.html`.
- **UI tests for UI changes scheduled**: PASS, `Portal.UiTests/FIX-034-support-chat-debug-clear.cs`.
- **Pre-fix UI reproduction for bugfix executed/planned**: PASS, fail on absent clear-history button.
- **Post-fix UI regression scheduled for bugfix**: PASS, same filter.
- **Playwright browser-launch contract saved**: PASS, use `UiBrowserLauncher`.
- **No accidental complication/distributed components**: PASS.
- **Security/config/data Rules Complied with**: PASS, no backend secret exposure; sanitizer remains.
- **`.env.example` Updated for New Connections/Integrations**: NOT APPLICABLE.
- **Database Project: Source of Truth for Schema**: NOT APPLICABLE.
- **Business settings/tariffs are stored in the database**: NOT APPLICABLE.
- **Schema sync with remote target database planned**: NOT APPLICABLE.
- **EF Core Models and Database Project aligned**: NOT APPLICABLE.
- **Logging and error handling planned**: PASS.
- **Runtime service debug panel applied correctly**: PASS, existing Debug Panel as client control surface.
- **Tests/tests added or scheduled**: PASS.
- **Documentation and specifications in Russian**: PASS.

## Structure of the project

```text
Portal/Views/Shared/Components/ServiceDebugPanel/Default.cshtml
Portal/wwwroot/js/script.js
Portal/wwwroot/css/style.css
Portal/Services/SupportChat/SupportChatPromptBuilder.cs
Portal.Tests/SupportChat/FB046_SupportChatRagTests.cs
Portal.UiTests/FIX-034-support-chat-debug-clear.cs
specs/FIX-034-support-chat-debug-clear/
```

**Decision on structure**: keep the button in existing Debug Panel view and expose a tiny support-chat client API from existing widget script.

## Phase 0: Research

- Support-chat history is stored in `sessionStorage` under `portal.supportChat.history.v1.<userKey>`.
- Opening message has status `opening` and is intentionally not persisted or sent in `HistoryJson`.
- Debug Panel already has compact action button pattern and notification/copy JS.

## Phase 1: Design

**Data model**: no EF/domain models. Client storage key only.

**Contracts**: expose `window.PortalSupportChat.clearHistory()` returning boolean; Debug Panel button calls it after `window.Portal.confirm`.

**Quick start/checkout**: see `quickstart.md`.

**Backlog closeout**: close `FIX-034` after pre/post UI trace, backend tests, build, no-secret check and commit.

**Agent context**: update `AGENTS.md` to this plan path.
