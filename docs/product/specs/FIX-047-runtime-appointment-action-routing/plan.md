# FIX-047 runtime appointment action routing

** Branch**: `FIX-047-runtime-appointment-action-routing` | **Date**: 2026-06-24 | ** Specification**: `specs/FIX-047-runtime-appointment-action-routing/spec.md`
**Input data**: specification from `/specs/FIX-047-runtime-appointment-action-routing/spec.md`

## Summary

Runtime must stop treating the model's calendar action name as the final routing decision. The smallest safe fix is a server-side appointment action policy inside the runtime path: exact date+time routes to `validate_appointment`, open availability requests route to `find_slots`, and offered-slot selections route to validation. The existing follow-up action guard remains; no unbounded server action chain is introduced.

## Technical context

**Language/version**: C# / .NET 8
**Basic dependencies**: ASP.NET Core MVC, EF Core, Serilog, Playwright UI tests
**Warehouse**: MS SQL through existing EF Core entities; no schema changes
**Testing**: xUnit/FluentAssertions in `Portal.Tests`; Playwright in `Portal.UiTests` with `UiBrowserLauncher`
**Target platform**: ASP.NET Core Portal + ChatWebApp
**Type of project**: ASP.NET Core MVC modular monolith
**Productivity objectives**: avoid extra provider repair loops for exact date/time booking; no additional external integrations
**Limitations**: preserve FB-053 single prompt behavior and FIX-045 follow-up guard; no schema/env/UI layout changes
**Scale/volume**: runtime action routing/coercion, calendar action tests, prompt docs and diagnostic UI trace

## Constitutional review

- **Architecture of MVC/Razor**: PASS - backend runtime services/tests only.
- **BRD Product.Name counted**: PASS - appointment booking remains server-validated.
- **Feature Backlog item selected**: PASS - related FB-047/048/049/052/053.
- **Feature Backlog Closeout Planned**: NOT APPLICABLE - bugfix.
- **Bug Backlog item selected for bugfix**: PASS - `docs/Bug-Backlog.md` item `FIX-047`.
- **Spec/branch naming complies with FB/FIX rule n**: PASS - `FIX-047-runtime-appointment-action-routing`.
- **Dedicated git branch created for bugfix**: PASS - current branch `FIX-047-runtime-appointment-action-routing`.
- **Final commit for bugfix scheduled**: PASS - `fix(FIX-047): runtime appointment action routing`, stage only FIX-047 files.
- **MVP/US market/out-of-scope checked**: PASS - MVP appointment booking, US date parsing.
- **UI/navigation agreed to plan**: PASS - no UI layout/navigation change.
- **Visual style of INSPINIA/Bootstrap/Font Awesome saved**: NOT APPLICABLE.
- **Portal UI Conventions Complied with**: NOT APPLICABLE.
- **UILib examples reviewed for UI/navigation**: NOT APPLICABLE.
- **UI tests for UI changes scheduled**: PASS - diagnostic UI test only.
- **Pre-fix UI reproduction for bugfix executed/planned**: PASS - `Portal.UiTests/FIX-047-runtime-appointment-action-routing.cs`.
- **Post-fix UI regression scheduled for bugfix**: PASS - same filter.
- **Playwright browser-launch contract saved**: PASS - use `UiBrowserLauncher`.
- **No accidental complication/distributed components**: PASS.
- **Security/config/data Rules Complied with**: PASS.
- **`.env.example` Updated for New Connections/Integrations**: NOT APPLICABLE.
- **Database Project: Source of Truth for Schema**: NOT APPLICABLE - no schema changes.
- **Business settings/tariffs are stored in the database**: NOT APPLICABLE.
- **Schema sync with remote target database planned**: NOT APPLICABLE.
- **EF Core Models and Database Project aligned**: NOT APPLICABLE.
- **Logging and error handling planned**: PASS - reuse debug log entries and add safe routing diagnostic if needed.
- **Runtime service debug panel applied correctly**: PASS - sanitized existing debug panel.
- **Tests/tests added or scheduled**: PASS.
- **Documentation and specifications in Russian**: PASS.

## Structure of the project

### Documentation of this feature

```text
specs/FIX-047-runtime-appointment-action-routing/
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

**Decision on structure**: keep routing policy in existing runtime/calendars services; no new project or schema.

## Phase 0: Research

- `RuntimeActionFollowUp` intentionally rejects requested server actions from the model, so support for both exact booking and availability lookup must happen before action execution, not by permitting action chains.
- `CalendarServerActionExecutor.FindSlotsAsync` already persists offered slot metadata, and `ValidateAppointmentAsync` already returns `RequiresConfirmation` with server summary when exact inputs are available.
- The runtime prompt contract needs clearer wording that `assistant_message` is always non-empty and model action names are requests subject to deterministic server routing.

## Phase 1: Design

**Data model**: no new schema; use existing appointment draft fields and offered slot metadata.

**Contracts**:
- exact `local_date` + `local_start_time` routes to `validate_appointment`;
- no exact time or explicit availability/list intent routes to `find_slots`;
- selected slot id or selected offered slot date/time routes to `validate_appointment`;
- follow-up server actions from model remain rejected unless future specs explicitly add a bounded loop.

**Quick start/checkout**:
- pre-fix backend `dotnet test Portal.Tests/Portal.Tests.csproj --filter FIX047` expected fail;
- pre/post UI diagnostic `dotnet test Portal.UiTests/Portal.UiTests.csproj --settings Portal.UiTests/portal-ui.local.runsettings --filter FullyQualifiedName~FIX_047_runtime_appointment_action_routing`;
- post-fix backend `dotnet test Portal.Tests/Portal.Tests.csproj --filter "FIX047|FIX046|FIX045|FB053"`;
- build `dotnet build Portal/Portal.csproj --no-restore`;
- no `Database/` or `.env.example` changes.

**Backlog closeout**: not applicable for bugfix.

**Agent context**: no `AGENTS.md` change needed.

## Tracking complexity

| Violation | Why? | Why a simpler option was rejected |
|-----------|--------------|----------------------------------------|
| No. | No. | No. |
