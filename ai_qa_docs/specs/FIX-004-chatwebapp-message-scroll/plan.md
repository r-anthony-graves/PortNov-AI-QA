# Implementation plan: ChatWebApp message scroll

**Branch**: `FIX-004-chatwebapp-message-scroll` | **Date**: 2026-05-11 | **Spec**: [spec.md](spec.md)
**Input**: specification from `specs/FIX-004-chatwebapp-message-scroll/spec.md`

## Summary

Fix mobile layout ChatWebApp: set viewport-height shell, leave header and composer in layout, make overflowOnly with transcript, compact edge padding and update message bubbles to WhatsApp-like colors/forms. Before production CSSAdd Playwright trace for long transcript.

## Technical Context

**Language/Version**: C# / .NET 8, Razor Pages, CSS
**Primary Dependencies**: ASP.NET Core Razor Pages, Playwright in `Portal.UiTests`, `UiBrowserLauncher`
**Storage**: MS SQL does not change with EF Core; Database project is not affected
**Testing**: `dotnet build ChatWebApp/ChatWebApp.csproj`; `dotnet test Portal.UiTests/Portal.UiTests.csproj --settings Portal.UiTests/portal-ui.local.runsettings --filter FullyQualifiedName~FIX_004_chatwebapp_message_scroll`
**Target Platform**: ChatWebApp public chat page
**Project Type**: ASP.NET Core MVC/Razor solution with separate ChatWebApp
**Performance Goals**: CSS-only layout without JS scroll workaround
**Constraints**: Do not change routes, POST forms, SignalR/streaming JS, database schema, auth
**Scale/Scope**: `ChatWebApp/wwwroot/css/chat.css` plus feature-specific UI test and Spec Kit docs

## Constitution Check

- **Architecture of MVC/Razor**: The Razor/CSS surface changes without new components.
- **BRD Product.Name counted**: PASS - mobile public chat intake.
- **Feature Backlog item selected**: PASS - `FB-007`.
- **Bug Backlog item selected for bugfix**: PASS - `FIX-004`, draft.
- **Spec/branch naming complies with FB/FIX rule n**: PASS - `FIX-004-chatwebapp-message-scroll`.
- **MVP/US market/out-of-scope checked**: PASS improves MVP public chat UX.
- **UI/navigation agreed to plan**: PASS - no navigation changes.
- **Visual style of INSPINIA/Bootstrap/Font Awesome saved**: PASS - Portal Admin UI is not affected.
- **Portal UI Conventions Complied with**: NOT APPLICABLE - no tabs/confirmation/notifications.
- **UI tests for UI changes scheduled**: PASS - `Portal.UiTests/FIX-004-chatwebapp-message-scroll.cs`.
- **Pre-fix UI reproduction for bugfix executed/planned**: PASS - same test expected to fail before CSS fix.
- **Post-fix UI regression scheduled for bugfix**: PASS - same test must pass after CSS fix.
- **Playwright browser-launch contract saved**: PASS - use `UiBrowserLauncher`.
- **No accidental complication/distributed components**: PASS - CSS-only implementation.
- **Security/config/data Rules Complied with**: PASS - no data/security change.
- **`.env.example` Updated for New Connections/Integrations**: NOT APPLICABLE.
- **Database Project: Source of Truth for Schema**: NOT APPLICABLE.
- **Business settings/tariffs are stored in the database**: NOT APPLICABLE.
- **Schema sync with remote target database planned**: NOT APPLICABLE.
- **EF Core Models and Database Project aligned**: NOT APPLICABLE.
- **Logging and error handling planned**: PASS - no new logging.
- **Tests/tests added or scheduled**: PASS.
- **Documentation and specifications in Russian**: PASS.

## Project Structure

### Documentation (this feature)

```text
specs/FIX-004-chatwebapp-message-scroll/
├── spec.md
├── plan.md
├── research.md
├── data-model.md
├── quickstart.md
├── contracts/
│   └── chatwebapp-scroll-contract.md
└── tasks.md
```

### Source Code (repository root)

```text
ChatWebApp/wwwroot/css/chat.css
Portal.UiTests/FIX-004-chatwebapp-message-scroll.cs
```

**Structure Decision**: The fix is localized in the public ChatWebApp CSS; the Playwright test lives in a feature-specific file.

## Phase 0: Research

- CSS overflow root cause -> resolved in [research.md](research.md): grid container needs fixed viewport height, not only min-height.
- WhatsApp-like colors -> resolved in [research.md](research.md): outgoing `#d9fdd3`, incoming `#ffffff`, page background `#efeae2`.
- UI evidence strategy -> resolved in [research.md](research.md): inject long messages into real ChatWebApp DOM to isolate layout regression.

## Phase 1: Design

**Data model**: [data-model.md](data-model.md) confirms no EF/Database changes.

**Contracts**: [chatwebapp-scroll-contract.md](contracts/chatwebapp-scroll-contract.md) defines layout invariants and visual bubble checks.

**Quickstart/checks**: [quickstart.md](quickstart.md) records pre/post UI commands and build checks.

**Agent context**: `AGENTS.md` updated to point at this plan.

## Complexity Tracking

| Violation | Why Needed | Simpler Alternative Rejected Because |
|-----------|------------|-------------------------------------|
| No. | Not applicable. | Not applicable. |
