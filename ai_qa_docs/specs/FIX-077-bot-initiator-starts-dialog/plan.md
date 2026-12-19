# FIX-077 Bot Initiator Starts Dialog

** Branch**: `FIX-077-bot-initiator-starts-dialog` | **Date**: 2026-07-24 | ** Specification**: `spec.md`  
**Input data**: specification from `specs/FIX-077-bot-initiator-starts-dialog/spec.md`

## Summary

Fix ChatWebApp runtime so that `DialogInitiator.Bot` runs the initial AI question even when `OpeningMessage` is empty. existingOpening message script is saved; for empty opening, the first visible message will be generated assistant questionsequence `1`.

## Technical context

**Language/version**: C# / .NET 8  
**Basic dependencies**: ASP.NET Core Razor Pages, MVC API endpoint, EF Core, Playwright UI tests  
**Warehouse**: MS SQL via EF Core; schema changes not planned  
**Testing**: `Portal.Tests`, `Portal.UiTests` via `UiBrowserLauncher`  
**Target platform**: Portal + ChatWebApp ASP.NET Core apps  
**Type of project**: ASP.NET Core MVC/Razor modular monolith  
**Productivity objectives**: no extra DB lookup beyond existing session/link/template load; initial stream remains async after first page render  
**Limitations**: preserve public link/session token model, quota checks, bot pause, no frontend pipeline, no DB schema  
**Scale/volume**: ChatWebApp session entry DTO/view-model flag, initial-question orchestration path, prompt builder overload, tests/docs

## Constitutional review

- **Architecture of MVC/Razor**: PASS - changes stay in ChatWebApp Razor Page/services and Portal orchestration service.
- **BRD Product.Name counted**: PASS - fixes public AI-managed intake behavior.
- **Feature Backlog item selected**: PASS - related `FB-005` and `FB-007`.
- **Feature Backlog Closeout Planned**: NOT APPLICABLE.
- **Bug Backlog item selected for bugfix**: PASS - `docs/Bug-Backlog.md` item `FIX-077`.
- **Spec/branch naming complies with FB/FIX rule n**: PASS - `FIX-077-bot-initiator-starts-dialog`.
- **Dedicated git branch created for bugfix**: PASS - current branch `FIX-077-bot-initiator-starts-dialog`.
- **Final commit for bugfix scheduled**: PASS - `fix(FIX-077): bot initiator starts dialog`.
- **MVP/US market/out-of-scope checked**: PASS.
- **UI/navigation agreed to plan**: PASS - no new UI pattern; existing ChatWebApp stream behavior.
- **Visual style of INSPINIA/Bootstrap/Font Awesome saved**: NOT APPLICABLE to public ChatWebApp behavior.
- **Portal UI Conventions Complied with**: NOT APPLICABLE.
- **UILib examples reviewed for UI/navigation**: NOT APPLICABLE - no new UI/navigation pattern.
- **UI tests for UI changes scheduled**: PASS - `Portal.UiTests/FIX-077-bot-initiator-starts-dialog.cs`.
- **Pre-fix UI reproduction for bugfix executed/planned**: PASS - expected fail before production code.
- **Post-fix UI regression scheduled for bugfix**: PASS - same UI filter.
- **Playwright browser-launch contract saved**: PASS - use `UiBrowserLauncher`.
- **No accidental complication/distributed components**: PASS.
- **Security/config/data Rules Complied with**: PASS.
- **`.env.example` Updated for New Connections/Integrations**: NOT APPLICABLE.
- **Database Project: Source of Truth for Schema**: NOT APPLICABLE - no schema change.
- **Database project does not include environment-specific SQL security bindings**: NOT APPLICABLE.
- **SSDT/MSBuild check selected correctly**: NOT APPLICABLE.
- **Business settings/tariffs are stored in the database**: NOT APPLICABLE.
- **Schema sync with remote target database planned**: NOT APPLICABLE.
- **EF Core Models and Database Project aligned**: NOT APPLICABLE.
- **Logging and error handling planned**: PASS - reuse existing orchestration logs/debug entries.
- **Runtime service debug panel applied correctly**: PASS - no new panel, existing session debug only.
- **Tests/tests added or scheduled**: PASS.
- **Documentation and specifications in Russian**: PASS.

## Structure of the project

```text
specs/FIX-077-bot-initiator-starts-dialog/
├── spec.md
├── plan.md
├── quickstart.md
└── tasks.md

ChatWebApp/
├── Models/ChatPageViewModels.cs
├── Pages/Link.cshtml
├── Pages/Link.cshtml.cs
└── Services/ChatSessions/ChatSessionService.cs

Portal/
├── Models/ChatSessions/ChatSessionContracts.cs
└── Services/ChatAi/
    ├── ChatOrchestrationService.cs
    └── ChatPromptBuilder.cs

Portal.Tests/
Portal.UiTests/FIX-077-bot-initiator-starts-dialog.cs
```

**Decision on structure**: keep the entry-state decision in ChatSessionService, surface it through existing ChatPageViewModel, and keep provider streaming in Portal orchestration.

## Phase 0: Research

- Existing `FIX-005` contract required non-empty `OpeningMessage`; `FIX-074` made it optional, creating the runtime gap.
- `ChatSessionAiRuns.TriggerMessageId` is non-null FK, so the fix avoids schema change by persisting the generated first assistant message and associating the completed initial AI run with that message.
- UI trace should not depend on real provider availability; backend fake provider verifies actual persisted initial question.

## Phase 1: Design

**Data model**: add non-schema DTO/view-model flag such as `InitialQuestionPending`; no DB objects.

**Contracts**: ChatWebApp page emits `data-initial-question-url` when Bot initiator should start. Portal `StreamInitialQuestionAsync` accepts Bot sessions with no opening message.

**Quick start/checkout**: pre/post UI filter, focused backend tests, app builds, no Database/env diff checks.

**Backlog closeout**: close only `FIX-077` after pre/post trace, focused tests, builds and commit.

## Tracking complexity

No constitution violations.
