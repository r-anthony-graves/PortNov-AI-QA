# FIX-045 runtime action loop gate

** Branch**: `FIX-045-runtime-action-loop-gate` | **Date**: 2026-06-24 | ** Specification**: [spec.md](./spec.md)
**Input data**: specification from `/specs/FIX-045-runtime-action-loop-gate/spec.md`

## Summary

Fix runtime calendar action loop: follow-up after server action cannot initiate a new `requested_server_action` as visiblerepair/block before persistence. Further normalize `preferred_date_time` with US-oriented parsingappointment draft and calendar action executor.

## Technical context

**Language/version**: C# / .NET 8
**Basic dependencies**: ASP.NET Core MVC, EF Core, LiteLLM streaming client, Playwright UI tests
**Warehouse**: existing MS SQL/EF Core entities, no schema changes
**Testing**: xUnit/FluentAssertions for `Portal.Tests`; Playwright for `Portal.UiTests` diagnostic trace
**Target platform**: ASP.NET Core web application
**Type of project**: ASP.NET Core MVC modular monolith
**Productivity objectives**: no special performance goals; parsing is per runtime turn/action only
**Limitations**: no UI layout, schema, env, external calendar or prompt owner-content changes
**Scale/volume**: runtime envelope validation, appointment date-time parser, calendar action executor, focused tests/docs

## Constitutional review

- **Architecture of MVC/Razor**: PASS - no new MVC/UI architecture.
- **BRD Product.Name counted**: PASS - calendar booking reliability.
- **Feature Backlog item selected**: PASS - related `FB-047`, `FB-048`, `FB-049`, `FB-053`.
- **Feature Backlog Closeout Planned**: NOT APPLICABLE.
- **Bug Backlog item selected for bugfix**: PASS - `docs/Bug-Backlog.md` item `FIX-045`.
- **Spec/branch naming complies with FB/FIX rule n**: PASS - `FIX-045-runtime-action-loop-gate`.
- **Dedicated git branch created for bugfix**: PASS - current branch `FIX-045-runtime-action-loop-gate`.
- **Final commit for bugfix scheduled**: PASS - `fix(FIX-045): runtime action loop gate`.
- **MVP/US market/out-of-scope checked**: PASS - US date parsing explicitly required.
- **UI/navigation agreed to plan**: PASS - no UI changes.
- **Visual style of INSPINIA/Bootstrap/Font Awesome saved**: PASS.
- **Portal UI Conventions Complied with**: NOT APPLICABLE.
- **UILib examples reviewed for UI/navigation**: NOT APPLICABLE.
- **UI tests for UI changes scheduled**: NOT APPLICABLE.
- **Pre-fix UI reproduction for bugfix executed/planned**: PASS - `Portal.UiTests/FIX-045-runtime-action-loop-gate.cs`.
- **Post-fix UI regression scheduled for bugfix**: PASS - same diagnostic trace.
- **Playwright browser-launch contract saved**: PASS - test uses `UiBrowserLauncher`.
- **No accidental complication/distributed components**: PASS.
- **Security/config/data Rules Complied with**: PASS - no secrets/config.
- **`.env.example` Updated for New Connections/Integrations**: NOT APPLICABLE.
- **Database Project: Source of Truth for Schema**: NOT APPLICABLE - no schema changes.
- **Business settings/tariffs are stored in the database**: NOT APPLICABLE.
- **Schema sync with remote target database planned**: NOT APPLICABLE.
- **EF Core Models and Database Project aligned**: NOT APPLICABLE.
- **Logging and error handling planned**: PASS - existing debug repair logs.
- **Runtime service debug panel applied correctly**: PASS - existing persistent Session Debug Panel.
- **Tests/tests added or scheduled**: PASS.
- **Documentation and specifications in Russian**: PASS.

## Structure of the project

### Documentation of this feature

```text
specs/FIX-045-runtime-action-loop-gate/
├── spec.md
├── plan.md
├── quickstart.md
└── tasks.md
```

### Source code from the repository root

```text
Portal/Services/ChatAi/
Portal/Services/Calendars/
Portal.Tests/ChatAi/
Portal.UiTests/
docs/Bug-Backlog.md
```

**Decision on structure**: touch only runtime services, calendar parsing helper, focused tests and FIX docs/backlog.

## Phase 0: Research

- Owner trace confirms internal `requested_server_action` assistant_message persisted as visible text after action follow-up.
- Existing code has a single server action follow-up loop; follow-up envelope is persisted even if it contains another action.
- Existing `preferred_date_time` parsing ignores ISO `T` and US-style combined date/time in appointment JSON and action arguments.

## Phase 1: Design

**Data model**: no EF/Database model changes.

**Contracts**:
- `RuntimeActionFollowUp` envelopes must be visible-grounded text only: no `requested_server_action`.
- `preferred_date_time` accepted as ISO or US-oriented date/time and normalized to `DateOnly`/`TimeOnly`.

**Quick start/checkout**: see [quickstart.md](./quickstart.md).

**Backlog closeout**: close `FIX-045` only after backend, UI diagnostic, build/no-schema and commit.

**Agent context**: no `AGENTS.md` changes required.

## Tracking complexity

| Violation | Why? | Why a simpler option was rejected |
|-----------|--------------|----------------------------------------|
| No. | Not applicable. | Not applicable. |
