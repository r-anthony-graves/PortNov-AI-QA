# ChatWebApp bot opening message

**Branch**: `FIX-005-chatwebapp-bot-opening-message` | **Date**: 2026-05-12 | **Spec**: [spec.md](spec.md)
**Input**: specification from `specs/FIX-005-chatwebapp-bot-opening-message/spec.md`

## Summary

When creating a new ChatWebApp session for a template with `DialogInitiator.Bot`, save `OpeningMessage` as the first assistant message.transcript, then run an initial AI turn once, which asks the first question without waiting for a client message.Add pre/post Playwright trace, check for no duplicates when reloading and client-initiated empty immutabilitystate.

## Technical Context

**Language/Version**: C# / .NET 8, Razor Pages
**Primary Dependencies**: ASP.NET Core Razor Pages, EF Core, Playwright in `Portal.UiTests`, `UiBrowserLauncher`
**Storage**: MS SQL via EF Core; Database project unchanged, using existing `ChatMessages`
**Testing**: `dotnet build ChatWebApp/ChatWebApp.csproj`; `dotnet test Portal.UiTests/Portal.UiTests.csproj --settings Portal.UiTests/portal-ui.local.runsettings --filter FullyQualifiedName~FIX_005_chatwebapp_bot_opening_message`; Relevant backend tests if suitable test project is available
**Target Platform**: ChatWebApp public chat page
**Project Type**: ASP.NET Core MVC/Razor solution with separate ChatWebApp
**Performance Goals**: O(1) adding an opening message during session creation, without a separate post-create query
**Constraints**: Do not change the DB, auth, password gate semantics; initial AI turn should be idempotent
**Scale/Scope**: `ChatWebApp/Services/ChatSessions/ChatSessionService.cs`, `ChatWebApp/Pages/Link.cshtml.cs`, Chat/AI orchestration endpoint, feature-specific UI test and Spec Kit docs

## Constitution Check

- **Architecture of MVC/Razor**: PASS is a fix to an existing ChatWebApp service.
- **BRD Product.Name counted**: PASS - public chat intake starts with configured bot message.
- **Feature Backlog item selected**: PASS - `FB-005` and `FB-007`.
- **Bug Backlog item selected for bugfix**: PASS - `FIX-005`, draft.
- **Spec/branch naming complies with FB/FIX rule n**: PASS - `FIX-005-chatwebapp-bot-opening-message`.
- **MVP/US market/out-of-scope checked**: PASS is the basic MVP flow.
- **UI/navigation agreed to plan**: PASS - no navigation or new UI pattern.
- **Visual style of INSPINIA/Bootstrap/Font Awesome saved**: PASS - Portal Admin UI is not affected.
- **Portal UI Conventions Complied with**: NOT APPLICABLE - no tabs/confirmation/notifications.
- **UI tests for UI changes scheduled**: PASS - `Portal.UiTests/FIX-005-chatwebapp-bot-opening-message.cs`.
- **Pre-fix UI reproduction for bugfix executed/planned**: PASS - same test expected to fail before service fix.
- **Post-fix UI regression scheduled for bugfix**: PASS - same test must pass after service fix.
- **Playwright browser-launch contract saved**: PASS - use `UiBrowserLauncher`.
- **No accidental complication/distributed components**: PASS - no new components.
- **Security/config/data Rules Complied with**: PASS - no secrets; opening message text not logged.
- **`.env.example` Updated for New Connections/Integrations**: NOT APPLICABLE.
- **Database Project: Source of Truth for Schema**: NOT APPLICABLE - no schema change.
- **Business settings/tariffs are stored in the database**: NOT APPLICABLE.
- **Schema sync with remote target database planned**: NOT APPLICABLE.
- **EF Core Models and Database Project aligned**: NOT APPLICABLE.
- **Logging and error handling planned**: PASS - PII-safe diagnostic flag only.
- **Tests/tests added or scheduled**: PASS.
- **Documentation and specifications in Russian**: PASS.

## Project Structure

### Documentation (this feature)

```text
specs/FIX-005-chatwebapp-bot-opening-message/
├── spec.md
├── plan.md
├── research.md
├── data-model.md
├── quickstart.md
├── contracts/
│   └── opening-message-contract.md
└── tasks.md
```

### Source Code (repository root)

```text
ChatWebApp/Services/ChatSessions/ChatSessionService.cs
Portal.UiTests/FIX-005-chatwebapp-bot-opening-message.cs
```

**Structure Decision**: Opening message is persisted at session creation, before the first response DTO is built, so all transcript consumers share the same source.

## Phase 0: Research

- Session creation root cause -> resolved in [research.md](research.md): `StartSessionAsync` returns an empty transcript for new sessions.
- Message role/status -> resolved in [research.md](research.md): use `Assistant` and existing `SystemGenerated` status for configured bot opening text.
- UI evidence strategy -> resolved in [research.md](research.md): seed active link and assert first render plus reload in ChatWebApp.

## Phase 1: Design

**Data model**: [data-model.md](data-model.md) confirms no EF/Database schema changes.

**Contracts**: [opening-message-contract.md](contracts/opening-message-contract.md) defines transcript invariants.

**Quickstart/checks**: [quickstart.md](quickstart.md) records pre/post UI commands and build/backend checks.

**Agent context**: `AGENTS.md` updated to point at this plan.

## Complexity Tracking

| Violation | Why Needed | Simpler Alternative Rejected Because |
|-----------|------------|-------------------------------------|
| No. | Not applicable. | Not applicable. |
