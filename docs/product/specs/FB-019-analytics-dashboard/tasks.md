# Tasks: Analytical dashboard

**Input data**: Design documents from `/specs/FB-019-analytics-dashboard/`  
**Preconditions**: `plan.md`, `spec.md`, `research.md`, `data-model.md`, `contracts/dashboard-analytics.md`, `quickstart.md`

**Tests**: Backend logic contains branch/date validation, owner isolation and EF Core data access.`Portal.Tests` is mandatory. The UI changes the existing `Dashboard` page, so tasks on the `Portal.UiTests/FB-019-analytics-dashboard.cs` are mandatory and mustUse `Portal.UiTests/UiBrowserLauncher.cs`.

**Observability**: Separate logging, safe error handling and no body/raw JSON/PII/secrets transcript logs are required.

**Organization**: The tasks are grouped by user story so that each story can be implemented and verified independently.

## Format: '[ID] [P?] [Story] Description'

- **[P]**: can be executed in parallel if the files are different and there is no dependency
- **[Story]**: user story to which the task relates (`US1`, `US2`, `US3`, `US4`).
- The description specifies the exact path to the file or explicitly states that the task does not change files.

## Phase 1: Setup (Common Infrastructure)

**Appointment**: fix the boundaries of the feature and prepare the structure without changing behavior.

- [x] T001 Verify that the agreed UI/navigation solution for the existing `Dashboard` and reference pages `UILib/metrics.html`, `UILib/dashboard_2.html`, `UILib/widgets.html` are fixed in specs/ZZXPH4ZZ/spec.md and specs/ZZXPH5ZZ/plan.md (no file changes)
- [x] T002 Verify that AGENTS.md points to specs/ZZXPH0ZZ/plan.md and does not refer to the previous feature as the current plan
- [x] T003 Check that initial slice does not require EF migrations and Database schema changes on specs/ZZXPH0ZZ/research.md (no file changes)

---

## Phase 2: Foundational (Blocking Preconditions)

**Appointment**: A common framework that blocks user stories.

**Critical: You cannot start a user story work until this phase is complete.

- [x] T004 Create a directory if necessary and add DashboardAnalyticsFilterViewModel, DashboardAnalyticsViewModel,DashboardMetricCardViewModel, DashboardDropOffPointViewModel, DashboardTopTemplateViewModel, andDashboardTopClientSessionViewModel in Portal/Models/Dashboard/DashboardAnalyticsViewModels.cs
- [x] T005 Create a directory if necessary and add IDashboardAnalyticsQueryService contract to ZZXPH0Z
- [x] T006 DashboardAnalyticsQueryService skeleton with owner-scoped dependencies
- [x] T007 Register IDashboardAnalyticsQueryService in DI near the existing scoped services in Portal/Program.cs
- [x] T008 Update HomeController constructor dependencies and prepare async Main action signature for analytics service in ZZXPH0Z
- [x] T009 [P] Create a directory if necessary and add reusable FB019 test seed/helpers for ChatSession, ChatMessage and ChatTemplate data to Portal.Tests/Dashboard/FB019_DashboardAnalyticsQueryServiceTests.cs
- [x] T010 Add shared UI seed/login helpers for FB-019 to Portal.UiTests/ZZXPH1ZZ.cs with browser launch only via Portal.UiTests/UiBrowserLauncher.csZ
- [x] T011 Check no direct calls to `playwright.Chromium.LaunchAsync(...)` in the new feature-specific UI test file Portal.UiTests/ZZXPH1ZZ.cs (no file changes)

**Checkpoint: Foundation is ready, user stories can be implemented.

---

## Phase 3: User Story 1 - See key KPIs after logging in (Priority: P1)

**Purpose**: An authorized user opens an existing `Dashboard` (`Home/Main`) and sees completion rate, active chats, average completion time and median completion time from their sessions.

**Independent verification**: Prepare owned and foreign sessions with different timestamps/statuses, open `Dashboard`, check KPI values, owner isolation and period query string.

### Tests / Verification for User History 1

- [x] T012 [P] [US1] Add backend tests for default `last30`, custom range validation, owner isolation, completion rate and active chats in Portal.Tests/Dashboard/FB019_DashboardAnalyticsQueryServiceTests.cs
- [x] T013 [P] [US1] Add backend tests for average/median completion time and invalid `CompletedUtc < StartedUtc` exclusion to Portal.Tests/Dashboard/FB019_DashboardAnalyticsQueryServiceTests.cs
- [x] T014 [P] [US1] Add authorization tests to store `[Authorize]` on HomeController.Main and unauthenticated `/Home/Main` redirect/challenge behavior in Portal.Tests/Dashboard/FB019_DashboardAuthorizationTests.csZ
- [x] T015 [P] [US1] Add read-only tests for GET-only period filters and absence of new state-changing POST actions/routes in Portal.Tests/Dashboard/FB019_DashboardAuthorizationTests.cs
- [x] T016 [P] [US1] Add Playwright test for post-login Dashboard KPI happy path, period filter query string and GET form behavior in Portal.UiTests/ZZXPH0ZZ.cs
- [x] T017 [US1] Prepare manual desktop/mobile KPI card checklist against UILib/metrics.html in specs/ZZXPH0ZZ/quickstart.md

### Implementation of user history 1

- [x] T018 [US1] Implement filter normalization for `last7`, `last30`, `last90`, `custom`, UTC boundaries and validation in Portal/Models/Dashboard/DashboardAnalyticsViewModels.cs
- [x] T019 [US1] Implement owner-scoped KPI aggregate queries for completion rate, active chats and completion durations in Portal/Services/Dashboard/DashboardAnalyticsQueryService.cs
- [x] T020 [US1] Integrate existing ZZXPH0Z runtime setting fallback for stale active sessions in Portal/Services/Dashboard/DashboardAnalyticsQueryService.cs
- [x] T021 [US1] Update HomeController.Main to resolve current user id, call IDashboardAnalyticsQueryService and pass model to view in Portal/Controllers/HomeController.cs
- [x] T022 [US1] Implement GET period filter controls and top KPI cards with stable `data-fb019-kpi` selectors
- [x] T023 [US1] Add Serilog load success/failure and invalid duration exclusion logging without transcript body/raw JSON/PII in Portal/Services/Dashboard/DashboardAnalyticsQueryService.csZ

**Checkpoint: US1 is functional and verifiable independently through KPI tests and Dashboard UI.

---

## Phase 4: User History 2 - Find Failure Points on Questions (Priority: P1)

**Purpose**: The user sees top drop-off points from the latest assistant question ordinal for abandoned/stale sessions.

**Independent verification**: Prepare sessions that stop at different assistant question sequence numbers, open `Dashboard`, check counts/share and unknown row.

### Tests / Verification for User History 2

- [x] T024 [P] [US2] Add backend tests for drop-off grouping by last assistant SequenceNumber, stale active inclusion and unknown step in Portal.Tests/Dashboard/FB019_DashboardAnalyticsQueryServiceTests.cs
- [x] T025 [P] [US2] Playwright test for visible drop-off list and no assistant message body exposure
- [x] T026 [US2] Prepare manual drop-off widget checklist against UILib/dashboard_2.html in specs/ZZXPH0ZZ/quickstart.md

### Implementation of user history 2

- [x] T027 [US2] Drop-off cohort selection for `AbandonedPlaceholder` and stale active sessions in Portal/Services/Dashboard/DashboardAnalyticsQueryService.cs
- [x] T028 [US2] Implement last assistant question ordinal aggregation without selecting/displaying ChatMessage.Body in Portal/Services/Dashboard/DashboardAnalyticsQueryService.cs
- [x] T029 [US2] Drop-off row formatting and share percent values in Portal/Models/Dashboard/DashboardAnalyticsViewModels.cs
- [x] T030 [US2] Add drop-off by question widget with `data-fb019-dropoff-list` selector and empty/unknown state in Portal/Views/Home/Main.cshtml

**Checkpoint: US2 is functional and verifiable regardless of top activity lists.

---

## Phase 5: User Story 3 - Understand the most active chat rooms and users (Priority: P2)

**Purpose**: The user sees top active chat templates and anonymous client/session activity entries without PII.

**Independent verification**: Prepare sessions across multiple templates and sessions, open `Dashboard`, check sorting, fallback labels and absence of foreign/PII data.

### Tests / Verification for User History 3

- [x] T031 [P] [US3] Add backend tests for top active chat templates sorting, archived/deleted fallback label and owner isolation in Portal.Tests/Dashboard/FB019_DashboardAnalyticsQueryServiceTests.cs
- [x] T032 [P] [US3] Add backend tests for anonymous top session activity sorting and no email/user-agent/collected-field exposure
- [x] T033 [P] [US3] Playwright test for top templates and top anonymous sessions widgets in Portal.UiTests/ZZXPH0ZZ.cs

### Implementation of user history 3

- [x] T034 [US3] Implement top active template aggregate by session count, message count and latest activity in Portal/Services/Dashboard/DashboardAnalyticsQueryService.cs
- [x] T035 [US3] Implement anonymous top session activity rows using stable short session label in Portal/Services/Dashboard/DashboardAnalyticsQueryService.cs
- [x] T036 [US3] Add safe fallback labels for missing/archived templates to Portal/Models/Dashboard/DashboardAnalyticsViewModels.cs
- [x] T037 [US3] Add top templates widget with `data-fb019-top-templates` selector in Portal/Views/Home/Main.cshtml
- [x] T038 [US3] Add top anonymous sessions widget with `data-fb019-top-sessions` selector in Portal/Views/Home/Main.cshtml

**Checkpoint**: US3 is functional and verifiable independently after Foundation + US1 shell.

---

## Phase 6: User Story 4 - Work with empty and incomplete data (Priority: P2)

**Purpose**: dashboard remains useful and calm in the absence of sessions, partial data and temporary error load analytics.

**Independent verification**: log in without sessions and with partial/invalid data, check empty/unknown states, no stack trace, no horizontal overflow.

### Tests / Verification for User History 4

- [x] T039 [P] [US4] Add backend tests for no sessions, no completed sessions, no started sessions in period and partial drop-off data
- [x] T040 [P] [US4] Add Playwright test for empty dashboard state and mobile no-horizontal-overflow in Portal.UiTests/ZZXPH0ZZ.cs
- [x] T041 [P] [US4] Add Playwright diagnostic for invalid custom range safe validation message to Portal.UiTests/ZZXPH0ZZ.cs

### Implementation of user history 4

- [x] T042 [US4] Implement consistent unknown/empty metric card and list states in Portal/Models/Dashboard/DashboardAnalyticsViewModels.cs
- [x] T043 [US4] Analytics service exceptions with safe page model and logged exception category
- [x] T044 Render safe empty/unknown states and validation messages without page-width banners in Portal/Views/Home/Main.cshtml
- [x] T045 [US4] Check and adjust responsive Bootstrap grid/classes for mobile no-overlap in Portal/Views/Home/Main.cshtml

**Checkpoint**: US4 closes new/incomplete data and responds risk.

---

## Final Phase: Polish and Cross-cutting Concerns

**Appointment**: Final verification, documentation of results and general risks.

- [x] T046 Update specs/ZZXPH0ZZ/quickstart.md with actual commands/results backend, UI and build verification after implementation
- [x] T047 Check that `.env.example` does not require changes and no new external integrations were introduced
- [x] T048 Check no secrets, connection strings, transcript body, raw collected JSON and PII in new logs/UI by reviewing Portal/Services/Dashboard/DashboardAnalyticsQueryService.cs and Portal/Views/Home/Main.cshtml
- [x] T049 Minimum build of `dotnet build Portal.sln` (without changing files)
- [x] T050 Run backend tests `dotnet test Portal.Tests/Portal.Tests.csproj --filter FB019` (without changing files)
- [x] T051 Check the availability of `http://localhost:64921/Chats`; if the Portal is not running, raise `docker compose -f Util/docker-compose.yml up --build -d` and wait for `/Chats` (no file changes)
- [x] T052 Run UI tests `dotnet test Portal.UiTests/Portal.UiTests.csproj --settings Portal.UiTests/portal-ui.local.runsettings --filter FB019`; if compose was started only for tests, stop it with `docker compose -f Util/docker-compose.yml down`
- [x] T053 Check that Portal.UiTests/ZZXPH2ZZ.cs uses Portal.UiTests/UiBrowserLauncher.cs and does not override `PORTAL_UI_HEADLESS` or `PORTAL_UI_BROWSER_CHANNEL`
- [x] T054 Check UI manually against docs/Portal-UI-Conventions.md, UILib/metrics.html, UILib/dashboard_2.html and UILib/widgets.html for desktop/mobile, empty state, error state, no overlap and no new navigation item.
- [x] T055 Check that Database project has no FB-019 schema diff; if profiling required indexes, update Database/ and Portal/Data/ApplicationDbContext.cs before closing tasks (unless diff is needed)
- [x] T056 Final git status contains only FB-019 related files before commit or handoff

---

## Dependencies and implementation

- **Setup (Phase 1)**: no dependencies.
- **Foundational (Phase 2)**: Depends on Setup and blocks all user stories.
- **US1 (P1 KPI)**: depends on Foundational; MVP candidate.
- **US2 (P1 Drop-off)**: depends on Foundational and shares dashboard shell with US1; can be developed after US1 shell exists.
- **US3 (P2 Top activity)**: depends on Foundational and Dashboard shell; can run after or alongside US2 once shared service/view exist.
- **US4 (P2 Empty/incomplete states)**: depends on shared widgets and should be finalized after at least US1/US2 UI exists.
- **Final phase.**: after selected user story scope.

## Parallel opportunities

- Foundation test skeletons T009-T010 can run in parallel with service/view model scaffolding T004-T006 after setup checks.
- US1 backend tests T012-T015 and UI test T016 can be written in parallel before implementation.
- US2 tests T024-T025 can be written in parallel with US3 tests T031-T033 after common seed helpers exist.
- US3 implementation T034-T035 can run before view tasks T037-T038 once service contracts exist.
- Final documentation T046 can run in parallel with verification commands T049-T052 after implementation is complete.

## Implementation strategy

### MVP first

1. Complete Phase 1 and Phase 2.
2. Implement US1 fully: KPI service, `Home/Main` integration, KPI UI, authorization/read-only checks, backend and UI tests.
3. Test US1 independently through `dotnet test Portal.Tests/Portal.Tests.csproj --filter FB019` and the FB019 UI test subset.

### Incremental delivery

1. US2 drop-off widget and tests without changing the route/navigation.
2. Add US3 top active template/session lists.
3. Close US4 empty/unknown/responsive states.
4. Complete the final phase of verification, UILib conformance and no-schema-diff check.

## Independent verification criteria

- **US1**: owned test data produces expected completion rate, active chats, average/median completion time; foreign sessions are excluded; unauthenticated access is rejected; filters are GET/read-only; period query string persists.
- **US2**: abandoned/stale sessions group by last assistant question ordinal; unknown step is safe; no message body is exposed.
- **US3**: top templates and anonymous sessions are sorted correctly, use fallback labels, and contain no PII.
- **US4**: empty/no-completed/invalid data states render without stack trace or horizontal overflow.

## Notes

- Do not add EF migrations or Code First schema workflow.
- Do not add a new route, sidebar item, UI framework, chart package, icon pack or frontend build pipeline.
- Save the existing `Home/Main` post-login dashboard and default route.
- The UI must adapt `UILib/*.html` examples to Portal patterns rather than copying demo dependencies.
- Playwright tests must use `Portal.UiTests/UiBrowserLauncher.cs`.
