# Tasks: FB-056 Dashboard Abandoned Sessions KPI

**Input data**: Design documents from `/specs/FB-056-dashboard-abandoned-sessions/`
**Preconditions**: plan.md (required), spec.md (required), research.md, data-model.md, contracts/

**Tests**: mandatory. Ficha changes the Dashboard read-model aggregation and visible KPI row, so you need backend tests in `Portal.Tests` and feature-specific Playwright UI tests in `Portal.UiTests/FB-056-dashboard-abandoned-sessions.cs`.

**Observability**: You need to save the existing Dashboard Serilog diagnostics and verify no secrets/excessive PII are added.

**Organization**: Read-model KPI and visual ordering could be implemented and verified incrementally.

## Format: '[ID] [P?] [Story] Description'

- **[P]**: can be executed in parallel if the files are different and there is no dependency
- **[Story]**: user story to which the task relates (`US1`, `US2`)
- The description specifies the exact path to the file or explicitly states that the task does not change files.

## Phase 1: Setup (Common Infrastructure)

**Appointment**: Spec Kit context and existing Dashboard surface before behavior changes.

- [x] T001 Check active feature context `.specify/feature.json` and branch `FB-056-dashboard-abandoned-sessions`; no file changes
- [x] T002 Check the agreed UI/navigation solution, no `NEEDS CLARIFICATION` and Dashboard-only scope in `specs/FB-056-dashboard-abandoned-sessions/spec.md`; no file changes
- [x] T003 Constitution gates and implementation structure in `specs/FB-056-dashboard-abandoned-sessions/plan.md`; no file changes
- [x] T004 UI reference `UILib/metrics.html` and `docs/Portal-UI-Conventions.md` for compact KPI cards, Bootstrap grid, `ibox`, and no new UI framework; no file changes
- [x] T005 [P] Check existing Dashboard entry points `Portal/Models/Dashboard/DashboardAnalyticsViewModels.cs`, `Portal/Services/Dashboard/DashboardAnalyticsQueryService.cs`, `Portal/Views/Home/Main.cshtml`, `Portal.Tests/Dashboard/FB019_DashboardAnalyticsQueryServiceTests.cs`, and `Portal.UiTests/FB-019-analytics-dashboard.cs`; no file changes

---

## Phase 2: Foundational (Blocking Preconditions)

**Appointment**: Contracts and shared constraints before user story implementation.

**Critical: You cannot start a user story work until this phase is complete.

- [x] T006 Check top KPI contract in `specs/FB-056-dashboard-abandoned-sessions/contracts/dashboard-kpi-contract.md`; no file changes
- [x] T007 Check data model rule that `AbandonedSessions` uses existing `DashboardMetricCardViewModel` and no EF/Database schema changes in `specs/FB-056-dashboard-abandoned-sessions/data-model.md`; no file changes
- [x] T008 Check no planned changes in `Database/` and `.env.example` for FB-056; no file changes
- [x] T009 Playwright launch contract for feature UI tests: use `Portal.UiTests/UiBrowserLauncher.cs` and no direct `playwright.Chromium.LaunchAsync(...)`; no file changes
- [x] T010 Confirm existing Dashboard owner-scoped authorization path via `Portal/Controllers/HomeController.cs` and `Portal/Services/Dashboard/DashboardAnalyticsQueryService.cs`; no file changes

**Checkpoint: Foundation is ready, user stories can be implemented.

---

## Phase 3: User Story 1 - See abandoned rate on Dashboard (Priority: P1)

**Purpose**: The owner of Portal receives `Abandoned sessions` KPI with percent and count/total for the selected Dashboard period.

**Independent verification**: backend Dashboard service returns `AbandonedSessions` with whole-percent value and `N of M sessions abandoned` subtitle for owned started sessions, including zero/no-data cases.

### Tests / Verification for User History 1

- [x] T011 [P] [US1] Add backend tests for `AbandonedSessions` percent/count, whole-percent rounding, zero abandoned and no started sessions in `Portal.Tests/Dashboard/FB056_DashboardAbandonedSessionsKpiTests.cs`
- [x] T012 [P] [US1] Add backend owner-scope and `Needs attention` exclusion tests for abandoned KPI in `Portal.Tests/Dashboard/FB056_DashboardAbandonedSessionsKpiTests.cs`

### Implementation of user history 1

- [x] T013 [US1] Add `AbandonedSessions` metric property and empty/no-data defaults in `Portal/Models/Dashboard/DashboardAnalyticsViewModels.cs`
- [x] T014 [US1] Implement `BuildAbandonedSessionsCard` with completion-rate denominator, whole-percent rounding and count/total subtitle in `Portal/Services/Dashboard/DashboardAnalyticsQueryService.cs`
- [x] T015 [US1] Count abandoned sessions via `ChatSessionDashboardStatusMapper.Map(...).Status == ChatSessionDashboardUiStatus.Abandoned` in `Portal/Services/Dashboard/DashboardAnalyticsQueryService.cs`
- [x] T016 [US1] Remove `MedianCompletionTime` from the top KPI read-model construction while keeping `AverageCompletionTime` behavior unchanged in `Portal/Services/Dashboard/DashboardAnalyticsQueryService.cs`
- [x] T017 [US1] Verify Dashboard analytics logging remains aggregate-only and does not add transcript, session token, secret or excessive PII data in `Portal/Services/Dashboard/DashboardAnalyticsQueryService.cs`

**Checkpoint: User history 1 functional at service/read-model level and can be verified independently with `Portal.Tests`.

---

## Phase 4: User History 2 - Save the compact order of KPI (Priority: P2)

**Purpose**: Dashboard renders exactly four top KPI cards in order `Completion rate`, `Abandoned sessions`, `Active chats`, `Average time`, with no `Median time` top card.

**Independent verification**: Playwright opens Dashboard and verifies card order, visible abandoned percent/count, absence of `Median time`, and no desktop/mobile overflow.

### Tests / Verification for User History 2

- [x] T018 [P] [US2] Add Playwright test for Dashboard top KPI order, `Abandoned sessions` percent/count and absent `Median time` in `Portal.UiTests/FB-056-dashboard-abandoned-sessions.cs`
- [x] T019 [P] [US2] Add Playwright mobile/empty-state no-overlap and no-horizontal-overflow coverage for Dashboard KPI row in `Portal.UiTests/FB-056-dashboard-abandoned-sessions.cs`
- [x] T020 [P] [US2] Update or add Razor/view contract tests for top KPI keys/order if existing test patterns support it in `Portal.Tests/Dashboard/FB056_DashboardAbandonedSessionsKpiTests.cs`

### Implementation of user history 2

- [x] T021 [US2] Render top KPI row as `Model.CompletionRate`, `Model.AbandonedSessions`, `Model.ActiveChats`, `Model.AverageCompletionTime` in `Portal/Views/Home/Main.cshtml`
- [x] T022 [US2] Ensure metric card `data-fb019-kpi` value for new card is `abandoned-sessions` and no top-row `median-completion-time` card is rendered in `Portal/Views/Home/Main.cshtml`
- [x] T023 [US2] Seed FB-056 UI scenario with completed, abandoned, active and foreign sessions for deterministic percent/count assertions in `Portal.UiTests/FB-056-dashboard-abandoned-sessions.cs`
- [x] T024 [US2] Verify UI test file uses `Portal.UiTests/UiBrowserLauncher.cs` and does not call `playwright.Chromium.LaunchAsync(...)` directly in `Portal.UiTests/FB-056-dashboard-abandoned-sessions.cs`

**Checkpoint: user stories 1 and 2 work together; Dashboard UI shows agreed KPI order and content.

---

## Final Phase: Polish and Cross-cutting Concerns

**Appointment**: Final check and general gates.

- [x] T025 [P] Check no unintended changes in `Database/`, EF migrations and `.env.example`; no file changes
- [x] T026 [P] Check absence of runtime lifecycle changes for FB-055 abandoned scanner/session behavior in `Portal/Services/EventNotifications/AbandonedSessionEventScanner.cs` and related ChatWebApp files; no file changes
- [x] T027 [P] `docs/Portal-UI-Conventions.md` and `UILib/metrics.html` reference: existing ZZXPH2ZZ/Bootstrap/Font Awesome KPI pattern reused, no demo dependencies copied; no file changes
T028 Perform backend tests `dotnet test Portal.Tests/Portal.Tests.csproj --filter "FB056"|DashboardAnalytics"` and record result in final report; no file changes
- [x] T029 `dotnet build Portal.sln --no-restore` and record result in final report; no file changes
- [x] T030 Check UI readiness `GET http://localhost:64921/Chats`; if needed start `docker compose -f Util/docker-compose.yml up --build -d`; no file changes
- [x] T031 Run UI tests `dotnet test Portal.UiTests/Portal.UiTests.csproj --settings Portal.UiTests/portal-ui.local.runsettings --filter FB056` and stop compose via `docker compose -f Util/docker-compose.yml down` if started only for tests; no file changes
- [x] T032 Playwright browser-launch contract: feature tests use `Portal.UiTests/UiBrowserLauncher.cs` and do not call `playwright.Chromium.LaunchAsync(...)` directly in `Portal.UiTests/FB-056-dashboard-abandoned-sessions.cs`; no file changes
- [x] T033 Check UI desktop/mobile, no-data state, zero-abandoned state, error/invalid-range state and no text overlap/horizontal overflow on Dashboard; no file changes
- [x] T034 Check observability/security: Dashboard logs stay aggregate-only and no secrets/tokens/session transcript bodies/excessive PII are introduced; no file changes
- [x] T035 Update `specs/FB-056-dashboard-abandoned-sessions/quickstart.md` with actual verification results or blockers from build/backend/UI runs
- [x] T036 After successful checks, update only ZZXPH0Z item `FB-056` from `[ ]` to `[x]`; if blocked, leave open and document blocker in `specs/FB-056-dashboard-abandoned-sessions/quickstart.md` and final report

---

## Dependencies and implementation

- **Setup (Phase 1)**: no dependencies.
- **Foundational (Phase 2)**: Depends on Setup and block user stories.
- **US1 (Phase 3)**: depends on Foundational; creates backend/read-model behavior for `Abandoned sessions`.
- **US2 (Phase 4)**: depends on US1 for `AbandonedSessions` model/service output; completes visible Dashboard order and UI coverage.
- **Final Phase**: depends on selected user-story scope; full closeout requires US1 + US2.

## Parallel opportunities

- T004 and T005 can run in parallel during Setup because they only inspect different references/files.
- T011 and T012 can be drafted together in `Portal.Tests/Dashboard/FB056_DashboardAbandonedSessionsKpiTests.cs`, but implementation should keep assertions separated by behavior.
- T018, T019 and T020 can be prepared in parallel after US1 model/service naming is stable.
- T025, T026 and T027 can run in parallel because they are independent verification sweeps.

## Implementation strategy

### MVP first

1. Complete Phase 1 and Phase 2.
2. Implement US1 through T017.
3. Run focused backend checks for `AbandonedSessions` before touching UI ordering.

### Incremental delivery

1. Foundation ready.
2. Add P1 backend/read-model KPI and verify with `Portal.Tests`.
3. Add P2 Razor/UI ordering and verify with `Portal.UiTests`.
4. Finish cross-cutting checks, quickstart results and backlog closeout.

## Notes

- Do not add EF migrations, Code First schema workflow, Database schema changes or new runtime settings.
- Do not add new UI framework, icon pack, frontend build pipeline or UILib demo dependencies.
- Preserve Dashboard filters, route `{controller=Home}/{action=Main}/{id?}`, layout/sidebar/topbar and Identity flow.
- `Median time` may remain in lower-level metrics if used elsewhere; FB-056 removes it only from the Dashboard top KPI row.
- FB-056 must not change FB-055 abandoned lifecycle, timeout scanner, ChatWebApp unavailable state, event notifications, Dialog export or Sessions list/detail.
- Backlog item `FB-056` remains `[ ]` until implementation and verification finish.
