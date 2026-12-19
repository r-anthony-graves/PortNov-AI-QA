# FB-051 Composite completion gate

** Branch**: `FB-051-composite-completion-gate` | **Date**: 2026-06-20 | ** Specification**: [spec.md](./spec.md)  
**Input data**: specification from `specs/FB-051-composite-completion-gate/spec.md`

**Note**: This plan fills the `/speckit.plan` command for the FB-051 backlog feature.

## Summary

Translate the end of the chat session from structured-only check to composite decision: determine which supported flowsincluded for a specific session, check the success of each included flow and complete the session only at fullcomposite success. Structured flow only includes explicit non-empty `### Extraction rules ###`; appointment flow onlyActive calendar assignment. Normal LLM branch and server-authored calendar branch should use one gate andcommon completion side effects.

Approach: locally extend the `CompletionDetectionService` to the service/result composite gate without the new DB circuit and without UI/layout changes. `ChatOrchestrationService`ZZZgate after normal provider assistant persistence and after server-authored calendar replypersistence. Completion side effects (completion message, summary, `ChatCompleted`) should be shared or extracted soserver-authored `Booked` no longer returns hardcoded `IsSessionCompleted = false`.

## Technical context

**Language/version**: C# / .NET 8  
**Basic dependencies**: ASP.NET Core MVC, Razor Views, EF Core, Identity, Serilog, MS SQL, LiteLLM-compatible streaming client, Bootstrap/INSPINIA, Font Awesome, xUnit/FluentAssertions, Playwright  
**Warehouse**: MS SQL via EF Core for runtime data access; schema source of truth - `Database` project; FB-051 does not add schema diff and does not use EF migrations  
**Testing**:
- `dotnet build Portal.sln --no-restore`
- `dotnet test Portal.Tests/Portal.Tests.csproj --filter "FB051|CompletionDetection|CalendarAppointment|ChatOrchestration"`
- `dotnet test Portal.UiTests/Portal.UiTests.csproj --settings Portal.UiTests/portal-ui.local.runsettings --filter FB051` after readiness `GET http://localhost:64921/Chats`
**Target platform**: ASP.NET Core MVC web application + existing ChatWebApp runtime integration  
**Type of project**: ASP.NET Core MVC modular monolith with separate ChatWebApp project in same solution and shared MS SQL database  
**Productivity objectives**:
- composite gate uses already-loaded session/template/state where possible and one bounded active-calendar assignment check if needed;
- no additional provider calls;
- no full transcript scan for completion decision;
- server-authored completion must not add a normal LiteLLM assistant call.
**Limitations**:
- no new UI controls/pages, feature toggle, environment variables, Database objects, EF migrations, queue/background worker or microservice;
- preserve FB-048/FB-050 invariants: booking uses `AppointmentDraft`; `StructuredDataState` remains owner-facing data projection;
- completion gate must not change appointment coordinator validation rules;
- completion side effects must be idempotent.
**Scale/volume**: completion service/result refactor, ChatOrchestration shared completion side-effect helper, backend regression tests, one ChatWebApp UI regression, quickstart/no-schema/no-env checks, backlog closeout after implementation.

## Constitutional review

GATE: must pass to Phase 0 research. Repeat after Phase 1 design. *

- **Architecture of MVC/Razor**: PASS - change remains in existing runtime service layer; controllers/views/layout/navigation are not expanded.
- **BRD Product.Name counted**: PASS - spec references `docs/Product.Name-BRD.md` sections 4, 5.2.1, 5.2.3, 5.4, 5.6, 5.9.2 and user stories `US-011`, `US-017`, `US-018`, `US-019`.
- **Feature Backlog item selected**: PASS - `docs/Feature-Backlog.md` contains item `FB-051: Change request - composite completion gate for structured data and appointments'.
- **Feature Backlog Closeout Planned**: PASS - after successful implementation and verification, exactly item `FB-051` will be updated from `[ ]` to `[x]` before final commit.
- **Bug Backlog item selected for bugfix**: NOT APPLICABLE - backlog feature, not bugfix.
- **Spec/branch naming complies with FB/FIX rule n**: PASS - branch and spec directory: `FB-051-composite-completion-gate`.
- **Dedicated git branch created for bugfix**: NOT APPLICABLE.
- **Final commit for bugfix scheduled**: NOT APPLICABLE.
- **MVP/US market/out-of-scope checked**: PASS - improves MVP AI data collection and service appointment completion; does not add Google Calendar/payments/reminders/advanced branching.
- **UI/navigation agreed to plan**: PASS - spec explicitly states no new UI/navigation and no UILib selection needed.
- **Visual style of INSPINIA/Bootstrap/Font Awesome saved**: PASS - no visual/layout changes.
- **Portal UI Conventions Complied with**: NOT APPLICABLE - tabs/confirmation dialog/notifications are unchanged.
- **UILib examples reviewed for UI/navigation**: NOT APPLICABLE - no new UI/layout/navigation decision; spec states no suitable UILib reference is needed.
- **UI tests for UI changes scheduled**: PASS - `Portal.UiTests/FB-051-composite-completion-gate.cs` verifies existing ChatWebApp completed-state behavior; readiness `/Chats`; compose fallback.
- **Pre-fix UI reproduction for bugfix executed/planned**: NOT APPLICABLE.
- **Post-fix UI regression scheduled for bugfix**: NOT APPLICABLE.
- **Playwright browser-launch contract saved**: PASS - FB-051 UI tests must use `Portal.UiTests/UiBrowserLauncher.cs`, no direct `playwright.Chromium.LaunchAsync(...)`.
- **No accidental complication/distributed components**: PASS - no queue, worker, microservice, new app or frontend pipeline.
- **Security/config/data Rules Complied with**: PASS - no new auth/config surface; flow enablement derived server-side; logs/debug entries sanitized.
- **`.env.example` Updated for New Connections/Integrations**: NOT APPLICABLE - no new env vars, external connections or secrets.
- **Database Project: Source of Truth for Schema**: NOT APPLICABLE - no schema changes; plan includes no-Database-change verification.
- **Business settings/tariffs are stored in the database**: PASS - existing template prompt and calendar settings remain Database-backed/runtime data; no file-based business settings.
- **Schema sync with remote target database planned**: NOT APPLICABLE - no schema diff.
- **EF Core Models and Database Project aligned**: NOT APPLICABLE - no model/schema changes expected.
- **Logging and error handling planned**: PASS - composite gate evaluation/result logging uses IDs/state/reason codes only.
- **Runtime service debug panel applied correctly**: NOT APPLICABLE - no footer runtime debug panel extension; existing FB-049 persisted session debug log may record deterministic decisions.
- **Tests/tests added or scheduled**: PASS - backend and UI regression tests are planned.
- **Documentation and specifications in Russian**: PASS.

## Structure of the project

### Documentation of this feature

```text
specs/FB-051-composite-completion-gate/
├── spec.md
├── plan.md
├── research.md
├── data-model.md
├── quickstart.md
├── contracts/
│   └── composite-completion-gate.md
├── checklists/
│   └── requirements.md
└── tasks.md
```

### Source code from the repository root

```text
Portal/
├── Services/
│   ├── ChatAi/
│   │   ├── CompletionDetectionService.cs
│   │   └── ChatOrchestrationService.cs
│   ├── Calendars/
│   │   └── CalendarAppointmentCoordinator.cs
│   └── EventNotifications/
│       └── ChatEventSource.cs
├── Models/
│   ├── ChatSessions/ChatSessionModels.cs
│   └── Calendars/CalendarViewModels.cs
└── Program.cs

Portal.Tests/
└── ChatAi/
    ├── CompletionDetectionTests.cs
    ├── FB051_CompositeCompletionGateTests.cs
    └── ChatOrchestrationSimpleModeTests.cs

Portal.UiTests/
└── FB-051-composite-completion-gate.cs
```

**Decision on structure**: completion rules belong in `CompletionDetectionService` or a renamed equivalent because the existing class already owns final session state. `ChatOrchestrationService` remains responsible for message persistence, quota, stream events and side effects, but completion side-effect code should be shared between normal provider and server-authored calendar branch to avoid divergent behavior.

## Phase 0: Research

The research results are given in [research.md] (./research.md).

Key decisions:
- Use explicit, non-empty `### Extraction rules ###` marker as structured flow enablement.
- Use active owner/template calendar assignment as appointment flow enablement.
- Use persisted `ChatSessionStructuredDataState` and `ChatSessionAppointmentDraft` as success signals.
- Treat appointment duplicate as success only through draft status `Booked`.
- Reuse one composite completion result for normal and server-authored branches.
- Keep paused-bot turns outside extraction, coordinator and completion-gate evaluation.
- Keep server-authored non-success coordinator replies open with `IsSessionCompleted = false`.
- No Database project, `.env.example` or visible UI changes.

## Phase 1: Design

**Data model**: see [data-model.md](./data-model.md). No new entities are introduced; the document records existing entities, state meanings and completion reason categories.

**Contracts**: [contracts/composite-completion-gate.md](./contracts/composite-completion-gate.md) defines internal gate inputs/outputs, flow enablement rules, completion matrix, side effects and stream-event expectations. Public HTTP/API contracts are unchanged.

**Quick start/checkout**: [quickstart.md](./quickstart.md) covers implementation sequence, backend filters, UI readiness/compose flow, no-schema/no-env checks and backlog closeout.

**Backlog closeout**: after implementation and successful checks, update only `FB-051` in `docs/Feature-Backlog.md` from `[ ]` to `[x]` before final commit. If implementation is blocked, leave `[ ]` and record blocker/residual risk.

**Agent context**: `AGENTS.md` updated between `<!-- SPECKIT START -->` and `<!-- SPECKIT END -->` to point to `specs/FB-051-composite-completion-gate/plan.md`.

### Revising the Constitution after Phase 1

- Architecture: PASS - design remains a local runtime completion refactor.
- UI/navigation: PASS - no new UI choice; existing ChatWebApp completed-state behavior is tested.
- Database/source of truth: PASS/NOT APPLICABLE - no schema/model changes; Database project remains unchanged.
- Security/config/data: PASS - no new auth/config surface; PII stays in existing owner-scoped paths and sanitized diagnostics.
- Observability: PASS - existing Serilog and FB-049 debug log paths are sufficient; no footer runtime debug panel extension.
- Tests: PASS - backend and UI regressions are specified with feature filters and shared `UiBrowserLauncher`.

## Tracking complexity

There are no violations of the Constitution.

| Violation | Why? | Why a simpler option was rejected |
|-----------|--------------|----------------------------------------|
| N/A | N/A | N/A |
