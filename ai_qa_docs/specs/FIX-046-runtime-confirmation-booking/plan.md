# FIX-046 runtime confirmation booking

** Branch**: `FIX-046-runtime-confirmation-booking` | **Date**: 2026-06-24 | ** Specification**: `specs/FIX-046-runtime-confirmation-booking/spec.md`
**Input data**: specification from `/specs/FIX-046-runtime-confirmation-booking/spec.md`

## Summary

Runtime single-prompt flow must stop relying on model follow-up actions for final booking after confirmation. The smallest safe fix is to add deterministic server handling around `requires_confirmation`: server stores/recognizes awaiting confirmation, emits server-authored confirmation text, and books directly when the next client turn is semantic confirmation. Existing model action loop remains for intake, slot search and validation.

## Technical context

**Language/version**: C# / .NET 8
**Basic dependencies**: ASP.NET Core MVC, EF Core, Identity, Serilog, Bootstrap/INSPINIA, Playwright UI tests
**Warehouse**: MS SQL through existing EF Core entities; no schema changes
**Testing**: xUnit/FluentAssertions in `Portal.Tests`; Playwright in `Portal.UiTests` with `UiBrowserLauncher`
**Target platform**: ASP.NET Core Portal + ChatWebApp
**Type of project**: ASP.NET Core MVC modular monolith
**Productivity objectives**: no additional provider calls for deterministic confirmation booking
**Limitations**: preserve FB-053 single prompt behavior for conversational replies; no new frontend pipeline; no schema/env changes
**Scale/volume**: runtime confirmation branch, calendar action executor state, tests, sample prompt docs

## Constitutional review

- **Architecture of MVC/Razor**: PASS - backend runtime services/tests only.
- **BRD Product.Name counted**: PASS - appointment booking remains server-validated.
- **Feature Backlog item selected**: PASS - related FB-047/048/049/051/052/053.
- **Feature Backlog Closeout Planned**: NOT APPLICABLE - bugfix.
- **Bug Backlog item selected for bugfix**: PASS - `docs/Bug-Backlog.md` item `FIX-046`.
- **Spec/branch naming complies with FB/FIX rule n**: PASS - `FIX-046-runtime-confirmation-booking`.
- **Dedicated git branch created for bugfix**: PASS - current branch `FIX-046-runtime-confirmation-booking`.
- **Final commit for bugfix scheduled**: PASS - `fix(FIX-046): runtime confirmation booking`, stage only FIX-046 files.
- **MVP/US market/out-of-scope checked**: PASS - MVP appointment booking, US date display.
- **UI/navigation agreed to plan**: PASS - no UI layout/navigation change.
- **Visual style of INSPINIA/Bootstrap/Font Awesome saved**: NOT APPLICABLE.
- **Portal UI Conventions Complied with**: NOT APPLICABLE.
- **UILib examples reviewed for UI/navigation**: NOT APPLICABLE.
- **UI tests for UI changes scheduled**: PASS - diagnostic UI test only.
- **Pre-fix UI reproduction for bugfix executed/planned**: PASS - `Portal.UiTests/FIX-046-runtime-confirmation-booking.cs`.
- **Post-fix UI regression scheduled for bugfix**: PASS - same filter.
- **Playwright browser-launch contract saved**: PASS - use `UiBrowserLauncher`.
- **No accidental complication/distributed components**: PASS.
- **Security/config/data Rules Complied with**: PASS.
- **`.env.example` Updated for New Connections/Integrations**: NOT APPLICABLE.
- **Database Project: Source of Truth for Schema**: NOT APPLICABLE - no schema changes.
- **Business settings/tariffs are stored in the database**: NOT APPLICABLE.
- **Schema sync with remote target database planned**: NOT APPLICABLE.
- **EF Core Models and Database Project aligned**: NOT APPLICABLE.
- **Logging and error handling planned**: PASS - reuse debug log entries.
- **Runtime service debug panel applied correctly**: PASS - sanitized existing debug panel.
- **Tests/tests added or scheduled**: PASS.
- **Documentation and specifications in Russian**: PASS.

## Structure of the project

### Documentation of this feature

```text
specs/FIX-046-runtime-confirmation-booking/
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
docs/sample_prompt.txt
```

**Decision on structure**: keep runtime logic in existing ChatAi/Calendars services; no new project or schema.

## Phase 0: Research

- Existing `CalendarAppointmentCoordinator` semantic confirmation logic supports many soft confirmation phrases, but runtime path bypasses it through early `yield break`.
- `CalendarServerActionExecutor.BookAppointmentAsync` already requires `confirmed`/`user_confirmed`; runtime must provide that deterministically after server confirmation context.
- `CalendarServerActionExecutor.ValidateAppointmentAsync` currently returns `RequiresConfirmation` but does not persist `AwaitingConfirmation`; this prevents durable confirmation context.

## Phase 1: Design

**Data model**: no new schema; use existing `ChatSessionAppointmentDraft.Status = AwaitingConfirmation` and existing draft fields.

**Contracts**:
- server validation `requires_confirmation` sets draft awaiting confirmation;
- server-authored confirmation prompt is persisted/returned by runtime without a model follow-up;
- semantic confirmation on next client turn triggers deterministic `book_appointment` with `confirmed=true`;
- model follow-up server actions remain rejected by FIX-045 gate.

**Quick start/checkout**:
- pre-fix backend `dotnet test Portal.Tests/Portal.Tests.csproj --filter FIX046` expected fail;
- pre/post UI diagnostic `dotnet test Portal.UiTests/Portal.UiTests.csproj --settings Portal.UiTests/portal-ui.local.runsettings --filter FullyQualifiedName~FIX_046_runtime_confirmation_booking`;
- post-fix backend `dotnet test Portal.Tests/Portal.Tests.csproj --filter "FIX046|FIX045|FB053|FIX043"`;
- build `dotnet build Portal/Portal.csproj --no-restore`;
- no `Database/` or `.env.example` changes.

**Backlog closeout**: not applicable for bugfix.

**Agent context**: no `AGENTS.md` change needed.

## Tracking complexity

| Violation | Why? | Why a simpler option was rejected |
|-----------|--------------|----------------------------------------|
| No. | No. | No. |
