# FB-056 Dashboard Abandoned Sessions KPI

** Branch**: `FB-056-dashboard-abandoned-sessions` | **Date**: 2026-06-25 | ** Specification**: `specs/FB-056-dashboard-abandoned-sessions/spec.md`
**Input data**: specification from `specs/FB-056-dashboard-abandoned-sessions/spec.md`

## Summary

On the `Portal -> Dashboard` page, replace the top KPI plate `Median time` with `Abandoned sessions`. The new KPI uses the same selected-periodstarted-session cohort as `Completion rate`: main meaning - whole-percent abandoned sessions, additional text -`N of M sessions abandoned`. The order of the upper KPIs becomes `Completion rate`, `Abandoned sessions`, `Active chats`, `Average time`. The change remains read-only Dashboardpresentation/query update and does not alter FB-055 abandoned lifecycle, Database schema, settings, navigation or filters.

## Technical context

**Language/version**: C# / .NET 8  
**Basic dependencies**: ASP.NET Core MVC, Razor Views, EF Core, Identity, Serilog, Bootstrap/INSPINIA, Font Awesome  
**Warehouse**: MS SQL via EF Core for existing `ChatSessions`; schema changes absent; `Database` project remains source of truth, EF migrations not used  
**Testing**: `dotnet build Portal.sln --no-restore`; `dotnet test Portal.Tests/Portal.Tests.csproj --filter "FB056"|DashboardAnalytics"; after preparedness `GET http://localhost:64921/Chats` launch `dotnet test Portal.UiTests/Portal.UiTests.csproj --setting Portal.UiTests/portal-ui.local.runsettings --filter FB056"  
**Target platform**: ASP.NET Core web application  
**Type of project**: ASP.NET Core MVC modular monolith  
**Productivity objectives**: latency/SLA beyond existing Dashboard behavior; `Abandoned sessions` computes from already loaded started-session projections and must not add avoidable extra DB round-trips  
**Limitations**: Save route `{controller=Home}/{action=Main}/{id?}`, layout/sidebar/topbar, Identity flow, Database-project schema workflow, existing Dashboard filter behavior, no new frontend framework/dependency, no FB-055 lifecycle changes  
**Scale/volume**: Portal Dashboard view model/query/view, backend Dashboard tests, feature-specific Portal.UiTests, Spec Kit artifacts; no Database, `.env.example`, ChatWebApp, notification, export or Sessions list/detail changes

## Constitutional review

GATE: passed to Phase 0 research. Repeated after Phase 1 design; no new violations found *

- **Architecture of MVC/Razor**: PASS - changes stay in existing `Portal` MVC/Razor Dashboard path.
- **BRD Product.Name counted**: PASS - supports `docs/Product.Name-BRD.md` section 5.9.2 chat/session metrics and `US-017` completion/drop-off analytics.
- **Feature Backlog item selected**: PASS - `docs/Feature-Backlog.md`, item `FB-056: Dashboard Abandoned sessions KPI`.
- **Feature Backlog Closeout Planned**: PASS - after successful implementation and verification, update only `FB-056` from `[ ]` to `[x]` before final commit; if blocked, leave open and record blocker.
- **Bug Backlog item selected for bugfix**: NOT APPLICABLE - backlog feature, not bugfix.
- **Spec/branch naming complies with FB/FIX rule n**: PASS - branch and spec directory use `FB-056-dashboard-abandoned-sessions`.
- **Dedicated git branch created for bugfix**: NOT APPLICABLE.
- **Final commit for bugfix scheduled**: NOT APPLICABLE.
- **MVP/US market/out-of-scope checked**: PASS - improves MVP owner analytics for US SMB owners; campaign/billing/compliance/external integrations remain out of scope.
- **UI/navigation agreed to plan**: PASS - spec clarifications record owner-selected replacement of `Median time`, no fifth card and no navigation/filter changes.
- **Visual style of INSPINIA/Bootstrap/Font Awesome saved**: PASS - reuse existing `ibox`, Bootstrap grid, Font Awesome metric-card pattern.
- **Portal UI Conventions Complied with**: PASS - no new tabs/modal/confirmation dialog/notifications; existing Dashboard layout conventions remain.
- **UILib examples reviewed for UI/navigation**: PASS - `UILib/metrics.html` reviewed for compact metrics/KPI blocks; existing Portal Dashboard card pattern remains authoritative.
- **UI tests for UI changes scheduled**: PASS - add `Portal.UiTests/FB-056-dashboard-abandoned-sessions.cs`; readiness check `GET http://localhost:64921/Chats`; compose fallback `docker compose -f Util/docker-compose.yml up --build -d`.
- **Pre-fix UI reproduction for bugfix executed/planned**: NOT APPLICABLE.
- **Post-fix UI regression scheduled for bugfix**: NOT APPLICABLE.
- **Playwright browser-launch contract saved**: PASS - planned feature UI tests must use `Portal.UiTests/UiBrowserLauncher.cs`; no direct `playwright.Chromium.LaunchAsync(...)`.
- **No accidental complication/distributed components**: PASS - no microservice, queue, workflow engine or new shared UI framework.
- **Security/config/data Rules Complied with**: PASS - owner-scoped Dashboard queries remain; no secrets/config additions; no state-changing action.
- **`.env.example` Updated for New Connections/Integrations**: NOT APPLICABLE - no new external connection, secret or bootstrap variable.
- **Database Project: Source of Truth for Schema**: NOT APPLICABLE - no schema change; verification checks absence of Database project changes.
- **Business settings/tariffs are stored in the database**: NOT APPLICABLE - no new business setting.
- **Schema sync with remote target database planned**: NOT APPLICABLE - no schema/data seed sync required.
- **EF Core Models and Database Project aligned**: PASS - runtime query continues using existing EF model; no SQL/model schema mismatch introduced.
- **Logging and error handling planned**: PASS - reuse existing Dashboard analytics load/error diagnostics; no new business event required.
- **Runtime service debug panel applied correctly**: NOT APPLICABLE - no extended runtime debug panel needed.
- **Tests/tests added or scheduled**: PASS - backend Dashboard tests and feature-specific UI tests are planned.
- **Documentation and specifications in Russian**: PASS - Spec Kit artifacts are in Russian with technical identifiers in English.

## Structure of the project

### Documentation of this feature

```text
specs/FB-056-dashboard-abandoned-sessions/
├── spec.md
├── plan.md
├── research.md
├── data-model.md
├── quickstart.md
├── contracts/
│   └── dashboard-kpi-contract.md
└── tasks.md
```

### Source code from the repository root

```text
Portal/
├── Models/
│   └── Dashboard/
│       └── DashboardAnalyticsViewModels.cs     # add AbandonedSessions KPI model; remove Median time from top KPI row contract
├── Services/
│   └── Dashboard/
│       └── DashboardAnalyticsQueryService.cs   # build Abandoned sessions card from started-session cohort
└── Views/
    └── Home/
        └── Main.cshtml                         # render top KPI order: Completion, Abandoned, Active, Average

Portal.Tests/
└── Dashboard/
    └── FB056_DashboardAbandonedSessionsKpiTests.cs

Portal.UiTests/
└── FB-056-dashboard-abandoned-sessions.cs
```

**Decision on structure**: changes are localized in the existing Dashboard query/view model/Razor view because the feature changesalready loaded Dashboard analytics and top KPI presentation. Existing `DashboardMetricCardViewModel` remains sufficient; new reusablepartial/component is unnecessary unless implementation discovers duplicated card markup outside Dashboard. Feature-specifictests are separated under `FB056` to avoid changing FB-019 coverage intention.

## Phase 0: Research

Research completed in `specs/FB-056-dashboard-abandoned-sessions/research.md`.

- KPI denominator resolved: use the same selected-period started-session cohort as `Completion rate`.
- Abandoned source resolved: count sessions whose existing Dashboard status mapping is `Abandoned`, without inferring/mutating lifecycle state and without reintroducing FB-055 scanner behavior.
- UI card/order resolved: reuse existing `ibox` metric-card layout and replace `Median time` in the top row; no fifth KPI, no new section, no navigation/filter change.
- Empty/zero state resolved: no started sessions uses the same unknown/no-data convention as `Completion rate`; started sessions with zero abandoned shows real `0%`.
- Test strategy resolved: add focused backend analytics tests and feature-specific Playwright tests using `UiBrowserLauncher`.

## Phase 1: Design

**Data model**: documented in `specs/FB-056-dashboard-abandoned-sessions/data-model.md`. Add/replace Dashboard read-side property `AbandonedSessions` using existing `DashboardMetricCardViewModel`; no EF/Database model changes. `SessionProjection` keeps existing fields (`Status`, `AiState`, `StartedUtc`, `LastActivityUtc`, `CompletedUtc`) and can count abandoned through `ChatSessionDashboardStatusMapper`.

**Contracts**: documented in `specs/FB-056-dashboard-abandoned-sessions/contracts/dashboard-kpi-contract.md`. Contract covers Dashboard route/filter invariants, top KPI order, metric keys/text semantics, empty/zero states and exclusions.

**Quick start/checkout**: documented in `specs/FB-056-dashboard-abandoned-sessions/quickstart.md`. Includes build, backend tests, UI readiness check, compose fallback, Playwright runsettings/filter, Database/no-env/no-old-top-KPI checks and backlog closeout.

**Backlog closeout**: after successful implementation and verification, update only `docs/Feature-Backlog.md` item `FB-056` to `[x]` before final commit. If implementation is blocked, leave `[ ]` and document blocker/residual risk.

**Agent context**: `AGENTS.md` updated between `<!-- SPECKIT START -->` and `<!-- SPECKIT END -->` to reference `specs/FB-056-dashboard-abandoned-sessions/plan.md`.

## Post-Design Constitution Check

- PASS - design stays inside existing MVC/Razor Dashboard files and does not touch route/layout/sidebar/topbar/Identity flow.
- PASS - UI decision was already clarified and references `UILib/metrics.html`; no unresolved UI/navigation choice remains.
- PASS - no Database schema, EF migration, `.env.example`, external dependency, notification channel or distributed component is introduced.
- PASS - owner-scoped access and PII-safe aggregate logging remain unchanged.
- PASS - backend and UI verification are planned with feature-specific tests and the shared `UiBrowserLauncher` requirement.
- PASS - backlog closeout is explicit and remains open until implementation finishes.

## Tracking complexity

There are no violations of the Constitution or agreed exceptions.
