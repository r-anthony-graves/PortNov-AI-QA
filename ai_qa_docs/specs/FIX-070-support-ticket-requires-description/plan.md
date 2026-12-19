# FIX-070 Support ticket requires description

** Branch**: `FIX-070-support-ticket-requires-description` | **Date**: 2026-07-22 | ** Specification**: [spec.md](./spec.md)
**Input data**: specification from `specs/FIX-070-support-ticket-requires-description/spec.md`

## Summary

Fix ticket-flow so that the new `create ticket` does not inherit old non-ticket user messages as a description of the problem.Minimum approach: at the start of a new draft, transfer the extractor only the current ticket-intent message, andPreserve multi-turn extraction behavior.

## Technical context

**Language/version**: C# / .NET 8.
**Basic dependencies**: ASP.NET Core MVC, EF Core, Identity, Serilog, Playwright/xUnit.
**Warehouse**: existing MS SQL `SupportTickets`; schema unchanged.
**Testing**: `Portal.Tests` focused support-chat tests; `Portal.UiTests` Playwright trace using `UiBrowserLauncher`.
**Target platform**: ASP.NET Core Portal.
**Type of project**: ASP.NET Core MVC modular monolith.
**Productivity objectives**: no measurable impact; smaller extraction input for new draft.
**Limitations**: preserve FB-066 server-owned draft/send, email delivery, ticket DB model, RAG fallback, support widget UI, no env/schema/frontend pipeline changes.
**Scale/volume**: support-ticket extraction boundary, focused backend tests, one Playwright UI trace, Spec Kit docs/backlog.

## Constitutional review

- **Architecture of MVC/Razor**: PASS. Server service boundary only; UI layout unchanged.
- **BRD Product.Name counted**: PASS. Support escalation correctness for MVP.
- **Feature Backlog item selected**: PASS. Related `FB-066`.
- **Feature Backlog Closeout Planned**: NOT APPLICABLE.
- **Bug Backlog item selected for bugfix**: PASS. `docs/Bug-Backlog.md` item `FIX-070`.
- **Spec/branch naming complies with FB/FIX rule n**: PASS. `FIX-070-support-ticket-requires-description`.
- **Dedicated git branch created for bugfix**: PASS. Current branch `FIX-070-support-ticket-requires-description`.
- **Final commit for bugfix scheduled**: PASS. `fix(FIX-070): support ticket requires description`.
- **MVP/US market/out-of-scope checked**: PASS. Corrects completed MVP support-ticket flow.
- **UI/navigation agreed to plan**: PASS. No layout/navigation decision.
- **Visual style of INSPINIA/Bootstrap/Font Awesome saved**: PASS.
- **Portal UI Conventions Complied with**: NOT APPLICABLE.
- **UILib examples reviewed for UI/navigation**: NOT APPLICABLE.
- **UI tests for UI changes scheduled**: PASS. `Portal.UiTests/FIX-070-support-ticket-requires-description.cs`.
- **Pre-fix UI reproduction for bugfix executed/planned**: PASS. Expected fail before production fix.
- **Post-fix UI regression scheduled for bugfix**: PASS. Same filter must pass.
- **Playwright browser-launch contract saved**: PASS. Test uses `UiBrowserLauncher`.
- **No accidental complication/distributed components**: PASS.
- **Security/config/data Rules Complied with**: PASS. No secrets/PII logging changes.
- **`.env.example` Updated for New Connections/Integrations**: NOT APPLICABLE.
- **Database Project: Source of Truth for Schema**: NOT APPLICABLE; no schema changes.
- **Database project does not include environment-specific SQL security bindings**: NOT APPLICABLE.
- **SSDT/MSBuild check selected correctly**: PASS. App-only build is sufficient.
- **Business settings/tariffs are stored in the database**: NOT APPLICABLE.
- **Schema sync with remote target database planned**: NOT APPLICABLE.
- **EF Core Models and Database Project aligned**: NOT APPLICABLE.
- **Logging and error handling planned**: PASS. Existing sanitized events remain.
- **Runtime service debug panel applied correctly**: NOT APPLICABLE.
- **Tests/tests added or scheduled**: PASS.
- **Documentation and specifications in Russian**: PASS.

## Structure of the project

```text
specs/FIX-070-support-ticket-requires-description/
├── spec.md
├── plan.md
├── quickstart.md
└── tasks.md

Portal/Services/SupportChat/
├── SupportChatStreamingService.cs
└── SupportTicketFieldExtractor.cs

Portal.Tests/SupportChat/
└── FB066_SupportTicketIntentTests.cs

Portal.UiTests/
└── FIX-070-support-ticket-requires-description.cs
```

**Decision on structure**: keep the fix inside existing FB-066 support-ticket services and tests; no new services or UI components.

## Phase 0: Research

- `SupportTicketFieldExtractor.Extract(...)` currently concatenates all previous user messages with the current message.
- `SupportChatStreamingService.StreamTicketCoreAsync(...)` calls `UpdateDraft(draft, message, history)` for both new and existing drafts.
- For a new draft, previous support-chat history may include non-ticket Q&A; using it as problem data is unsafe.
- For an existing draft, previous ticket turns are still needed to collect fields across turns.

## Phase 1: Design

**Data model**: unchanged.

**Contracts**: New draft extraction uses current message only; existing draft extraction keeps current history behavior. Existing output event contract and ticket delivery contract unchanged.

**Quick start/checkout**: See [quickstart.md](./quickstart.md).

**Backlog closeout**: Close `FIX-070` in `docs/Bug-Backlog.md` only after pre/post UI trace, focused backend tests, app build, browser-launch/no-schema/no-env checks and final commit.

## Tracking complexity

| Violation | Why? | Why a simpler option was rejected |
|-----------|--------------|----------------------------------------|
| None | Not applicable | Not applicable |
