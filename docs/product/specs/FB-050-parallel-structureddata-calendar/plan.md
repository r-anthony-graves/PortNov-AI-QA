# Implementation plan: FB-050 Parallel StructuredData collection in calendar chats

** Branch**: `FB-050-parallel-structureddata-calendar` | **Date**: 2026-06-20 | ** Specification**: [spec.md](./spec.md)
**Input data**: specification from `specs/FB-050-parallel-structureddata-calendar/spec.md`

**Note**: This plan fills the `/speckit.plan` command for the FB-050 backlog feature.

## Summary

Change orchestration order for calendar-enabled ChatWebApp turns: after accepted client message and when active botFirst perform the `AppointmentDraft` update, then the owner-defined `StructuredData` collection, and only then call the calendar.coordinator. If the coordinator returns server-authored response and bypasses normal LLM provider response, successfulstructured data update must still be persisted and published through existing `collectedFieldsChanged`.

Approach: local refactor `ChatOrchestrationService.StreamReplyAsync` without new DB circuit, without new UI controls/settings and without changing deterministicbooking source of truth. `AppointmentDraft` remains the only booking input; `StructuredDataState.BusinessDataJson` remains clean owner-visible collecteddata. Repeat client message only, do not run `StructuredData`, `AppointmentDraft` or coordinator.

## Technical context

**Language/version**: C# / .NET 8
**Basic dependencies**: ASP.NET Core MVC, Razor Views, EF Core, Identity, Serilog, MS SQL, LiteLLM-compatible streaming client, Bootstrap/INSPINIA, Font Awesome, xUnit/FluentAssertions, Playwright
**Warehouse**: MS SQL via EF Core for runtime data access; schema source of truth - `Database` project; FB-050 does not add schema diff or use EF migrations
**Testing**:
- `dotnet build Portal.sln --no-restore`
- `dotnet test Portal.Tests/Portal.Tests.csproj --filter "FB050|FB048|StructuredData|AppointmentDraft|CalendarAppointment"`
- `dotnet test Portal.UiTests/Portal.UiTests.csproj --settings Portal.UiTests/portal-ui.local.runsettings --filter FB050` after readiness `GET http://localhost:64921/Chats`
**Target platform**: ASP.NET Core MVC web application + existing ChatWebApp runtime integration
**Type of project**: ASP.NET Core MVC modular monolith with separate ChatWebApp project in same solution and shared MS SQL database
**Productivity objectives**:
- calendar-enabled active turns may perform two bounded LiteLLM extraction calls before coordinator; this extra latency/cost is accepted by backlog item;
- paused turns must avoid both extraction calls;
- no-calendar turns must keep current single structured collection path and avoid appointment draft call;
- server-authored coordinator bypass must not perform an extra normal provider chat call.
**Limitations**:
- Do not add new UI controls/pages, feature toggle, environment variables, EF migrations, Database project objects, queue/background worker or microservice;
- save FB-048 invariant: booking uses `AppointmentDraft` and deterministic calendar rules only;
- Save clean `StructuredDataState.BusinessDataJson` for Portal collected fields/export/webhooks
- do not copy/sync fields between draft and structured state;
- keep existing realtime `collectedFieldsChanged` contract.
**Scale/volume**: orchestration refactor, small helper extraction for structured collection result, backend regression tests, one feature-specific Playwright/realtime UI regression, quickstart/schema-no-change checks, backlog closeout after implementation.

## Constitutional review

GATE: must pass to Phase 0 research. Repeat after Phase 1 design. *

- **Architecture of MVC/Razor**: PASS - the change remains in the existing Portal/ChatWebApp runtime service layer; controllers/views/layout/navigation is not extended.
- **BRD Product.Name counted**: PASS - spec references `docs/Product.Name-BRD.md` sections 5.2.3, 5.4, 5.9 and user stories `US-004`, `US-011`, `US-018`, `US-019`.
- **Feature Backlog item selected**: PASS - `docs/Feature-Backlog.md` contains open item `ZFB-050: Change request - parallel StructuredData collection in calendar chats`.
- **Feature Backlog Closeout Planned**: PASS - After successful implementation and validation of exactly item `FB-050` will be upgraded from `[ ]` to `[x]` to final commit.
- **Bug Backlog item selected for bugfix**: NOT APPLICABLE is a backlog feature, not a bugfix.
- **Spec/branch naming complies with FB/FIX rule n**: PASS - branch and spec directory: `FB-050-parallel-structureddata-calendar`.
- **Dedicated git branch created for bugfix**: NOT APPLICABLE.
- **Final commit for bugfix scheduled**: NOT APPLICABLE.
- **MVP/US market/out-of-scope checked**: PASS improves MVP service-business scheduling flow, does not add Google Calendar/payments/reminders/advanced branching.
- **UI/navigation agreed to plan**: PASS - spec explicitly states no new UI/navigation; only existing collected-fields realtime behavior is verified.
- **Visual style of INSPINIA/Bootstrap/Font Awesome saved**: PASS - no visual/layout changes.
- **Portal UI Conventions Complied with**: NOT APPLICABLE - tabs/confirmation dialog/notifications does not change.
- **UILib examples reviewed for UI/navigation**: NOT APPLICABLE - no new UI/layout/navigation decision; spec states no suitable UILib reference is needed.
- **UI tests for UI changes scheduled**: PASS - add/update `Portal.UiTests/FB-050-parallel-structureddata-calendar.cs` for existing `Collected fields` realtime update after server-authored coordinator bypass; readiness `/Chats`; compose fallback.
- **Pre-fix UI reproduction for bugfix executed/planned**: NOT APPLICABLE.
- **Post-fix UI regression scheduled for bugfix**: NOT APPLICABLE.
- **Playwright browser-launch contract saved**: PASS - FB-050 UI tests must use `Portal.UiTests/UiBrowserLauncher.cs`, no direct `playwright.Chromium.LaunchAsync(...)`.
- **No accidental complication/distributed components**: PASS - no queue, worker, microservice, new app or frontend pipeline.
- **Security/config/data Rules Complied with**: PASS - no new auth surface; session/link and owner-scoped Portal reads remain; logs/debug traces remain sanitized.
- **`.env.example` Updated for New Connections/Integrations**: NOT APPLICABLE - no new env vars, external connections or secrets.
- **Database Project: Source of Truth for Schema**: NOT APPLICABLE - no schema changes; plan includes no-Database-change verification.
- **Business settings/tariffs are stored in the database**: NOT APPLICABLE - no new business setting/toggle.
- **Schema sync with remote target database planned**: NOT APPLICABLE - no schema diff.
- **EF Core Models and Database Project aligned**: NOT APPLICABLE - no model/schema changes expected.
- **Logging and error handling planned**: PASS - existing structured collection/draft/coordinator Serilog and FB-049 debug entries remain; no raw PII/secrets in logs.
- **Runtime service debug panel applied correctly**: NOT APPLICABLE - FB-050 does not extend footer runtime debug panel; existing FB-049 persisted session Debug Panel may show entries when enabled.
- **Tests/tests added or scheduled**: PASS - backend and UI regression tests are planned.
- **Documentation and specifications in Russian**: PASS.

## Structure of the project

### Documentation of this feature

```text
specs/FB-050-parallel-structureddata-calendar/
├── spec.md
├── plan.md
├── research.md
├── data-model.md
├── quickstart.md
├── contracts/
│   └── orchestration-sequence.md
├── checklists/
│   └── requirements.md
└── tasks.md
```

### Source code from the repository root

```text
Portal/
├── Services/
│   ├── ChatAi/
│   │   ├── ChatOrchestrationService.cs
│   │   ├── StructuredDataCollectionService.cs
│   │   └── SimplePromptStructuredDataCollector.cs
│   ├── Calendars/
│   │   ├── AppointmentDraftService.cs
│   │   └── CalendarAppointmentCoordinator.cs
│   └── ChatSessions/
│       └── ChatSessionRealtimeNotifier.cs

Portal.Tests/
└── ChatAi/
    ├── FB050_ParallelStructuredDataCalendarTests.cs
    ├── FB048_AppointmentDraftExtractionTests.cs
    └── ChatOrchestrationOperatorPauseTests.cs

Portal.UiTests/
└── FB-050-parallel-structureddata-calendar.cs
```

**Decision on structure**: production change expected only in `ChatOrchestrationService` because FB-050 changes turn sequencing and existing notification timing. Existing draft/structured/coordinator services remain the domain owners for extraction, merge and booking decisions. Tests live near current Chat AI orchestration tests and feature-specific UI tests.

## Phase 0: Research

The research results are given in [research.md] (./research.md).

Key decisions:
- Replace current two-pass coordinator order with one active-bot pre-coordinator extraction phase: draft first, structured second, coordinator third.
- Add a small orchestration helper/result shape to centralize `StructuredData` update, field states and `collectedFieldsChanged` flag.
- Preserve paused-bot boundary by moving paused check before both extraction flows.
- Keep `AppointmentDraft` as the sole booking input; never use `StructuredDataState` for booking.
- Use existing `collectedFieldsChanged` notification before persisting server-authored reply when structured data changed.
- No Database project changes, no EF migrations and no `.env.example` changes.

## Phase 1: Design

**Data model**: see [data-model.md](Z./data-model.md). New data entities are not introduced; the document records of existing entities, invariants and state-flow constraints that implementation must preserve.

**Contracts**: [contracts/orchestration-sequence.md](./contracts/orchestration-sequence.md) defines internal orchestration order, paused behavior, failure isolation and realtime notification contract. Public HTTP/API contracts are unchanged.

**Quick start/checkout**: [quickstart.md](./quickstart.md) covers build, backend filters, UI readiness/compose flow, no-schema/no-env checks and backlog closeout.

**Backlog closeout**: after implementation and successful checks, update only `FB-050` in `docs/Feature-Backlog.md` from `[ ]` to `[x]` before final commit. If implementation is blocked, leave `[ ]` and record blocker/residual risk.

**Agent context**: `AGENTS.md` updated between `<!-- SPECKIT START -->` and `<!-- SPECKIT END -->` to point to `specs/FB-050-parallel-structureddata-calendar/plan.md`.

### Revising the Constitution after Phase 1

- Architecture: PASS - design remains a local orchestration refactor.
- UI/navigation: PASS - no new UI choice; only existing realtime collected-fields behavior is tested.
- Database/source of truth: PASS/NOT APPLICABLE - no schema/model changes; Database project remains unchanged.
- Security/config/data: PASS - no new auth/config surface; PII stays in existing owner-scoped data paths and sanitized diagnostics.
- Observability: PASS - existing Serilog and FB-049 debug log paths are sufficient.
- Tests: PASS - backend and UI regressions are specified with feature filters and shared `UiBrowserLauncher`.

## Tracking complexity

There are no violations of the Constitution.

| Violation | Why? | Why a simpler option was rejected |
|-----------|--------------|----------------------------------------|
| N/A | N/A | N/A |
