# FIX-043 Calendar confirmation flow

** Branch**: `FIX-043-calendar-confirmation-flow` | **Date**: 2026-06-20 | ** Specification**: [spec.md](./spec.md)  
**Input data**: specification from `specs/FIX-043-calendar-confirmation-flow/spec.md`

**Note**: This plan is filled with bugfix workflow `/speckit.fix`.

## Summary

Application confirmation loop: context-aware parser accepts natural confirmation phrases only afterserver-owned confirmation context when `RequireConfirmationBeforeAdd` is enabled, while disabled confirmation calendars keep booking withoutan extra step. Add prompt guardrail so ordinary provider does not ask for final appointment summary confirmation beforecalendar coordinator validation.

## Technical context

**Language/version**: C# / .NET 8  
**Basic dependencies**: ASP.NET Core MVC/Razor, EF Core, LiteLLM-compatible client, SignalR, xUnit/FluentAssertions, Playwright  
**Warehouse**: existing MS SQL via EF Core; no schema changes  
**Testing**:
- `dotnet test Portal.Tests/Portal.Tests.csproj --filter "FIX043|FIX042|FIX041|FIX040|FIX039|FIX038|FB047|FB048"`
- `dotnet test Portal.UiTests/Portal.UiTests.csproj --settings Portal.UiTests/portal-ui.local.runsettings --filter FullyQualifiedName~FIX_043_calendar_confirmation_flow`
- `dotnet build Portal.sln --no-restore` or documented project-level fallback if local Database tooling blocks solution build
**Target platform**: Portal + ChatWebApp runtime  
**Type of project**: ASP.NET Core MVC modular monolith plus ChatWebApp  
**Productivity objectives**: no additional provider calls or DB queries beyond scanning already-loaded recent messages for confirmation context.  
**Limitations**: no new UI controls/settings/schema; `Calendar.RequireConfirmationBeforeAdd` remains authoritative; no provider text post-processing.
**Scale/volume**: `CalendarAppointmentCoordinator`, `ChatPromptBuilder`, backend tests, one ChatWebApp UI regression, Spec Kit docs/backlog.

## Constitutional review

- **Architecture of MVC/Razor**: PASS - runtime service/prompt change only; no controllers/views/layout changes.
- **BRD Product.Name counted**: PASS - supports appointment chat flow in BRD/US-011.
- **Feature Backlog item selected**: PASS - related `FB-047`, `FB-048`, `FB-050`.
- **Feature Backlog Closeout Planned**: NOT APPLICABLE - bugfix.
- **Bug Backlog item selected for bugfix**: PASS - `docs/Bug-Backlog.md` item `FIX-043`.
- **Spec/branch naming complies with FB/FIX rule n**: PASS - `FIX-043-calendar-confirmation-flow`.
- **Dedicated git branch created for bugfix**: PASS - branch `FIX-043-calendar-confirmation-flow`.
- **Final commit for bugfix scheduled**: PASS - expected `fix(FIX-043): calendar-confirmation-flow`, stage only fix files.
- **MVP/US market/out-of-scope checked**: PASS - core appointment booking reliability, no external integrations.
- **UI/navigation agreed to plan**: PASS - no layout/navigation changes; ChatWebApp transcript behavior only.
- **Visual style of INSPINIA/Bootstrap/Font Awesome saved**: NOT APPLICABLE - no Portal visual change.
- **Portal UI Conventions Complied with**: NOT APPLICABLE - no tabs/dialogs/notifications.
- **UILib examples reviewed for UI/navigation**: NOT APPLICABLE - no new UI pattern.
- **UI tests for UI changes scheduled**: PASS - `Portal.UiTests/FIX-043-calendar-confirmation-flow.cs`, readiness `/Chats`, common launcher.
- **Pre-fix UI reproduction for bugfix executed/planned**: PASS - expected failing `FIX_043_calendar_confirmation_flow`.
- **Post-fix UI regression scheduled for bugfix**: PASS - same filter should pass.
- **Playwright browser-launch contract saved**: PASS - test uses `Portal.UiTests/UiBrowserLauncher.cs`.
- **No accidental complication/distributed components**: PASS.
- **Security/config/data Rules Complied with**: PASS - no new auth/config/data surface.
- **`.env.example` Updated for New Connections/Integrations**: NOT APPLICABLE.
- **Database Project: Source of Truth for Schema**: NOT APPLICABLE - no schema changes.
- **Business settings/tariffs are stored in the database**: PASS - uses existing `Calendar.RequireConfirmationBeforeAdd`.
- **Schema sync with remote target database planned**: NOT APPLICABLE.
- **EF Core Models and Database Project aligned**: NOT APPLICABLE.
- **Logging and error handling planned**: PASS - existing calendar logs/debug entries remain; no raw new PII logs.
- **Runtime service debug panel applied correctly**: NOT APPLICABLE.
- **Tests/tests added or scheduled**: PASS.
- **Documentation and specifications in Russian**: PASS.

## Structure of the project

### Documentation of this fix

```text
specs/FIX-043-calendar-confirmation-flow/
├── spec.md
├── plan.md
├── quickstart.md
└── tasks.md
```

### Source code

```text
Portal/
├── Services/
│   ├── Calendars/CalendarAppointmentCoordinator.cs
│   └── ChatAi/ChatPromptBuilder.cs
Portal.Tests/
└── ChatAi/
    ├── FIX043_CalendarConfirmationFlowTests.cs
    └── ChatPromptBuilderTests.cs
Portal.UiTests/
└── FIX-043-calendar-confirmation-flow.cs
```

**Decision on structure**: fix stays in existing runtime services and feature-specific tests.

## Phase 0: Research

- Existing coordinator already gates booking on `Calendar.RequireConfirmationBeforeAdd`, but confirmation parser is narrow and context-free.
- Appointment draft extraction may run before coordinator on every client turn and can reset `AwaitingConfirmation` to `ReadyForValidation`; therefore confirmation context should also detect the prior server-authored confirmation prompt in transcript.
- Prompt-builder currently forbids provider-authored availability/booking claims but does not explicitly forbid provider-authored final confirmation summaries.

## Phase 1: Design

**Data model**: no data model changes.

**Contracts**:
- Soft confirmation is accepted only when `calendar.RequireConfirmationBeforeAdd == true` and either draft was awaiting confirmation or prior assistant message contains server-owned `Please confirm this appointment`.
- Strong explicit confirmations keep existing behavior.
- Provider prompt tells LLM to collect details, not final appointment confirmation.

**Quick start/checkout**: see [quickstart.md](./quickstart.md).

**Backlog closeout**: close `FIX-043` in `docs/Bug-Backlog.md` after pre/post UI trace, backend tests, build/schema/env checks and final commit.

**Agent context**: update `AGENTS.md` plan pointer to this fix during implementation.

## Tracking complexity

There are no violations of the Constitution.
