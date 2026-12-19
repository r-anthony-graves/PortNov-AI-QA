# FIX-030 Support chat session history

** Branch**: `FIX-030-support-chat-session-history` | **Date**: 2026-06-14 | ** Specification**: `specs/FIX-030-support-chat-session-history/spec.md`  
**Input data**: owner bug report and existing FB-045/FB-046 support chat implementation.

## Summary

Persist the floating support chat transcript in browser `sessionStorage`, scoped by authenticated user key and bounded to the current session. Restore messages on every authorized Portal page before building `HistoryJson`, while keeping the existing widget markup, SSE flow and backend contracts.

## Technical context

**Language/version**: JavaScript, Razor, C# / .NET 8  
**Basic dependencies**: ASP.NET Core MVC/Razor, jQuery, Playwright, Bootstrap/INSPINIA  
**Warehouse**: browser `sessionStorage`; no DB persistence  
**Testing**: `Portal.UiTests` with shared `UiBrowserLauncher`; focused `dotnet build Portal/Portal.csproj --no-restore`  
**Target platform**: ASP.NET Core MVC  
**Type of project**: modular monolith  
**Productivity objectives**: bounded session transcript restore without network calls  
**Limitations**: no Database project changes, no localStorage long-term persistence, no direct browser-to-LiteLLM call, no transcript logging  
**Scale/volume**: support chat widget JS plus optional Razor data attribute for user-scoped storage key

## Constitutional review

- **Architecture of MVC/Razor**: PASS, scoped shared widget/static asset change.
- **BRD Product.Name counted**: PASS, preserves support chat context for MVP user assistance.
- **Feature Backlog item selected**: NOT APPLICABLE, bugfix linked to `FB-045`/`FB-046`.
- **Feature Backlog Closeout Planned**: NOT APPLICABLE.
- **Bug Backlog item selected for bugfix**: PASS, `FIX-030`.
- **Spec/branch naming complies with FB/FIX rule n**: PASS, `FIX-030-support-chat-session-history`.
- **Dedicated git branch created for bugfix**: PASS.
- **Final commit for bugfix scheduled**: PASS, `fix(FIX-030): support-chat-session-history`.
- **MVP/US market/out-of-scope checked**: PASS.
- **UI/navigation agreed to plan**: PASS, no visual/navigation changes.
- **Visual style of INSPINIA/Bootstrap/Font Awesome saved**: PASS.
- **Portal UI Conventions Complied with**: NOT APPLICABLE.
- **UILib examples reviewed for UI/navigation**: PASS, existing `UILib/chat_view.html` reference remains applicable.
- **UI tests for UI changes scheduled**: PASS, `Portal.UiTests/FIX-030-support-chat-session-history.cs`.
- **Pre-fix UI reproduction for bugfix executed/planned**: PASS, expected fail before JS/Razor change.
- **Post-fix UI regression scheduled for bugfix**: PASS, same filter after fix.
- **Playwright browser-launch contract saved**: PASS, test uses `UiBrowserLauncher`.
- **No accidental complication/distributed components**: PASS.
- **Security/config/data Rules Complied with**: PASS, no server-side transcript persistence/logging.
- **`.env.example` Updated for New Connections/Integrations**: NOT APPLICABLE.
- **Database Project: Source of Truth for Schema**: NOT APPLICABLE.
- **Business settings/tariffs are stored in the database**: NOT APPLICABLE.
- **Schema sync with remote target database planned**: NOT APPLICABLE.
- **EF Core Models and Database Project aligned**: NOT APPLICABLE.
- **Logging and error handling planned**: PASS, no raw transcript logs.
- **Runtime service debug panel applied correctly**: NOT APPLICABLE.
- **Tests/tests added or scheduled**: PASS.
- **Documentation and specifications in Russian**: PASS.

## Structure of the project

### Documentation of this feature

```text
specs/FIX-030-support-chat-session-history/
├── spec.md
├── plan.md
├── quickstart.md
└── tasks.md
```

### Source code

```text
Portal/Views/Shared/_SupportChatWidget.cshtml
Portal/wwwroot/js/script.js
Portal.UiTests/FIX-030-support-chat-session-history.cs
docs/Bug-Backlog.md
```

**Decision on structure**: keep history client-side in current browser session; use Razor only to scope storage by authenticated user id.

## Phase 0: Research

- Root cause: support chat messages are appended to DOM only; full-page navigation destroys DOM and next page starts empty.
- Decision: use `sessionStorage`, not `localStorage`, to match "current session" and avoid post-session persistence.
- Decision: scope storage key by authenticated user id emitted as a non-secret widget data attribute.
- Safety: store only bounded role/text/status/timestamp entries; do not log transcript.

## Phase 1: Design

**Data model**: no server-side model changes; client transcript item: `{ role, text, status, createdAtUtc }`.

**Contracts**:
- Restore messages on document ready when support chat widget exists.
- Persist only `user`/`support` messages with useful text and final/recoverable statuses.
- Keep provider `HistoryJson` generated from DOM so restored messages naturally flow into existing backend contract.
- If storage parsing/access fails, remove/ignore bad state and keep widget usable.

**Quick start/checkout**: see `quickstart.md`.

**Backlog closeout**: Bug Backlog `FIX-030` closes only after pre/post UI trace, build, launch contract check and commit.

**Agent context**: update `AGENTS.md` to reference this plan while active.
