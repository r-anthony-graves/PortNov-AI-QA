# FIX-031 Support chat opening message and scroll

** Branch**: `FIX-031-support-chat-opening-scroll` | **Date**: 2026-06-14 | ** Specification**: `specs/FIX-031-support-chat-opening-scroll/spec.md`
**Input data**: owner request for agreed opening chat text and automatic bottom scroll.

## Summary

Add a non-persisted opening support bubble to the existing floating support chat and centralize bottom-scroll behavior so open, history restore, message append and streaming updates keep the latest message visible. Preserve the existing small-chat layout, session history storage and backend submit/SSE contracts.

## Technical context

**Language/version**: JavaScript, C# / .NET 8
**Basic dependencies**: ASP.NET Core MVC/Razor, jQuery, Playwright, Bootstrap/INSPINIA
**Warehouse**: browser `sessionStorage` from FIX-030; opening message is excluded from storage
**Testing**: `Portal.UiTests` with shared `UiBrowserLauncher`; focused `dotnet build Portal/Portal.csproj --no-restore`
**Target platform**: ASP.NET Core MVC
**Type of project**: modular monolith
**Productivity objectives**: scroll updates must be lightweight and not add network calls
**Limitations**: no backend endpoint/model changes, no Database project changes, no new frontend framework, no transcript logging
**Scale/volume**: support chat JS and focused UI tests; adjacent UI tests may need expectation updates

## Constitutional review

- **Architecture of MVC/Razor**: PASS, scoped static asset/shared widget behavior change.
- **BRD Product.Name counted**: PASS, improves MVP support chat usability.
- **Feature Backlog item selected**: NOT APPLICABLE, bugfix linked to `FB-045`/`FB-046`.
- **Feature Backlog Closeout Planned**: NOT APPLICABLE.
- **Bug Backlog item selected for bugfix**: PASS, `FIX-031`.
- **Spec/branch naming complies with FB/FIX rule n**: PASS, `FIX-031-support-chat-opening-scroll`.
- **Dedicated git branch created for bugfix**: PASS, current branch is `FIX-031-support-chat-opening-scroll`.
- **Final commit for bugfix scheduled**: PASS, `fix(FIX-031): support-chat-opening-scroll`.
- **MVP/US market/out-of-scope checked**: PASS.
- **UI/navigation agreed to plan**: PASS, owner provided exact opening copy and kept existing floating lower-left placement.
- **Visual style of INSPINIA/Bootstrap/Font Awesome saved**: PASS.
- **Portal UI Conventions Complied with**: NOT APPLICABLE, no tabs/notifications/confirmation changes.
- **UILib examples reviewed for UI/navigation**: PASS, existing `UILib/chat_view.html` small-chat reference remains applicable.
- **UI tests for UI changes scheduled**: PASS, `Portal.UiTests/FIX-031-support-chat-opening-scroll.cs`.
- **Pre-fix UI reproduction for bugfix executed/planned**: PASS, expected fail before JS change.
- **Post-fix UI regression scheduled for bugfix**: PASS, same filter after fix plus adjacent support chat filters.
- **Playwright browser-launch contract saved**: PASS, tests use `UiBrowserLauncher`.
- **No accidental complication/distributed components**: PASS.
- **Security/config/data Rules Complied with**: PASS, opening text excluded from model history/session storage.
- **`.env.example` Updated for New Connections/Integrations**: NOT APPLICABLE.
- **Database Project: Source of Truth for Schema**: NOT APPLICABLE.
- **Business settings/tariffs are stored in the database**: NOT APPLICABLE.
- **Schema sync with remote target database planned**: NOT APPLICABLE.
- **EF Core Models and Database Project aligned**: NOT APPLICABLE.
- **Logging and error handling planned**: PASS, no new logs or transcript persistence.
- **Runtime service debug panel applied correctly**: NOT APPLICABLE.
- **Tests/tests added or scheduled**: PASS.
- **Documentation and specifications in Russian**: PASS.

## Structure of the project

### Documentation of this feature

```text
specs/FIX-031-support-chat-opening-scroll/
├── spec.md
├── plan.md
├── quickstart.md
└── tasks.md
```

### Source code

```text
Portal/wwwroot/js/script.js
Portal.UiTests/FIX-031-support-chat-opening-scroll.cs
Portal.UiTests/FB-045-support-chat-widget.cs
Portal.UiTests/FB-046-support-chat-rag.cs
docs/Bug-Backlog.md
```

**Decision on structure**: keep markup/CSS unchanged; add guidance and scroll behavior in the widget's existing JS module, then update UI tests that assert message counts/history.

## Phase 0: Research

- Root cause: support chat initialization loads stored transcript only; empty chat has no local opening message.
- Root cause: existing scroll calls are immediate only and can run while the panel is hidden or before layout settles.
- Decision: opening message uses status `opening`, so existing storage/history filters exclude it from `sessionStorage` and `HistoryJson`.
- Decision: add a reusable scroll helper with optional deferred layout pass for open/restore/append moments; streaming token appends continue to scroll immediately.

## Phase 1: Design

**Data model**: no persisted model changes; opening DOM item uses existing message wrapper plus non-stored status `opening`.

**Contracts**:
- On document ready, load session history; if no messages exist, append opening support message.
- On panel open, scroll immediately and after layout settles, then focus input.
- On restored history and appended messages, scroll the messages container to bottom.
- Existing `HistoryJson` includes only `sent`/`received`; opening guidance must remain excluded.

**Quick start/checkout**: see `quickstart.md`.

**Backlog closeout**: Bug Backlog `FIX-031` closes only after pre/post UI trace, build, adjacent checks, launch contract check and commit.

**Agent context**: update `AGENTS.md` to reference this plan while active.
