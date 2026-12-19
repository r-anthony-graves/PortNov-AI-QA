# Tasks: Dashboard sessions

**Input**: design documents from `specs/FB-010-session-dashboard/`
**Prerequisites**: [plan.md](./plan.md), [spec.md](./spec.md), [research.md](./research.md), [data-model.md](./data-model.md), [contracts/session-dashboard.md](./contracts/session-dashboard.md), [quickstart.md](./quickstart.md)

**Tests**: backend tests are mandatory for owner-only data access, filters, ordering, status mapping, transcript/fields/attachments mapping; UI tests are mandatory in the feature-specific `Portal.UiTests/FB-010-session-dashboard.cs` file.

**Organization: Tasks are grouped by user story so that list, filters, detail, and status summary can be implemented and verified independently after a common foundation.

## Format: `[ID] [P?] [Story] Description`

- **[P]**: can be executed in parallel if the files are different and there is no dependency
- **[Story]**: user story to which the task relates (`US1`, `US2`, `US3`, `US4`).
- The description specifies the exact path to the file or explicitly states that the task does not change files.

## Phase 1: Setup (Shared Infrastructure)

**Purpose**: Prepare a feature structure without changing user behavior.

- [x] T001 Verify that UI/navigation solutions FB-010 fixed in `specs/FB-010-session-dashboard/spec.md`
- [x] T002 Check Constitution Check and no-schema-change decision in `specs/FB-010-session-dashboard/plan.md`
- [x] T003 [P] Create feature-specific backend test skeleton `Portal.Tests/ChatSessions/ChatSessionDashboardTests.cs`
- [x] T004 [P] Create feature-specific Playwright UI test skeleton `Portal.UiTests/FB-010-session-dashboard.cs` using `Portal.UiTests/UiBrowserLauncher.cs`
- [x] T005 [P] Create a dashboard view model file `Portal/Models/ChatSessions/ChatSessionDashboardViewModels.cs`
- [x] T006 [P] Create dashboard service directory and contracts file `Portal/Services/ChatSessions/ChatSessionDashboardContracts.cs`

---

## Phase 2: Foundational (Blocking Prerequisites)

**Purpose**: A common read-only framework that blocks user stories.

**Critical: You cannot start a user story work until this phase is complete.

- [x] T007 Implement combined UI-status enum and mapper in `Portal/Services/ChatSessions/ChatSessionDashboardStatusMapper.cs`
- [x] T008 Implement anonymous `Session #<short-id>` label helper in `Portal/Services/ChatSessions/ChatSessionDashboardLabelFormatter.cs`
- [x] T009 Read-only query service shell ZZXPH0Z
- [x] T010 Register dashboard query service in DI in `Portal/Program.cs`
- [x] T011 Create an MVC controller shell with `[Authorize]` and GET routes `/ChatSessions` and `/ChatSessions/{sessionId:guid}` in `Portal/Controllers/ChatSessionsController.cs`
- [x] T012 Add shared logging event constants for dashboard list/detail/forbidden/load errors to `Portal/Services/ChatSessions/ChatSessionDashboardLogEvents.cs`
- [x] T013 Add backend tests for UI-status mapper and anonymous label formatter to `Portal.Tests/ChatSessions/ChatSessionDashboardTests.cs`
- [x] T014 Check that `Database/` does not change for FB-010 and EF migrations are not added; the task does not change files
- [x] T015 Verify that `Portal/Views/Shared/_Navigation.cshtml` can be extended by one `Sessions` without changing topbar/profile/global search; the task does not change files

**Checkpoint: Foundation is ready, user stories can be implemented.

---

## Phase 3: User Story 1 (Priority: P1)

**Goal**: the user opens `Sessions`, sees only their sessions, sorted by the latest activity, with a clear empty state.

**Independent Test**: Create sessions for two owners and multiple templates, open list query/UI by the owner and make sure that only your sessions are visible in the order of `LastActivityUtc DESC`.

### Tests / Verification for User Story 1

- [x] T016 [US1] Add backend tests for owner-only list query, default ordering and anonymous labels to ZZXPH0Z
- [x] T017 [US1] Add Playwright test for sidebar navigation to `/ChatSessions` and happy-path list rendering to `Portal.UiTests/FB-010-session-dashboard.cs`
- [x] T018 [US1] Add Playwright test for default empty state without unnecessary actions in `Portal.UiTests/FB-010-session-dashboard.cs`

### Implementation for User Story 1

- [x] T019 [US1] List query projection for owned sessions, counts and pagination in `Portal/Services/ChatSessions/ChatSessionDashboardQueryService.cs`
- [x] T020 Implement `Index` GET action with current Identity user id and safe error mapping in `Portal/Controllers/ChatSessionsController.cs`
- [x] T021 [US1] Implement `Index.cshtml` list page with `_Layout`, `wrapper wrapper-content`, `ibox`, Bootstrap table and one primary action row in `Portal/Views/ChatSessions/Index.cshtml`
- [x] T022 [US1] Add sidebar `Sessions` with Font Awesome icon and active state in `Portal/Views/Shared/_Navigation.cshtml`
- [x] T023 [US1] Add calm default empty state and pagination controls to `Portal/Views/ChatSessions/Index.cshtml`
- [x] T024 [US1] Add Serilog logging to list opened/load failed without transcript body or PII in `Portal/Controllers/ChatSessionsController.cs`

Checkpoint: User Story 1 is functional and verifiable independently.

---

## Phase 4: User Story 2 - Filter the list without overload (Priority: P1)

**Goal**: the user uses compact GET filters UI-status, chat template and date range, gets the correct result and can clean the filters.

**Independent Test**: Prepare sessions with different UI-status/template/date and check that each filter combination returns the expected set, saves to the URL, and shows the filtered-empty state.

### Tests / Verification for User Story 2

- [x] T025 [US2] Add backend tests for UI-status, template, date range, invalid filter and `DateFrom > DateTo` behavior to `Portal.Tests/ChatSessions/ChatSessionDashboardTests.cs`
- [x] T026 [US2] Add Playwright test for UI-status/template/date filters, refresh persistence and clear filters to `Portal.UiTests/FB-010-session-dashboard.cs`
- [x] T027 [US2] Add Playwright test for filtered-empty state to `Portal.UiTests/FB-010-session-dashboard.cs`

### Implementation for User Story 2

- [x] T028 [US2] Implement filter view model validation and clamping for status/date/page/pageSize in ZZXPH0Z
- [x] T029 [US2] Implement filter application and template dropdown source scoped to owner
- [x] T030 [US2] `Index` GET action to bind filters and preserve query string in `Portal/Controllers/ChatSessionsController.cs`
- [x] T031 [US2] Implement compact GET filter form with Apply/Clear actions in ZZXPH0Z
- [x] T032 [US2] Implement filtered-empty state copy and clear link in `Portal/Views/ChatSessions/Index.cshtml`
- [x] T033 [US2] Add recoverable validation notification/model feedback for invalid date range in `Portal/Views/ChatSessions/Index.cshtml`

**Checkpoint: User Story 2 is functional and verifiable independently over the list page.

---

## Phase 5: User Story 3 - Open details with transcript and collected fields (Priority: P1)

**Goal**: The user opens the owned session detail and sees the read-only summary, transcript, collected fields and attachment references.

**Independent Test**: Open seeded session with messages, field values and attachments, check chronological transcript, compact fields, attachment links and NotFound for another session.

### Tests / Verification for User Story 3

- [x] T034 [US3] Add backend tests for detail owner isolation, transcript ordering, collected fields mapping and attachment references in `Portal.Tests/ChatSessions/ChatSessionDashboardTests.cs`
- [x] T035 [US3] Add Playwright test for detail view transcript, fields and attachment reference in `Portal.UiTests/FB-010-session-dashboard.cs`
- [x] T036 [US3] Add Playwright test for direct URL of another session without disclosing data in `Portal.UiTests/FB-010-session-dashboard.cs`

### Implementation for User Story 3

- [x] T037 [US3] Implement detail query with owner filter, ordered transcript, fields and attachments in ZZXPH0Z
- [x] T038 [US3] Implement `Details` GET action returning `NotFound` for missing/unowned session at `Portal/Controllers/ChatSessionsController.cs`
- [x] T039 [US3] Implement `Details.cshtml` with header/back link/status badge/summary in `Portal/Views/ChatSessions/Details.cshtml`
- [x] T040 [US3] Implement read-only transcript section with long-text wrapping in ZZXPH0Z
- [x] T041 [US3] Implement compact collected fields and attachments sections in ZZXPH0Z
- [x] T042 [US3] Reuse owner-only attachment download URLs from `Portal/Controllers/ChatSessionAttachmentsController.cs` in `Portal/Views/ChatSessions/Details.cshtml`
- [x] T043 [US3] Add Serilog logging for detail opened, forbidden/not found and load failed without transcript body/raw field values in `Portal/Controllers/ChatSessionsController.cs`

**Checkpoint: User Story 3 is functional and verifiable independently via the detail route.

---

## Phase 6: User Story 4 (Priority: P2)

**Goal**: The user sees the unified status of labels/badges and timestamps in list/detail, including error-like `Needs attention` without technical details.

**Independent Test**: prepare active/completed/blocked/abandoned/failed sessions and check the same labels/badges in list and detail.

### Tests / Verification for User Story 4

- [x] T044 [US4] Add backend tests for Active, Completed, Blocked, Abandoned, Needs attention mapping precedence
- [x] T045 [US4] Add Playwright test for status badge consistency between list and detail in `Portal.UiTests/FB-010-session-dashboard.cs`

### Implementation for User Story 4

- [x] T046 [US4] Finalize badge label/css mapping in `Portal/Services/ChatSessions/ChatSessionDashboardStatusMapper.cs`
- [x] T047 [US4] Apply consistent badge classes and timestamp formatting in `Portal/Views/ChatSessions/Index.cshtml`
- [x] T048 [US4] Apply consistent badge classes and timestamp formatting in `Portal/Views/ChatSessions/Details.cshtml`
- [x] T049 [US4] Ensure `Needs attention` UI omits provider errors, stack traces and raw exception text in `Portal/Services/ChatSessions/ChatSessionDashboardQueryService.cs`

**Checkpoint: User Story 4 is functional and does not break P1 list/detail flows.

---

## Final Phase: Polish & Cross-Cutting Concerns

**Purpose**: Final check, diagnostics and no unexpected schema/config changes.

- [x] T050 Update `specs/FB-010-session-dashboard/quickstart.md` if actual test filters or run commands differ from planned
- [x] T051 [P] Verify that `.env.example`, `Portal/.env.example`, `ChatWebApp/.env.example` and `Util/` env examples do not require changes for FB-010; the task does not change files
- [x] T052 [P] Check no connection strings, tokens, transcript body, raw collected field values and client names in dashboard logs/source
- [x] T053 [P] Verify that `Database/` is not modified and schema compare/sync is not required for FB-010; the task does not change files
- [x] T054 Execute `dotnet build Portal.sln`; the task does not change files
- [x] T055 Execute `dotnet test Portal.Tests/Portal.Tests.csproj --filter FB010`; the task does not change files
- [x] T056 Check availability of `http://localhost:64921/Chats`; if Portal is not running, raise the `docker compose -f Util/docker-compose.yml up --build -d` stack and wait for `/Chats`; task does not change files
- [x] T057 Run `dotnet test Portal.UiTests/Portal.UiTests.csproj --settings Portal.UiTests/portal-ui.local.runsettings --filter FB010`; if the compose stack was run only for test, stop `docker compose -f Util/docker-compose.yml down`; the task does not change files
- [x] T058 Verify that `Portal.UiTests/FB-010-session-dashboard.cs` uses `Portal.UiTests/UiBrowserLauncher.cs` and does not call `playwright.Chromium.LaunchAsync(...)` directly
- [x] T059 Check UI desktop/mobile, empty state, filtered-empty state, error state, absence of overlap and keyboard access for filters/open action; task does not change files
- [x] T060 Check compliance with `docs/Portal-UI-Conventions.md`: notifications for recoverable errors, tabs/confirmation dialog not applicable, no page-width result banners; task does not change files
- [x] T061 Verify that navigation/layout/sidebar/topbar corresponds to the agreed solution and the default route `{controller=Home}/{action=Main}/{id?}` is not changed; the task does not change files

---

## Dependencies & Execution Order

- **Setup (Phase 1)**: no dependencies.
- **Foundational (Phase 2)**: depends on Setup; blocks all user stories.
- **US1 List (Phase 3)**: depends on Foundation; MVP entry point.
- **US2 Filters (Phase 4)**: depends on US1 list page and query service; adds compact filtering.
- **US3 Details (Phase 5)**: depends on Foundation and can start after route/controller shell exists; list row navigation from US1 improves end-to-end flow.
- **US4 Status Summary (Phase 6)**: depends on Foundation status mapper; should finalize after US1 and US3 render badges.
- **Final Phase**: After the selected user stories

## Parallel Execution Examples

### Setup / Foundation

```text
T003, T004, T005 and T006 can proceed in parallel because they touch different files.
T007 and T008 can proceed in parallel before T009 integrates them.
```

### User Story 1

```text
T016 backend tests and T017/T018 UI tests can be drafted in parallel after view model names are stable.
T021 view work and T022 navigation work can proceed in parallel after T020 controller route shape is available.
```

### User Story 2

```text
T025 backend tests can proceed while T026/T027 UI tests are drafted.
T028 view model validation and T029 query filtering can proceed in parallel, then T030/T031 integrate them.
```

### User Story 3

```text
T034 backend tests and T035/T036 UI tests can be drafted in parallel.
T039 header/summary, T040 transcript and T041 fields/attachments can be split after T038 defines the view model contract.
```

### User Story 4

```text
T044 mapper tests can proceed before T046 implementation is finalized.
T047 and T048 can be updated in parallel after T046 exposes the final badge contract.
```

## Implementation Strategy

### MVP First

1. Complete Phase 1.
2. Complete Phase 2.
3. Complete Phase 3 / US1 list.
4. Validate owner-only list, empty state and sidebar navigation independently.

### Incremental Delivery

1. Deliver Foundation with service contracts, status mapper and label formatter.
2. Deliver US1 list and validate independently.
3. Deliver US2 filters without changing the route contract.
4. Deliver US3 detail page and owner isolation.
5. Deliver US4 status consistency.
6. Run Final Phase checks.

## Notes

- Do not add EF migrations or Code First schema workflow.
- Do not change `Database/` for FB-010 without returning to spec/plan, as the current plan expects no schema diff.
- Do not add new UI framework, icon package, frontend build pipeline, drawer/modal transcript preview, tabs, bulk actions or operator controls.
- Do not display customer name or PII-derived label in list rows; use `Session #<short-id>`.
- Do not log transcript body, raw collected field values, attachment content, secrets or tokens.
- For UI tests, check `http://localhost:64921/Chats` before starting and run `Util/docker-compose.yml` if necessary.
