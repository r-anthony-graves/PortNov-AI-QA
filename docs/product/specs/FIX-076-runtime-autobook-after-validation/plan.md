# FIX-076 runtime autobook after validation

** Branch**: `FIX-076-runtime-autobook-after-validation` | **Date**: 2026-07-23 | ** Specification**: `specs/FIX-076-runtime-autobook-after-validation/spec.md`  
**Input data**: specification from `/specs/FIX-076-runtime-autobook-after-validation/spec.md`

## Summary

Runtime currently treats `validate_appointment succeeded` as a result to show to the model, even when the calendar does not require confirmation. The smallest safe fix is to add a bounded server-side transition inside `ChatOrchestrationService`: after successful validation, execute `book_appointment`, persist server-authored booked/duplicate/unavailable text, and skip the model follow-up. Confirmation-required validation remains on the existing server-authored confirmation path.

## Technical context

**Language/version**: C# / .NET 8  
**Basic dependencies**: ASP.NET Core MVC, EF Core, Serilog, xUnit/FluentAssertions, Playwright UI tests  
**Warehouse**: MS SQL through existing EF Core entities; no schema changes  
**Testing**: `Portal.Tests` for runtime/action behavior; `Portal.UiTests` diagnostic via `UiBrowserLauncher`  
**Target platform**: ASP.NET Core Portal + ChatWebApp runtime  
**Type of project**: ASP.NET Core MVC modular monolith  
**Productivity objectives**: avoid an extra provider follow-up after successful no-confirmation validation; no new external calls beyond existing booking service  
**Limitations**: preserve FB-053 single prompt orchestration, FIX-045 follow-up guard, FIX-046 confirmation booking, FIX-047 action routing, existing Database project workflow  
**Scale/volume**: runtime action result handling, focused backend regression, Session Debug Panel UI diagnostic, Spec Kit docs

## Constitutional review

- **Architecture of MVC/Razor**: PASS - runtime service and tests only; no new MVC UI.
- **BRD Product.Name counted**: PASS - appointment booking must create calendar records after server validation.
- **Feature Backlog item selected**: PASS - related `FB-053`.
- **Feature Backlog Closeout Planned**: NOT APPLICABLE - bugfix.
- **Bug Backlog item selected for bugfix**: PASS - `docs/Bug-Backlog.md` item `FIX-076`, status open.
- **Spec/branch naming complies with FB/FIX rule n**: PASS - `FIX-076-runtime-autobook-after-validation`.
- **Dedicated git branch created for bugfix**: PASS - current branch `FIX-076-runtime-autobook-after-validation`.
- **Final commit for bugfix scheduled**: PASS - `fix(FIX-076): runtime autobook after validation`, stage only FIX-076 files.
- **MVP/US market/out-of-scope checked**: PASS - MVP appointment booking; no new market-specific behavior beyond existing US date contract.
- **UI/navigation agreed to plan**: PASS - no UI layout/navigation change.
- **Visual style of INSPINIA/Bootstrap/Font Awesome saved**: NOT APPLICABLE.
- **Portal UI Conventions Complied with**: NOT APPLICABLE.
- **UILib examples reviewed for UI/navigation**: NOT APPLICABLE.
- **UI tests for UI changes scheduled**: PASS - diagnostic `Portal.UiTests/FIX-076-runtime-autobook-after-validation.cs`.
- **Pre-fix UI reproduction for bugfix executed/planned**: PASS - diagnostic Debug Panel trace before production-code changes.
- **Post-fix UI regression scheduled for bugfix**: PASS - same UI diagnostic plus backend regression.
- **Playwright browser-launch contract saved**: PASS - UI test uses `UiBrowserLauncher`.
- **No accidental complication/distributed components**: PASS - bounded second server action only.
- **Security/config/data Rules Complied with**: PASS - no client-controlled calendar IDs; existing executor loads scoped calendar.
- **`.env.example` Updated for New Connections/Integrations**: NOT APPLICABLE.
- **Database Project: Source of Truth for Schema**: NOT APPLICABLE - no schema changes.
- **Database project does not include environment-specific SQL security bindings**: PASS - no Database changes.
- **SSDT/MSBuild check selected correctly**: NOT APPLICABLE for schema; app build is sufficient.
- **Business settings/tariffs are stored in the database**: NOT APPLICABLE.
- **Schema sync with remote target database planned**: NOT APPLICABLE.
- **EF Core Models and Database Project aligned**: NOT APPLICABLE.
- **Logging and error handling planned**: PASS - reuse existing server action logs/debug; add sanitized decision if needed.
- **Runtime service debug panel applied correctly**: PASS - existing persistent debug panel; no new storage.
- **Tests/tests added or scheduled**: PASS.
- **Documentation and specifications in Russian**: PASS.

## Structure of the project

### Documentation of this feature

```text
specs/FIX-076-runtime-autobook-after-validation/
├── spec.md
├── plan.md
├── quickstart.md
└── tasks.md
```

### Source code from the repository root

```text
Portal/Services/ChatAi/ChatOrchestrationService.cs
Portal.Tests/ChatAi/FIX076_RuntimeAutobookAfterValidationTests.cs
Portal.UiTests/FIX-076-runtime-autobook-after-validation.cs
docs/Bug-Backlog.md
```

**Decision on structure**: keep the behavior in existing runtime orchestration. The server action executor already has both validation and booking actions; orchestration only needs a bounded validation-to-booking bridge.

## Phase 0: Research

- `CalendarServerActionExecutor.ValidateAppointmentAsync` intentionally performs availability/service validation and returns `bookedEventId=null`; it only sets `AwaitingConfirmation` when the calendar requires confirmation.
- `CalendarServerActionExecutor.BookAppointmentAsync` is the existing path that writes `CalendarEvents`, updates `ChatSessionAppointmentDraft.Status` to `Booked`, handles duplicate/unavailable outcomes and rechecks final availability.
- `ChatOrchestrationService.CreateRuntimeModelAuthoredEventsAsync` already persists server-authored confirmation for `RequiresConfirmation`; the missing branch is no-confirmation `ValidateAppointment/Succeeded`.
- The fix should not allow arbitrary model action chains. The second action is deterministic and only server-owned after a successful validation result.

## Phase 1: Design

**Data model**: no new schema or EF model changes.

**Contracts**:
- `ValidateAppointment/Succeeded` -> execute `BookAppointment` immediately with `confirmed=true`/`user_confirmed=true`;
- persist the final `BookAppointment` result through existing server-authored response builder;
- `ValidateAppointment/RequiresConfirmation` remains server-authored confirmation prompt;
- unavailable/invalid validation falls through to grounded model follow-up or server guidance without booking.

**Quick start/checkout**:
- pre-fix UI diagnostic: `dotnet test Portal.UiTests/Portal.UiTests.csproj --settings Portal.UiTests/portal-ui.local.runsettings --filter FullyQualifiedName~FIX_076_runtime_autobook_after_validation`;
- pre-fix backend expected fail: `dotnet test Portal.Tests/Portal.Tests.csproj --filter FIX076`;
- post-fix backend: `dotnet test Portal.Tests/Portal.Tests.csproj --filter "FIX076|FIX046|FIX047|FIX045|FB053"`;
- post-fix UI diagnostic: same FIX-076 UI filter;
- app build: `dotnet build Portal/Portal.csproj --no-restore`;
- no `Database/` or `.env.example` changes.

**Backlog closeout**: close `FIX-076` in `docs/Bug-Backlog.md` only after pre/post UI trace, backend tests, build/no-schema/no-env checks and commit-ready state.

**Agent context**: no `AGENTS.md` update needed; current bugfix follows existing FB-067 plan context without changing it.

## Tracking complexity

| Violation | Why? | Why a simpler option was rejected |
|-----------|--------------|----------------------------------------|
| No. | No. | No. |
