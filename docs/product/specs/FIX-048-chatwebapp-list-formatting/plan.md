# Implementation plan: FIX-048 chatwebapp list formatting

** Branch**: `FIX-048-chatwebapp-list-formatting` | **Date**: 2026-06-24 | ** Specification**: `specs/FIX-048-chatwebapp-list-formatting/spec.md`  
**Input data**: specification from `/specs/FIX-048-chatwebapp-list-formatting/spec.md`

## Summary

ChatWebApp collapses newline-separated assistant options because its message paragraph uses normal whitespace handling. The smallest safe fix is to apply the same plain-text line-break preservation used by Portal Sessions (`white-space: pre-wrap`) to ChatWebApp non-attachment message paragraphs while keeping Razor/textContent text rendering.

## Technical context

**Language/version**: C# / .NET 8, Razor Pages, CSS, vanilla JavaScript  
**Basic dependencies**: ASP.NET Core Razor Pages, Playwright UI tests with `UiBrowserLauncher`  
**Warehouse**: existing MS SQL chat transcript; no schema changes  
**Testing**: Playwright in `Portal.UiTests`; targeted ChatWebApp build  
**Target platform**: ChatWebApp public mobile chat page  
**Type of project**: ASP.NET Core web applications sharing Portal models/data  
**Productivity objectives**: CSS-only rendering change; no runtime service overhead  
**Limitations**: do not render model text as HTML, do not add markdown parser or frontend pipeline, preserve existing ChatWebApp layout and attachment UI  
**Scale/volume**: bugfix spec/docs, UI regression, ChatWebApp CSS only unless investigation finds a missing DOM class contract

## Constitutional review

- **Architecture of MVC/Razor**: PASS - existing Razor Page/CSS only.
- **BRD Product.Name counted**: PASS - improves public chat transcript readability.
- **Feature Backlog item selected**: PASS - related FB-007/010/053.
- **Feature Backlog Closeout Planned**: NOT APPLICABLE - bugfix.
- **Bug Backlog item selected for bugfix**: PASS - `docs/Bug-Backlog.md` item `FIX-048`.
- **Spec/branch naming complies with FB/FIX rule n**: PASS - `FIX-048-chatwebapp-list-formatting`.
- **Dedicated git branch created for bugfix**: PASS - current branch `FIX-048-chatwebapp-list-formatting`.
- **Final commit for bugfix scheduled**: PASS - `fix(FIX-048): chatwebapp list formatting`, stage only FIX-048 files.
- **MVP/US market/out-of-scope checked**: PASS - client booking readability in MVP.
- **UI/navigation agreed to plan**: PASS - no new navigation or UI component; existing chat bubble behavior.
- **Visual style of INSPINIA/Bootstrap/Font Awesome saved**: NOT APPLICABLE - ChatWebApp page, no Portal layout change.
- **Portal UI Conventions Complied with**: NOT APPLICABLE - no tabs/confirmation/notifications.
- **UILib examples reviewed for UI/navigation**: PASS - `UILib/chat_view.html` reviewed; no new pattern required.
- **UI tests for UI changes scheduled**: PASS - `Portal.UiTests/FIX-048-chatwebapp-list-formatting.cs`.
- **Pre-fix UI reproduction for bugfix executed/planned**: PASS - same file/filter expected to fail before CSS fix.
- **Post-fix UI regression scheduled for bugfix**: PASS - same filter must pass.
- **Playwright browser-launch contract saved**: PASS - use `Portal.UiTests/UiBrowserLauncher.cs`.
- **No accidental complication/distributed components**: PASS.
- **Security/config/data Rules Complied with**: PASS - text remains encoded/plain text.
- **`.env.example` Updated for New Connections/Integrations**: NOT APPLICABLE.
- **Database Project: Source of Truth for Schema**: NOT APPLICABLE - no schema changes.
- **Business settings/tariffs are stored in the database**: NOT APPLICABLE.
- **Schema sync with remote target database planned**: NOT APPLICABLE.
- **EF Core Models and Database Project aligned**: NOT APPLICABLE.
- **Logging and error handling planned**: NOT APPLICABLE - rendering-only change.
- **Runtime service debug panel applied correctly**: NOT APPLICABLE.
- **Tests/tests added or scheduled**: PASS.
- **Documentation and specifications in Russian**: PASS.

## Structure of the project

### Documentation of this feature

```text
specs/FIX-048-chatwebapp-list-formatting/
├── spec.md
├── plan.md
├── quickstart.md
└── tasks.md
```

### Source code from the repository root

```text
ChatWebApp/wwwroot/css/chat.css
Portal.UiTests/FIX-048-chatwebapp-list-formatting.cs
docs/Bug-Backlog.md
```

**Decision on structure**: preserve whitespace at the existing message paragraph styling boundary so server-rendered, streamed and realtime message text all benefit without duplicating JavaScript formatting logic.

## Phase 0: Research

- Portal Sessions renders message body in `.portal-chat-message-body` with `white-space: pre-wrap`.
- ChatWebApp renders message text through Razor `@item.Body` and JavaScript `textContent`, so the safe text boundary is already correct.
- ChatWebApp `.chat-message p` currently only sets margin and therefore browser whitespace defaults collapse newlines.

## Phase 1: Design

**Data model**: no data model changes.

**Contracts**:
- non-attachment message paragraph preserves newline characters visually;
- message text remains encoded/plain text;
- long options wrap inside bubble without document horizontal overflow.

**Quick start/checkout**:
- pre-fix UI: `dotnet test Portal.UiTests/Portal.UiTests.csproj --settings Portal.UiTests/portal-ui.local.runsettings --filter FullyQualifiedName~FIX_048_chatwebapp_list_formatting`;
- post-fix UI: same command;
- build: `dotnet build ChatWebApp/ChatWebApp.csproj --no-restore`;
- no Database/env changes.

**Backlog closeout**: not applicable for bugfix.

**Agent context**: no `AGENTS.md` change needed.

## Tracking complexity

| Violation | Why? | Why a simpler option was rejected |
|-----------|--------------|----------------------------------------|
| No. | No. | No. |
