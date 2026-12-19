# FB-052 Prompt-derived flow gate

** Branch**: `FB-052-prompt-flow-gate` | **Date**: 2026-06-21 | ** Specification**: `specs/FB-052-prompt-flow-gate/spec.md`
**Input data**: specification from `specs/FB-052-prompt-flow-gate/spec.md`

## Summary

Implement a field-agnostic runtime gate that outputs structured-flow and appointment-flow from the prompt/template/calendar/transcript context.separately monitors the progress of each flow and does not allow final appointment confirmation/booking or completed-state until allprompt-derived required structured fields are not collected. Approach: Add a deterministic layer of `PromptFlowGate` overexisting `ChatPromptSectionParser`, `SimplePromptStructuredDataCollector`, `CalendarAppointmentCoordinator` and `CompletionDetectionService`; LLM prompt contract intensifies but source of truth for readinessremains server-side.

## Technical context

**Language/version**: C# / .NET 8
**Basic dependencies**: ASP.NET Core MVC, Razor Views, EF Core, Identity, Serilog, Bootstrap/INSPINIA, Font Awesome, Playwright UI tests
**Warehouse**: MS SQL via EF Core for runtime state; scheme managed by `Database` project, then synchronized with remote target database via schema compare/sync; EF migrations not used
**Testing**: `dotnet build Portal.sln --no-restore`; `dotnet test Portal.Tests/Portal.Tests.csproj --filter "FB052"|StructuredData|CalendarAppointment|CompletionDetection|ChatOrchestration|PromptFlow"`; `dotnet test Portal.UiTests/Portal.UiTests.csproj --settings Portal.UiTests/portal-ui.local.runsettings --filter FB052" after readiness check 'http://localhost:64921/Chats`Z
**Target platform**: ASP.NET Core web application, Portal + ChatWebApp runtime
**Type of project**: ASP.NET Core MVC modular monolith
**Productivity objectives**: deterministic field assessment should be performed in-process per turn without external callsand without appreciable delay compared to LLM/calendar calls; repeated parse prompt is allowed as lightweight operation
**Limitations**: save route `{controller=Home}/{action=Main}/{id?}`, layout/sidebar/topbar, Identity flow, Database-project schema workflow; do not addnew UI, new prompt builder form, new env vars, EF migrations or synchronization of `StructuredDataState` in `AppointmentDraft`
**Scale/volume**: backend runtime flow gate, prompt contract updates, existing debug/logging, backend tests and ChatWebApp e2e UI tests for structured-only, appointment-only and mixed arbitrary-field flows

## Constitutional review

GATE: must pass to Phase 0 research. Repeat after Phase 1 design. *

- **Architecture of MVC/Razor**: Changes remain in existing services/tests; controller routes/views is not extended.
- **BRD Product.Name counted**: PASS spec refers to BRD sections 4, 5.2.1, 5.2.3, 5.4, 5.6, 5.9.2, US-004, US-011, US-017, US-018, US-019.
- **Feature Backlog item selected**: PASS - `docs/Feature-Backlog.md`, item `FB-052`.
- **Feature Backlog Closeout Planned**: PASS - after successful implementation and validation, update only the `FB-052` string from `[ ]` on `[x]` to the final commit; at blocker, leave open and describe the blocker.
- **Bug Backlog item selected for bugfix**: NOT APPLICABLE is a backlog feature/change request, not `FIX-XXX`.
- **Spec/branch naming complies with FB/FIX rule n**: PASS - branch/spec dir `FB-052-prompt-flow-gate`.
- **Dedicated git branch created for bugfix**: NOT APPLICABLE.
- **Final commit for bugfix scheduled**: NOT APPLICABLE.
- **MVP/US market/out-of-scope checked**: PASS strengthens MVP chat intake/booking, without Google Calendar, payments, reminders or advanced builder.
- **UI/navigation agreed to plan**: PASS - spec captures the absence of a new UI/navigation.
- **Visual style of INSPINIA/Bootstrap/Font Awesome saved**: PASS - layout/components does not change.
- **Portal UI Conventions Complied with**: NOT APPLICABLE - tabs, confirmation dialogs, notifications and Portal actions are not changed.
- **UILib examples reviewed for UI/navigation**: NOT APPLICABLE - UI/navigation options are missing; spec clearly states that `UILib/*.html` is not required.
- **UI tests for UI changes scheduled**: UI layout does not change, but runtime-visible ChatWebApp behavior requires `Portal.UiTests/FB-052-prompt-flow-gate.cs` with readiness check and `UiBrowserLauncher`.
- **Pre-fix UI reproduction for bugfix executed/planned**: NOT APPLICABLE.
- **Post-fix UI regression scheduled for bugfix**: NOT APPLICABLE.
- **Playwright browser-launch contract saved**: PASS - All feature-specific UI tests must run the browser only through `Portal.UiTests/UiBrowserLauncher.cs`.
- **No accidental complication/distributed components**: PASS - in-process services/parsers only, no new distributed workers or queues.
- **Security/config/data Rules Complied with**: PASS - server-side derived flags only, no client-controlled flow state, logs contain field keys/counts/reason codes but not raw PII-heavy values.
- **`.env.example` Updated for New Connections/Integrations**: NOT APPLICABLE – No new env vars, secrets or integrations.
- **Database Project: Source of Truth for Schema**: NOT APPLICABLE - baseline has no schema diff.
- **Business settings/tariffs are stored in the database**: NOT APPLICABLE - new owner settings/tariffs not introduced.
- **Schema sync with remote target database planned**: NOT APPLICABLE - no Database change in baseline.
- **EF Core Models and Database Project aligned**: NOT APPLICABLE - existing models/state are reused.
- **Logging and error handling planned**: PASS - sanitized Serilog/debug entries for flow plan, required/missing counts, overrides, coordinator blocks and completion decisions.
- **Runtime service debug panel applied correctly**: NOT APPLICABLE - no new footer runtime debug panel; existing Chat Session Debug Panel may receive sanitized entries.
- **Tests/tests added or scheduled**: PASS - backend, prompt-focused and e2e UI tests are specified.
- **Documentation and specifications in Russian**: PASS - planning docs are Russian.

## Structure of the project

### Documentation of this feature

```text
specs/FB-052-prompt-flow-gate/
├── spec.md
├── plan.md
├── research.md
├── data-model.md
├── quickstart.md
├── contracts/
│   ├── prompt-contract.md
│   └── runtime-flow-gate.md
└── tasks.md
```

### Source code from the repository root

```text
Portal/
├── Services/
│   ├── ChatAi/
│   │   ├── ChatPromptSectionParser.cs
│   │   ├── ChatPromptBuilder.cs
│   │   ├── StructuredDataCollectionPromptBuilder.cs
│   │   ├── SimplePromptStructuredDataCollector.cs
│   │   ├── CompletionDetectionService.cs
│   │   ├── ChatOrchestrationService.cs
│   │   ├── PromptFlowGateService.cs                 # new
│   │   └── StructuredRequiredFieldResolver.cs        # new
│   └── Calendars/
│       └── CalendarAppointmentCoordinator.cs

Portal.Tests/
└── ChatAi/
    ├── FB052_PromptFlowGateTests.cs                  # new
    ├── StructuredDataCollectionServiceTests.cs        # update
    ├── FB050_ParallelStructuredDataCalendarTests.cs   # update/extend
    └── FB051_CompositeCompletionGateTests.cs          # update/extend

Portal.UiTests/
└── FB-052-prompt-flow-gate.cs                         # new, uses UiBrowserLauncher
```

**Decision on structure**: The code remains next to the existing Chat AI/calendar orchestration. The new field solver is notA UI/config builder builder builds a deterministic runtime plan from prompt sections and existing session state.`CalendarAppointmentCoordinator` retains ownership over appointment fields and booking, but before the final confirmation/booking gets structured gatedecision via the orchestration/gate layer.

## Phase 0: Research

- Required structured field derivation: completed in `research.md`; source is `### Extraction rules ###` only, with deterministic parser for explicit required/collect wording and arbitrary field names.
- Appointment flow enablement: completed in `research.md`; active calendar assignment plus booking intent in prompt/template or explicit user appointment request in transcript.
- Mixed-flow ordering: completed in `research.md`; appointment draft may collect appointment basics, but final confirmation/booking is blocked by missing structured required fields.
- Prompt contract vs deterministic server contract: completed in `research.md`; prompt guidance is necessary but server-side recomputation overrides provider readiness.
- Persistence/no schema decision: completed in `research.md`; use existing `BusinessDataJson`, `MissingFieldsJson`, `IsComplete`; no Database diff unless implementation discovers an unavoidable blocker and spec/plan are updated first.
- UI/navigation: no unresolved decision; no UILib review required because no new UI/navigation is planned.

## Phase 1: Design

**Data model**: in-memory/runtime entities are defined in `data-model.md`: `PromptFlowPlan`, `StructuredFieldRequirement`, `StructuredDataProgress`, `AppointmentFlowSignal`, `FlowCompletionSnapshot`. Existing persisted models remain `ChatSessionStructuredDataState`, `ChatSessionAppointmentDraft`, `ChatTemplateCalendarSetting`, `CalendarEvent` and `ChatMessage`.

**Contracts**: `contracts/prompt-contract.md` defines dialog/extraction/calendar prompt obligations. `contracts/runtime-flow-gate.md` defines internal service behavior for required-field resolution, structured progress, appointment enablement, coordinator blocking and completion gate decisions.

**Quick start/checkout**: `quickstart.md` includes build, backend tests, e2e UI tests, readiness check for `http://localhost:64921/Chats`, compose fallback through `Util/docker-compose.yml`, `UiBrowserLauncher` requirement, `.env.example` no-op check and Database no-diff check.

**Backlog closeout**: after implementation and verification, update only `docs/Feature-Backlog.md` item `FB-052` from `[ ]` to `[x]` before final commit. If implementation is blocked, leave `[ ]` and document blocker/residual risk.

**Agent context**: update `AGENTS.md` between `<!-- SPECKIT START -->` and `<!-- SPECKIT END -->` to reference `specs/FB-052-prompt-flow-gate/plan.md`.

## Revising the Constitution after Phase 1

- **Architecture of MVC/Razor**: PASS - design stays inside services/tests.
- **BRD Product.Name counted**: PASS - no BRD deviation introduced.
- **Feature Backlog Closeout Planned**: PASS - explicit closeout remains in plan/quickstart.
- **UI/navigation agreed to plan**: PASS - no UI/navigation change.
- **Portal UI Conventions / UILib**: NOT APPLICABLE - no new Portal UI pattern.
- **Playwright browser-launch contract saved**: PASS - quickstart/contracts require `UiBrowserLauncher`.
- **Security/config/data Rules Complied with**: PASS - server-side plan only; sanitized logs.
- **Database project/schema sync**: NOT APPLICABLE - no schema change baseline.
- **Logging and error handling planned**: PASS.
- **Tests/tests added or scheduled**: PASS.
- **Documentation and specifications in Russian**: PASS.

## Tracking complexity

There are no violations of the Constitution.
