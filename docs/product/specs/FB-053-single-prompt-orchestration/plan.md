# FB-053 Single prompt orchestration for AI chat and appointment booking

** Branch**: `FB-053-single-prompt-orchestration` | **Date**: 2026-06-23 | ** Specification**: `specs/FB-053-single-prompt-orchestration/spec.md`  
**Input data**: specification from `specs/FB-053-single-prompt-orchestration/spec.md`

## Summary

Model-owned orchestration runtime for normal ChatWebApp turns: Portal-authored promptbehavioral source of truth, the model returns user-facing `assistant_message`, `state_update` and optional `requested_server_action`, and the server performsvalidation/slot search/booking before any visible booking claim. Current separate LLM extractors for structured/calendar parsingNo longer need to be required happy path and no longer need to generate business-facing responses; server-generated user textplatform/hard runtime failures.

Approach: add explicit prompt/runtime contract, parser/validator for model envelope, action-first loop in `ChatOrchestrationService`, server actionexecutor over existing calendar services, bounded `find_slots` -> `available_slots` flow and documentation artifact `docs/Chat-Runtime-Prompt-Contract.md`.Existing persistent structured state, appointment draft, calendar event and debug records are reused; baseline DatabaseNo schema diff is planned.

## Technical context

**Language/version**: C# / .NET 8  
**Basic dependencies**: ASP.NET Core MVC/Razor, EF Core, Identity, Serilog, Bootstrap/INSPINIA, Font Awesome, LiteLLM-compatible provider client, Playwright UI tests  
**Warehouse**: MS SQL via EF Core for runtime state; scheme managed by `Database` project, then synchronized with remote target database via schema compare/sync; EF migrations not used  
**Testing**: `dotnet build Portal.sln --no-restore`; `dotnet test Portal.Tests/Portal.Tests.csproj --filter "FB053"|SinglePrompt|ChatOrchestration|CalendarAppointment|Prompt|StructuredData"`; `dotnet test Portal.UiTests/Portal.UiTests.csproj --settings Portal.UiTests/portal-ui.local.runsettings --filter FB053` after readiness check `http://localhost:64921/Chats`  
**Target platform**: ASP.NET Core web application, Portal + ChatWebApp runtime  
**Type of project**: ASP.NET Core MVC modular monolith  
**Productivity objectives**: normal non-action turn uses one provider call; action turns may use one internal action request model pass plus one grounded follow-up model pass. `available_slots` context remains bounded, turn-scoped and generated only after `find_slots`, avoiding broad availability dumps.  
**Limitations**: save route `{controller=Home}/{action=Main}/{id?}`, layout/sidebar/topbar, Identity flow, Database-project schema workflow; do not addNew UI, new prompt builder form, new env vars, external integrations, queues or microservices; no user-facingappointment text from coordinator during normal model-enabled turns  
**Scale/volume**: backend Chat AI orchestration, prompt/runtime contract docs, calendar action execution, structured/appointment state validation, sanitized debug/logging, backend tests and ChatWebApp e2e UI tests

## Constitutional review

GATE: must pass to Phase 0 research. Repeat after Phase 1 design. *

- **Architecture of MVC/Razor**: Changes remain in existing services/docs/tests; controller routes/views/layout is not extended.
- **BRD Product.Name counted**: PASS spec refers to BRD sections 4, 5.2, 5.4, 5.6, 5.9.2, US-004, US-011, US-017, US-018, US-019 and NFR section 7.
- **Feature Backlog item selected**: PASS - `docs/Feature-Backlog.md`, item `FB-053`.
- **Feature Backlog Closeout Planned**: PASS - after successful implementation and validation, update only item `FB-053` from `[ ]` on `[x]` to final commit; at blocker, leave open and describe blocker/residual risk.
- **Bug Backlog item selected for bugfix**: NOT APPLICABLE - is issued as backlog feature/change request, not `FIX-XXX`.
- **Spec/branch naming complies with FB/FIX rule n**: PASS - branch/spec dir `FB-053-single-prompt-orchestration`.
- **Dedicated git branch created for bugfix**: NOT APPLICABLE.
- **Final commit for bugfix scheduled**: NOT APPLICABLE.
- **MVP/US market/out-of-scope checked**: MVP prompt-based chat intake/appointment booking for the US market; no Google Calendar, payments, reminders, advanced builder or new provider integration.
- **UI/navigation agreed to plan**: PASS - spec explicitly says no new UI/navigation, existing ChatWebApp transcript behavior is the surface.
- **Visual style of INSPINIA/Bootstrap/Font Awesome saved**: PASS - no Portal layout/component changes.
- **Portal UI Conventions Complied with**: NOT APPLICABLE - tabs, confirmation dialogs, notifications and Portal actions are unchanged.
- **UILib examples reviewed for UI/navigation**: NOT APPLICABLE - no UI/navigation choice; spec records that no `UILib/*.html` reference is required.
- **UI tests for UI changes scheduled**: PASS - user-visible ChatWebApp behavior changes require `Portal.UiTests/FB-053-single-prompt-orchestration.cs`, readiness `GET http://localhost:64921/Chats`, and compose fallback via `Util/docker-compose.yml`.
- **Pre-fix UI reproduction for bugfix executed/planned**: NOT APPLICABLE.
- **Post-fix UI regression scheduled for bugfix**: NOT APPLICABLE.
- **Playwright browser-launch contract saved**: PASS - feature-specific UI tests must use `Portal.UiTests/UiBrowserLauncher.cs` and must not call `playwright.Chromium.LaunchAsync(...)` directly.
- **No accidental complication/distributed components**: PASS - in-process orchestration/services only; no external workflow engine, queue or microservice.
- **Security/config/data Rules Complied with**: PASS - ChatWebApp clients cannot set trusted state/action IDs; calendar IDs, slot IDs and action results remain owner/session scoped and server generated.
- **`.env.example` Updated for New Connections/Integrations**: NOT APPLICABLE - no new external connection, secret or bootstrap env var.
- **Database Project: Source of Truth for Schema**: NOT APPLICABLE - baseline has no schema diff; if durable action correlation becomes unavoidable, spec/plan must be updated before Database changes.
- **Business settings/tariffs are stored in the database**: NOT APPLICABLE - no new business settings/tariffs.
- **Schema sync with remote target database planned**: NOT APPLICABLE - no Database project change in baseline.
- **EF Core Models and Database Project aligned**: NOT APPLICABLE - existing persisted models are reused.
- **Logging and error handling planned**: PASS - sanitized Serilog/debug entries for context build, envelope parse/retry/reject, state apply/reject, action requested/executed, slot IDs/counts, validation result and booking/idempotency.
- **Runtime service debug panel applied correctly**: NOT APPLICABLE - no new runtime-only footer service debug panel; existing persisted Chat Session Debug Panel may show sanitized summaries already supported by FB-049.
- **Tests/tests added or scheduled**: PASS - backend, prompt/docs and ChatWebApp UI/e2e checks are planned.
- **Documentation and specifications in Russian**: PASS - planning docs are Russian, code identifiers remain English.

## Structure of the project

### Documentation of this feature

```text
specs/FB-053-single-prompt-orchestration/
├── spec.md
├── plan.md
├── research.md
├── data-model.md
├── quickstart.md
├── contracts/
│   ├── prompt-runtime-contract.md
│   └── server-action-loop.md
├── checklists/
│   └── requirements.md
└── tasks.md

docs/
└── Chat-Runtime-Prompt-Contract.md          # implementation deliverable
```

### Source code from the repository root

```text
Portal/
├── Services/
│   ├── ChatAi/
│   │   ├── ChatOrchestrationService.cs              # update: model-owned envelope/action loop
│   │   ├── ChatPromptBuilder.cs                     # update or split: unified prompt/runtime context
│   │   ├── LiteLlmStreamingClient.cs                # reuse provider message transport
│   │   ├── CompletionDetectionService.cs            # preserve deterministic completion gates
│   │   ├── PromptFlowGateService.cs                 # reuse FB-052 flow plan/structured readiness
│   │   ├── StructuredRequiredFieldResolver.cs       # reuse for machine-readable required fields
│   │   ├── ChatRuntimeEnvelopeParser.cs             # proposed new
│   │   ├── ChatRuntimePromptContractBuilder.cs      # proposed new
│   │   └── ChatRuntimeActionLoop.cs                 # proposed new or local orchestration service
│   └── Calendars/
│       ├── CalendarAppointmentCoordinator.cs        # update: no business-facing bypass on happy path
│       ├── CalendarAvailabilityService.cs           # reuse for `find_slots`
│       ├── CalendarBookingService.cs                # reuse for event creation
│       ├── AppointmentDraftService.cs               # update/bypass extractor on happy path
│       ├── AppointmentDraftMergePolicy.cs           # reuse for typed draft merge
│       └── CalendarServerActionExecutor.cs          # proposed new

Portal.Tests/
└── ChatAi/
    ├── FB053_SinglePromptOrchestrationTests.cs      # new
    ├── FB053_RuntimeEnvelopeContractTests.cs        # new or combined
    ├── FB052_PromptFlowGateTests.cs                 # update if shared gate expectations change
    ├── StructuredDataCollectionServiceTests.cs      # update legacy extractor fallback expectations
    └── FB047/FB048/FIX040/FIX043 calendar tests     # extend when action semantics touch existing behavior

Portal.UiTests/
└── FB-053-single-prompt-orchestration.cs            # new, uses UiBrowserLauncher
```

**Decision on structure**: code stays in existing Chat AI/calendar service boundaries. The new contract parser/action loop belongs next to `ChatOrchestrationService` because it owns provider calls and streaming; deterministic slot/booking actions stay in `Portal/Services/Calendars` and reuse existing availability/booking services. Project-wide docs get one canonical runtime contract document in `docs/` during implementation.

## Phase 0: Research

- Unified model-owned envelope vs separate extractor prompts: completed in `research.md`; choose one normal-turn model contract with extractor fallback only outside happy path.
- Action-first visible response flow: completed in `research.md`; requested server action triggers server execution plus follow-up model call before visible reply.
- Machine-readable prompt declarations: completed in `research.md`; exact service whitelist and required booking fields must come from documented machine-readable sections, not incidental dialog prose.
- Slot context timing: completed in `research.md`; concrete `available_slots` appear only after model-requested `find_slots`.
- State application before actions: completed in `research.md`; only validated non-terminal state can feed an action before server result.
- Invalid envelope recovery: completed in `research.md`; one strict repair retry, then safe platform failure.
- Persistence/schema: completed in `research.md`; reuse existing state/draft/event/debug records in baseline, no Database diff.
- UI/navigation: no unresolved decision; no UILib review required because no new UI/navigation is planned.

## Phase 1: Design

**Data model**: runtime-only entities are defined in `data-model.md`: `MachineReadablePromptDeclarations`, `ChatRuntimeContext`, `ModelOrchestrationEnvelope`, `UnifiedStateUpdate`, `ServerActionRequest`, `ServerActionResult`, `CalendarSlotContext`, `RuntimeEnvelopeRepairAttempt`, and `CompletionGateSnapshot`. Existing persisted entities remain `ChatSession`, `ChatMessage`, `ChatSessionStructuredDataState`, `ChatSessionAppointmentDraft`, `ChatTemplateCalendarSetting`, `Calendar`, `CalendarEvent`, `ChatSessionAiRun` and debug log entries.

**Contracts**: `contracts/prompt-runtime-contract.md` defines model-facing prompt/context/envelope parts and documents the target project doc `docs/Chat-Runtime-Prompt-Contract.md`. `contracts/server-action-loop.md` defines internal action-first loop semantics for `find_slots`, `validate_appointment` and `book_appointment`.

**Quick start/checkout**: `quickstart.md` includes solution/project build, backend tests, prompt/docs contract checks, ChatWebApp UI/e2e readiness through `/Chats`, compose fallback, `UiBrowserLauncher` guard, Database/config no-op checks and Feature Backlog closeout.

**Backlog closeout**: after implementation and successful verification, update only `docs/Feature-Backlog.md` item `FB-053` from `[ ]` to `[x]` before final commit. If implementation is blocked, leave `[ ]` and document blocker/residual risk.

**Agent context**: update `AGENTS.md` between `<!-- SPECKIT START -->` and `<!-- SPECKIT END -->` to reference `specs/FB-053-single-prompt-orchestration/plan.md`.

## Revising the Constitution after Phase 1

- **Architecture of MVC/Razor**: PASS - design stays inside existing services/docs/tests.
- **BRD Product.Name counted**: PASS - no BRD deviation introduced by design.
- **Feature Backlog Closeout Planned**: PASS - closeout remains in plan/quickstart.
- **UI/navigation agreed to plan**: PASS - no new UI/navigation; ChatWebApp transcript behavior covered by UI tests.
- **Portal UI Conventions / UILib**: NOT APPLICABLE - no new Portal UI pattern.
- **Playwright browser-launch contract saved**: PASS - quickstart/contracts require `UiBrowserLauncher`.
- **Security/config/data Rules Complied with**: PASS - server-owned actions and scoped IDs; no client-trusted calendar/action state.
- **Database project/schema sync**: NOT APPLICABLE - no schema change baseline.
- **Runtime service debug panel applied correctly**: NOT APPLICABLE - no new runtime-only footer panel; sanitized persisted debug summaries only.
- **Logging and error handling planned**: PASS.
- **Tests/tests added or scheduled**: PASS.
- **Documentation and specifications in Russian**: PASS.

## Tracking complexity

There are no violations of the Constitution.
