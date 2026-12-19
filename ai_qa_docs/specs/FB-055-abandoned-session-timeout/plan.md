# FB-055 Automatic Abandoned Status for Inactive Chat Sessions

** Branch**: `FB-055-abandoned-session-timeout` | **Date**: 2026-06-25 | ** Specification**: `specs/FB-055-abandoned-session-timeout/spec.md`
**Input data**: specification from `specs/FB-055-abandoned-session-timeout/spec.md`

## Summary

Transfer an existing abandoned scan from timeout only to real lifecycletransition: `Active` session, in which `LastActivityUtc` is older than `ChatEvents/AbandonedTimeout` minutes, receives `Status = AbandonedPlaceholder`, after which it is sentan existing `ChatAbandoned / Inactivity Timeout` event with occurrence key `session:{sessionId}:abandoned`. Timeout is stored as a business setting in minutes.The `ChatEvents/AbandonedTimeoutHours` runtime is no longer available. `Needs attention` (Z`AiState = FailedRecoverable`) and final statuses are not translated. ChatWebApp for abandonedThe session displays a separate unavailable-state “I failed to log in to chat” without transcript/composer/upload controls.

## Technical context

**Language/version**: C# / .NET 8
**Basic dependencies**: ASP.NET Core MVC, Razor Pages/Views, EF Core, Identity, Serilog, hosted services, Bootstrap/INSPINIA, Font Awesome, existing event notification/email/webhook delivery infrastructure
**Warehouse**: MS SQL via EF Core for `ChatSessions`, event notification attempts and runtime settings; schema managed`Database` project, then synchronized with target database via schema compare/sync; EF migrations are not used
**Testing**: `dotnet build Portal.sln --no-restore`; `dotnet test Portal.Tests/Portal.Tests.csproj --filter "FB055"|AbandonedSession"; after readiness `GET http://localhost:64921/Chats` launch `dotnet test Portal.UiTests/Portal.UiTests.csproj --setting Portal.UiTests/portal-ui.local.runsettings --filter FB055'
**Target platform**: ASP.NET Core web application + ChatWebApp public Razor Pages app
**Type of project**: ASP.NET Core MVC modular monolith; ChatWebApp remains a separate project within the current Solution.
**Productivity objectives**: Eligible sessions are transferred to `AbandonedPlaceholder` no later than 1 minute after the expiration of the configured timeout under normal runtime; scanner processes bounded batches and does not block client requests
**Limitations**: save route/layout/sidebar/topbar/Identity flow; do not add EF migrations, Code First, new frontend framework, newnotification channels, `AbandonedUtc`, transcript/attachment cleanup, manual recovery of abandoned session or auto-create newsession at re-entry
**Scale/volume**: Portal background scanner/settings/dashboard/export/metrics, ChatWebApp entry/message/attachment/stream rejection, Database settings seed, Portal.Tests, Portal.UiTests, Spec Kit artifacts

## Constitutional review

GATE: passed to Phase 0 research. Repeated after Phase 1 design; no new violations found *

- **Architecture of MVC/Razor**: PASS - Changes remain in existing `Portal` services/Razor UI and `ChatWebApp` Razor Pages; no new service outside Solution is added.
- **BRD Product.Name counted**: PASS - supported by `docs/Product.Name-BRD.md` sections 5.9.2, 5.9.5, `US-009`, `US-011`, `US-017`, `US-018` and existing `ChatAbandoned / Inactivity Timeout` event catalog.
- **Feature Backlog item selected**: PASS - `docs/Feature-Backlog.md`, `ZFB-055: Automatic Abandoned Status for Inactive Chat Sessions'.
- **Feature Backlog Closeout Planned**: PASS - after successful implementation and validation, update only item `FB-055` from `[ ]` to `[x]` until final commit; at blocker, leave open and describe blocker.
- **Bug Backlog item selected for bugfix**: NOT APPLICABLE is a backlog feature, not a bugfix.
- **Spec/branch naming complies with FB/FIX rule n**: PASS - `specs/FB-055-abandoned-session-timeout`, branch `FB-055-abandoned-session-timeout`.
- **Dedicated git branch created for bugfix**: NOT APPLICABLE.
- **Final commit for bugfix scheduled**: NOT APPLICABLE.
- **MVP/US market/out-of-scope checked**: PASS improves MVP session lifecycle, owner analytics and event notifications for US SMB owners; CRM recovery, campaign automation and compliance-heavy flows remain out of scope.
- **UI/navigation agreed to plan**: PASS - spec clarifications select separate ChatWebApp unavailable state/page `Unable to log in to chat`; Portal navigation is unchanged.
- **Visual style of INSPINIA/Bootstrap/Font Awesome saved**: PASS - Portal uses existing status label mapper; ChatWebApp reuses existing link page state pattern and CSS.
- **Portal UI Conventions Complied with**: PASS - no new Portal tabs/modal/confirmation dialog; no page-width operation banners; existing label/status conventions remain.
- **UILib examples reviewed for UI/navigation**: PASS - reviewed `UILib/chat_view.html`, `UILib/empty_page.html`, `UILib/404.html`, `UILib/badges_labels.html`, `UILib/notifications.html`.
- **UI tests for UI changes scheduled**: PASS - add `Portal.UiTests/FB-055-abandoned-session-timeout.cs`; readiness check `GET http://localhost:64921/Chats`; compose fallback `docker compose -f Util/docker-compose.yml up --build -d`.
- **Pre-fix UI reproduction for bugfix executed/planned**: NOT APPLICABLE.
- **Post-fix UI regression scheduled for bugfix**: NOT APPLICABLE.
- **Playwright browser-launch contract saved**: PASS - planned UI tests must use `Portal.UiTests/UiBrowserLauncher.cs`; no direct `playwright.Chromium.LaunchAsync(...)`.
- **No accidental complication/distributed components**: PASS - reuse existing hosted scanner and notification delivery/retry infrastructure; no queues, microservices or external workflow components.
- **Security/config/data Rules Complied with**: PASS - owner-scoped Portal queries remain, ChatWebApp token checks remain, logs and event payloads use safe ids/reason codes without transcript bodies or secrets.
- **`.env.example` Updated for New Connections/Integrations**: NOT APPLICABLE - no new env variables, secrets or external connections.
- **Database Project: Source of Truth for Schema**: PASS - runtime setting seed/backfill is planned in `Database/dbo/PostDeployment/SeedSettings.sql`; no EF migration path.
- **Business settings/tariffs are stored in the database**: PASS - canonical timeout is `ChatEvents/AbandonedTimeout` in MS SQL runtime settings.
- **Schema sync with remote target database planned**: PASS - deployment/sync must verify `ChatEvents/AbandonedTimeout = 5`; no table schema diff expected.
- **EF Core Models and Database Project aligned**: PASS - existing `ChatSessionStatus.AbandonedPlaceholder = 4` is reused; no new model property or SQL column.
- **Logging and error handling planned**: PASS - scanner counts, setting fallback, transition, skipped states, dispatch failures and idempotency skips are logged via Serilog with safe ids.
- **Runtime service debug panel applied correctly**: NOT APPLICABLE - extended runtime debug panel is not needed.
- **Tests/tests added or scheduled**: PASS - backend, UI, Database seed and no-old-setting checks are planned.
- **Documentation and specifications in Russian**: PASS - Spec Kit artifacts are authored in Russian with code identifiers in English.

## Structure of the project

### Documentation of this feature

```text
specs/FB-055-abandoned-session-timeout/
├── spec.md
├── plan.md
├── research.md
├── data-model.md
├── quickstart.md
├── contracts/
│   ├── abandoned-session-lifecycle.md
│   └── chatwebapp-abandoned-entry.md
└── tasks.md
```

### Source code from the repository root

```text
Portal/
├── Services/
│   ├── EventNotifications/
│   │   ├── AbandonedSessionEventScanner.cs      # convert to status transition + event dispatch/retry
│   │   ├── EventNotificationDispatcher.cs       # preserve duplicate guard and email retry support if needed
│   │   └── EventWebhookRetryService.cs          # preserve webhook retry support for abandoned occurrences
│   ├── Settings/
│   │   └── AbandonedSessionTimeoutProvider.cs   # new small shared reader/parser, if needed
│   ├── Dashboard/
│   │   └── DashboardAnalyticsQueryService.cs    # replace hours setting, use persisted abandoned status
│   ├── DialogExport/
│   │   └── DialogExportQueryService.cs          # verify abandoned status filter/export mapping
│   └── Metrics/
│       └── PortalSnapshotMetricProducer.cs      # verify persisted abandoned metric behavior
│
ChatWebApp/
├── Models/
│   └── ChatPageViewModels.cs                    # add abandoned unavailable state helper
├── Pages/
│   ├── Link.cshtml
│   └── Link.cshtml.cs
└── Services/
    └── ChatSessions/
        └── ChatSessionService.cs                # reject abandoned entry/message/attachment/stream

Database/
└── dbo/PostDeployment/SeedSettings.sql          # seed ChatEvents/AbandonedTimeout = 5

Portal.Tests/
├── EventNotifications/
│   └── FB055_AbandonedSessionTimeoutTests.cs
├── ChatSessions/
│   └── FB055_ChatWebAppAbandonedEntryTests.cs
├── Dashboard/
│   └── FB055_AbandonedDashboardAnalyticsTests.cs
└── DialogExport/
    └── FB055_AbandonedDialogExportTests.cs

Portal.UiTests/
└── FB-055-abandoned-session-timeout.cs
```

**Decision on structure**: the main backend-path remains in the existing `AbandonedSessionEventScanner` because it already owns abandonedCandidate and existing `ChatAbandoned` dispatch. Shared timeout provider is required only if the implementation otherwise begins to duplicateparsing/default logic between scanner and dashboard. ChatWebApp changes locally to the existing link/session flow. Database receives thedata seed change, not schema change.

## Phase 0: Research

Research completed in `specs/FB-055-abandoned-session-timeout/research.md`.

- Scanner ownership resolved: reuse `AbandonedSessionEventScanner` and extend it to perform persisted status transitions.
- Timeout setting resolved: canonical `ChatEvents/AbandonedTimeout` in minutes, default 5; hard replace old hours setting.
- Idempotency resolved: update only `Active` rows, dispatch by stable occurrence key, reuse `EventNotificationDeliveryAttempts` duplicate indexes, retry abandoned sessions without a recorded attempt, and keep failed email/webhook delivery attempts retryable until accepted or terminal retry exhaustion.
- ChatWebApp UX resolved: introduce `abandoned` unavailable state/page title `Failed to enter chat`; no transcript/composer/upload controls.
- Database uncertainty resolved: no table/column/index change expected; post-deploy seed/backfill only.
- Dashboard/export/metrics resolved: persisted `AbandonedPlaceholder` is source of truth; stale active fallback, if retained for legacy analytics, must use the new minute setting and must not relabel `Needs attention`.

## Phase 1: Design

**Data model**: documented in `specs/FB-055-abandoned-session-timeout/data-model.md`. Reuse existing `ChatSession` fields (`Status`, `AiState`, `LastActivityUtc`, `UpdatedUtc`) and `ChatSessionStatus.AbandonedPlaceholder = 4`; add no `AbandonedUtc`. Use runtime setting row `ChatEvents/AbandonedTimeout` with value `5`. Use existing `EventNotificationDeliveryAttempts` as DB-backed delivery/idempotency evidence. Add ChatWebApp state `abandoned` to view/result models without exposing transcript.

**Contracts**: documented in `specs/FB-055-abandoned-session-timeout/contracts/abandoned-session-lifecycle.md` and `specs/FB-055-abandoned-session-timeout/contracts/chatwebapp-abandoned-entry.md`. Contracts cover scanner eligibility/cadence, transition atomicity, event occurrence key, email/webhook retry behavior, Dashboard/export/metric expectations, ChatWebApp entry/message/attachment/stream rejection and UI state.

**Quick start/checkout**: documented in `specs/FB-055-abandoned-session-timeout/quickstart.md`. Includes build, backend tests, UI readiness check, compose fallback, Playwright runsettings/filter, Database setting seed checks, `.env.example` no-change check and old setting removal checks.

**Backlog closeout**: after successful implementation and verification, update only `docs/Feature-Backlog.md` item `FB-055` to `[x]` before final commit. If implementation is blocked, leave `[ ]` and document blocker/residual risk.

**Agent context**: `AGENTS.md` updated between `<!-- SPECKIT START -->` and `<!-- SPECKIT END -->` to reference `specs/FB-055-abandoned-session-timeout/plan.md`.

## Post-Design Constitution Check

- PASS - design stays inside MVC/Razor/ChatWebApp projects and reuses existing hosted service and event infrastructure.
- PASS - UI decision was already clarified; Portal navigation is unchanged and ChatWebApp uses existing unavailable-state pattern.
- PASS - business setting stays in Database/MS SQL and old hour setting is hard-replaced in runtime code.
- PASS - no new schema object, `.env` variable, external dependency, queue, notification channel or frontend framework is introduced.
- PASS - backend and UI verification are planned with feature-specific tests and `UiBrowserLauncher` requirement.
- PASS - backlog closeout is explicit and remains open until implementation finishes.

## Tracking complexity

There are no violations of the Constitution or agreed exceptions.
