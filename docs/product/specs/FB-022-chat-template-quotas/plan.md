# Implementation plan: Application of quotas to chat templates

** Branch**: `FB-022-chat-template-quotas` | **Date**: 2026-05-27 | ** Specification**: [spec.md](./spec.md)
**Input data**: specification from `specs/FB-022-chat-template-quotas/spec.md`

## Summary

FB-022 connects the `ActiveChats` tariff limit to the real chat templates state: active chat = non-archive `ChatTemplate`.Enforcement is performed before creating a new template, `/Usage` shows live-count on `ChatTemplates`, and ZZXPH4ZZ/ZZXPH5ZZ for the new template.`ActiveChats` is not used. The UI remains in the existing `/Chats` section: the list shows the quota summary/alert and disables`New template` at the reached limit; direct `/Chats/Create` shows the blocked state without editable create flow. Implementation alsoOwner-approved acceptance condition: `QuotaService` must apply the same active visible conditionFree fallback for `MonthlyMessages`, so that the first chat flow is not blocked due to the absence of explicit `UserPlanAssignment`.

## Technical context

**Language/version**: C# / .NET 8
**Basic dependencies**: ASP.NET Core MVC, Razor Views, EF Core, Identity, Serilog, Bootstrap/INSPINIA, Font Awesome
**Warehouse**: MS SQL via EF Core for `ChatTemplates`, `PlanLimits`, `UserPlanAssignments` and `UsageLimitDisplaySettings`; schema source of truth remains `Database`, EF migrations not used
**Testing**: `dotnet test Portal.Tests/Portal.Tests.csproj` for backend/service/schema checks including `ActiveChats`, `UsageLimit`, `QuotaService` Free fallback and Chat AI runtime acceptance; `dotnet test Portal.UiTests/Portal.UiTests.csproj --settings Portal.UiTests/portal-ui.local.runsettings --filter FullyQualifiedName~FB_022_chat_template_quotas` for Playwright UI checks via `UiBrowserLauncher`
**Target platform**: ASP.NET Core web application
**Type of project**: ASP.NET Core MVC modular monolith
**Productivity objectives**: quota summary for `/Chats` and `/Usage` must be computed by one owner-scoped count query andplan-limit lookup without N+1 on templates; user sees blocked state in one go to `/Chats` or `/Chats/Create`
**Limitations**: save route `{controller=Home}/{action=Main}/{id?}`, layout/sidebar/topbar, Identity flow, Database-project schema workflow; do not addnew template lifecycle status, do not write `ActiveChats` in monthly quota counters/events, do not add frontend pipeline
**Scale/volume**: owner-scoped service for active chat quota snapshot/guard, changes to `ChatsController` GET/POST/Create/Index/Delete, `/Usage` live-countrow, display seed for `ActiveChats`, runtime `QuotaService` Free fallback for `MonthlyMessages`, focused backend/UI tests, no schema diff

## Constitutional review

GATE: must pass to Phase 0 research. Repeat after Phase 1 design. *

- **Architecture of MVC/Razor**: PASS - changes remain in `Portal/Controllers`, `Portal/Views`, `Portal/Models`, `Portal/Services` without the new frontend/backend framework.
- **BRD Product.Name counted**: PASS - BRD sections 8 and 9 require a tariff limit of active 3/10/50 chats and storage of system restrictions in the database.
- **Feature Backlog item selected**: PASS - `docs/Feature-Backlog.md`, `FB-022: Application of quotas to chat templates.
- **Feature Backlog Closeout Planned**: PASS - After successful implementation and validation, exactly item `FB-022` will be upgraded from `[ ]` to `[x]` until final commit; blocker item remains open.
- **Bug Backlog/FIX item selected**: NOT APPLICABLE is a backlog feature, not `FIX-XXX`.
- **Runtime `QuotaExhausted` scope classification**: PASS - owner-approved as in-scope FB-022 acceptance condition for end-to-end Free onboarding, not a separate `FIX-XXX`; scope limited to `MonthlyMessages` Free fallback consistency.
- **Spec/branch naming complies with FB/FIX rule n**: PASS - branch/spec dir `FB-022-chat-template-quotas`.
- **Dedicated git branch FIX created before changes**: NOT APPLICABLE.
- **Final commit for FIX scheduled**: NOT APPLICABLE.
- **MVP/US market/out-of-scope checked**: PASS - tariff limits are included in the MVP; billing/checkout and ChatWebApp UI are excluded.
- **UI/navigation agreed to plan**: PASS - spec fixes `/Chats` quota alert + disabled `New template`, direct `/Chats/Create` blocked state, without new sidebar/topbar points.
- **Visual style of INSPINIA/Bootstrap/Font Awesome saved**: PASS - Existing `wrapper`, `ibox`, Bootstrap buttons/tables and Font Awesome are used.
- **Portal UI Conventions Complied with**: PASS - Operation feedback via standard notification stack; destructive archive saves existing confirmation dialog; tabs do not change.
- **UILib examples reviewed for UI/navigation**: PASS - spec references `UILib/metrics.html`, `UILib/table_basic.html`, `UILib/form_basic.html`, `UILib/notifications.html`, `UILib/toast_notifications.html`, `UILib/tabs_panels.html`.
- **UI tests for UI changes scheduled**: PASS - add `Portal.UiTests/FB-022-chat-template-quotas.cs`, readiness `GET http://localhost:64921/Chats`, run through compose if necessary.
- **Pre-FIX UI reproduction trace completed/planned**: NOT APPLICABLE.
- **Post-FIX UI verification trace scheduled**: NOT APPLICABLE.
- **Playwright browser-launch contract saved**: PASS feature UI tests should only use `Portal.UiTests/UiBrowserLauncher.cs`.
- **No accidental complication/distributed components**: PASS - no microservices, queues, external workflow and new lifecycle status.
- **Security/config/data Rules Complied with**: PASS is the owner scope through Identity user id, CSRF for POST, business limits in MS SQL.
- **`.env.example` Updated for New Connections/Integrations**: NOT APPLICABLE – No new connections, secrets and bootstrap config.
- **Database Project: Source of Truth for Schema**: PASS - schema diff is absent; seed/display metadata changes to `Database/dbo/PostDeployment/SeedSettings.sql` if necessary.
- **Business settings/tariffs are stored in the database**: PASS - `ActiveChats` limit in `PlanLimits`, visibility/display in `UsageLimitDisplaySettings`.
- **Schema sync with remote target database planned**: Check no destructive schema diff and post-deploy seed for `ActiveChats` display metadata.
- **EF Core Models and Database Project aligned**: PASS - new persisted EF models are not required; existing `ChatTemplate.IsArchived` and settings models are used without schema changes.
- **Logging and error handling planned**: PASS - Serilog events for allowed/blocked/fallback/config/concurrency; user errors via notifications/blocked view without secrets.
- **Runtime service debug panel applied correctly**: NOT APPLICABLE - Extended debug panel is not used; Serilog is sufficient.
- **Tests/tests added or scheduled**: PASS - backend, UI, seed/schema text checks and quickstart checks are planned.
- **Documentation and specifications in Russian**: PASS.

**Re-check after Phase 1 design**: PASS - design artifacts retain the same solutions: no schema diff, no counters/events for `ActiveChats`, no threshold notifications, UI references and tests remain explicit.

## Structure of the project

### Documentation of this feature

```text
specs/FB-022-chat-template-quotas/
├── spec.md
├── plan.md
├── research.md
├── data-model.md
├── quickstart.md
├── contracts/
│   └── active-chat-quotas.md
└── tasks.md
```

### Source code from the repository root

```text
Portal/
├── Controllers/
│   └── ChatsController.cs
├── Views/
│   ├── Chats/
│   │   ├── Index.cshtml
│   │   └── Create.cshtml
│   └── Usage/
├── Models/
│   ├── Chats/
│   └── Usage/
├── Services/
│   ├── Chats/
│   ├── Quotas/
│   └── Usage/
└── Data/

Database/
└── dbo/PostDeployment/SeedSettings.sql

Portal.Tests/
├── Chats/
├── Usage/
└── Quotas/

Portal.UiTests/
└── FB-022-chat-template-quotas.cs
```

**Decision on structure**: add a small owner-scoped service/read model for `ActiveChats` next to chat/quota/usage services,Use it in `ChatsController` and `UsageLimitOverviewService`. For runtime `MonthlyMessages` update the existing `QuotaService` effective-plan resolution as follows:So that it matches the usage free fallback and does not create `UserPlanAssignment`. Schema objects not to be added; update if necessarypost-deploy display seed. UI changes limit existing `/Chats` and `/Usage`.

## Phase 0: Research

- State-based quota accounting -> `research.md`: live-count on `ChatTemplates` instead of `QuotaUsageCounters`.
- Effective plan fallback -> `research.md`: reuse existing default active Free fallback semantics from usage visibility.
- Runtime `MonthlyMessages` Free fallback -> `research.md`: owner-approved in-scope acceptance condition; use active assignment first, otherwise active visible Free plan and DB-backed `MonthlyMessages` limit, without creating `UserPlanAssignment`.
- Concurrency at last slot -> `research.md`: atomic create boundary owns count + limit re-check + insert; controller does not add the template before the guard.
- UI blocked state -> `research.md`: existing `/Chats` ibox/table + notifications/metrics references, no new navigation.
- Usage threshold eligibility -> `research.md`: `ActiveChats` visible but threshold disabled.
- Database/schema uncertainty -> resolved: no schema diff; only post-deploy display metadata seed if missing.

## Phase 1: Design

**Data model**: [data-model.md](Z./data-model.md) describes existing persisted entities (Z`ChatTemplate`, `Plan`, `PlanLimit`, `UserPlanAssignment`, `UsageLimitDisplaySetting`) and non-persistent models (ZZZZZZXPH5Z, create result).

**Contracts**: [contracts/active-chat-quotas.md](Z./contracts/active-chat-quotas.md) records MVC/UI behavior for `/Chats`, `/Chats/Create`, `/Chats/Delete/{id}`, `/Usage` and service-level expectations for quota snapshot/guard.

**Quick start/checkout**: [Zquickstart.md](Z./quickstart.md) includes build, backend tests, UI readiness/compose flow, UI filter, Database seed checks, confirmation of no `.env.example` changes and service debug panel.

**Backlog closeout**: After successful implementation and validation, update only `FB-022` to `docs/Feature-Backlog.md` from `[ ]` to `[x]`until the final commit. If the implementation is blocked, leave `[ ]` and describe the blocker.

**Agent context**: update `AGENTS.md` between `<!-- SPECKIT START -->` and `<!-- SPECKIT END -->` to point at `specs/FB-022-chat-template-quotas/plan.md`.

## Tracking complexity

No violation of the constitution. No additional complexity exceptions are required.
