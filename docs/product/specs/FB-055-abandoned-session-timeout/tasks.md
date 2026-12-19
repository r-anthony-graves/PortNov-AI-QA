# FB-055 Automatic Abandoned Status for Inactive Chat Sessions

**Input data**: Design documents from `specs/FB-055-abandoned-session-timeout/`
**Preconditions**: `plan.md`, `spec.md`, `research.md`, `data-model.md`, `contracts/`, `quickstart.md`

**Tests**: backend tasks are required because the feature changes background lifecycle, settings, data access, branching,idempotency and ChatWebApp request rejection. UI tasks are required because client-facing ChatWebApp changesstate/page and owner-facing status verification.

**Observability**: tasks include Serilog/error-handling checks for setting fallback, scanner counts, transition, skip reasons, dispatch retry/failure and secrets/PII safety. Extended runtime service debug panel is not used.

## Format: '[ID] [P?] [Story] Description'

- **[P]**: can be executed in parallel if the files are different and do not depend on the unfinished task
- **[Story]**: `US1`, `US2`, `US3` for tasks within user stories
- The description specifies the exact path to the file or explicitly states that the task does not change files.

## Phase 1: Setup (Common Infrastructure)

**Appointment**: Confirm scope and existing expansion points before behavior changes.

- [x] T001 Check agreed UI/navigation solutions and no open clarification markers in `specs/FB-055-abandoned-session-timeout/spec.md` and `specs/FB-055-abandoned-session-timeout/plan.md`; no file changes
- [x] T002 Check reference UI pages `UILib/chat_view.html`, `UILib/empty_page.html`, `UILib/404.html`, `UILib/badges_labels.html`, `UILib/notifications.html` against `docs/Portal-UI-Conventions.md`; no file changes
- [x] T003 Check existing production entry points `Portal/Services/EventNotifications/AbandonedSessionEventScanner.cs`, `ChatWebApp/Services/ChatSessions/ChatSessionService.cs`, `ChatWebApp/Pages/Link.cshtml`, `ChatWebApp/Pages/Link.cshtml.cs`; no file changes
- [x] T004 Verify that the current branch/spec context corresponds to `FB-055-abandoned-session-timeout` through `.specify/feature.json` and git status; no file changes

---

## Phase 2: Foundational (Blocking Preconditions)

**Appointment**: General setting of timeout in minutes and Database seed, on which all stories depend.

**Critical: You cannot start a user story work until this phase is complete.

- [x] T005 [P] Add tests for parsing/default/fallback of `ChatEvents/AbandonedTimeout` in minutes in `Portal.Tests/EventNotifications/FB055_AbandonedSessionTimeoutTests.cs`
- [x] T006 Shared timeout provider/contract for `ChatEvents/AbandonedTimeout` with default 5 minutes in `Portal/Services/Settings/AbandonedSessionTimeoutProvider.cs`
- [x] T007 Register timeout provider in DI near existing settings services in `Portal/Program.cs`
- [x] T008 Database seed from `ChatEvents/AbandonedTimeoutHours = 1` to canonical `ChatEvents/AbandonedTimeout = 5` in `Database/dbo/PostDeployment/SeedSettings.sql`
- [x] T009 Update schema/seed regression expectations so old hours setting is not required and new minutes setting is required in ZZXPH0Z
- [x] T010 No EF migration or Code First workflow is introduced for FB-055 using `Database/` and `Portal/Data/ApplicationDbContext.cs`; no file changes

**Checkpoint: timeout setting source of truth is ready, user stories can be implemented.

---

## Phase 3: User Story 1 - Automatically close an abandoned session (Priority: P1)

**Purpose**: The owner of Portal sees persisted `Abandoned` status for stale active sessions, and owner analytics/export/metrics no longer rely on stale active sessions as the primary truth.

**Independent verification**: create a `Active` session with stale `LastActivityUtc`, run abandoned scan, verify `Status = AbandonedPlaceholder`, modified `LastActivityUtc`, skipped final/Needs attention rows, Portal label `Abandoned`, dashboard/export consistency.

### Tests / Verification for User History 1

- [x] T011 [P] [US1] Add scanner transition tests for eligible active, border, scan cadence/SLA <=1 minute, final-status skip, `FailedRecoverable` skip, modified `LastActivityUtc` in `Portal.Tests/EventNotifications/FB055_AbandonedSessionTimeoutTests.cs`
- [x] T012 [P] [US1] Add dashboard analytics tests for persistent abandoned drop-off, active chat exclusion, stale fallback with minutes, and Needs attention skip in `Portal.Tests/Dashboard/FB055_AbandonedDashboardAnalyticsTests.cs`
- [x] T013 [P] [US1] Add dialog export tests for `abandoned` status filter and exported label `Abandoned` in `Portal.Tests/DialogExport/FB055_AbandonedDialogExportTests.cs`
- [x] T014 [P] [US1] Add or extend status mapper tests for `AbandonedPlaceholder` and `FailedRecoverable` priority in `Portal.Tests/ChatSessions/ChatSessionDashboardTests.cs`
- [x] T015 [ZUS1] Add Portal UI test for Sessions list/detail `Abandoned` label using `UiBrowserLauncher` in `Portal.UiTests/FB-055-abandoned-session-timeout.cs`

### Implementation of user history 1

- [x] T016 [US1] Convert scanner cadence to meet <=1 minute SLA, read timeout provider, query eligible rows, skip `FailedRecoverable`, update `Status = AbandonedPlaceholder`, preserve `LastActivityUtc`, and log counts in `Portal/Services/EventNotifications/AbandonedSessionEventScanner.cs`
- [x] T017 [US1] Add concurrency-safe re-check before status write and avoid overwriting completed/blocked/abandoned sessions in `Portal/Services/EventNotifications/AbandonedSessionEventScanner.cs`
- [x] T018 [US1] Replace `AbandonedTimeoutHours` dashboard logic with shared minute timeout and ensure stale fallback does not classify `FailedRecoverable` as abandoned in `Portal/Services/Dashboard/DashboardAnalyticsQueryService.cs`
- [x] T019 [US1] Ensure dialog export status filtering and session records use persisted `AbandonedPlaceholder` through `ChatSessionDashboardStatusMapper` in `Portal/Services/DialogExport/DialogExportQueryService.cs`
- [x] T020 [US1] Verify snapshot metrics include persisted `AbandonedPlaceholder` and do not depend on old hour setting in `Portal/Services/Metrics/PortalSnapshotMetricProducer.cs`
- [x] T021 [US1] Add safe Serilog messages for timeout fallback, transitioned count, skipped final statuses, skipped Needs attention and scan duration in `Portal/Services/EventNotifications/AbandonedSessionEventScanner.cs`

**Checkpoint: US1 operates independently; stale active sessions become persisted abandoned and Portal owner surfaces can show/report them.

---

## Phase 4: User History 2 - Do not let the client continue abandoned chat (Priority: P1)

**Purpose**: return client for an abandoned session sees and cannot send messages, attachments or start streams for the old session.

**Independent verification**: open ChatWebApp link for existing abandoned session with the same session token,verify unavailable page title and absence of transcript/composer/upload controls; direct POST/stream attempts are rejected and session;remains abandoned.

### Tests / Verification for User History 2

- [x] T022 [P] [US2] Add backend tests for `ResolveEntryAsync`, `AppendClientMessageAsync`, message stream pre-check behavior and no `LastActivityUtc` update for abandoned sessions in `Portal.Tests/ChatSessions/FB055_ChatWebAppAbandonedEntryTests.cs`
- [x] T023 [P] [US2] Add attachment rejection tests for abandoned session upload with no inserted attachment in `Portal.Tests/ChatSessions/ChatSessionRealtimeAttachmentTests.cs`
- [x] T024 [US2] Add ChatWebApp UI tests for 'Unable to log in', no transcript, no composer, no upload controls, desktop/mobile no overlap using `UiBrowserLauncher` in `Portal.UiTests/FB-055-abandoned-session-timeout.cs`

### Implementation of user history 2

- [x] T025 [US2] Add `abandoned` state helpers so `IsUnavailable` includes abandoned and composer is not rendered for abandoned state in `ChatWebApp/Models/ChatPageViewModels.cs`
- [x] T026 [US2] Return `State = "abandoned"` with safe message and empty transcript for existing `AbandonedPlaceholder` sessions in `ChatWebApp/Services/ChatSessions/ChatSessionService.cs`
- [x] T027 [US2] Reject `AppendClientMessageAsync` for `AbandonedPlaceholder` without changing status to blocked and without updating `LastActivityUtc` in `ChatWebApp/Services/ChatSessions/ChatSessionService.cs`
- [x] T028 [US2] Ensure attachment upload rejection for abandoned sessions keeps safe response and no attachment insert in `Portal/Services/Attachments/ChatSessionAttachmentService.cs`
- [x] T029 [US2] Return abandoned page or JSON/SSE safe unavailable responses for message, attachment, message stream and initial question stream handlers in `ChatWebApp/Pages/Link.cshtml.cs`
- [x] T030 [US2] Render browser title/main heading 'Unable to log in to chat' for `State = "abandoned"` and keep transcript/composer/upload controls out of the unavailable branch in `ChatWebApp/Pages/Link.cshtml`

**Checkpoint: US2 operates independently; abandoned session cannot be continued from ChatWebApp.

---

## Phase 5: User Story 3 - Send an abandoned event once (Priority: P2)

**Purpose**: `ChatAbandoned / Inactivity Timeout` is dispatched once per session occurrence and repeated scans/retries do not create duplicate accepted deliveries.

**Independent verification**: run abandoned scan multiple times for the same stale session and verify one stable occurrence key `session:{sessionId}:abandoned`, no duplicate accepted delivery, and safe retry when dispatch failed before delivery attempt existed.

### Tests / Verification for User History 3

- [x] T031 [P] [US3] Add event dispatch/idempotency tests for stable occurrence key, occurrence timestamp and repeated scan suppression in `Portal.Tests/EventNotifications/FB055_AbandonedSessionTimeoutTests.cs`
- [x] T032 [P] [US3] Add retry-after-dispatch-exception and failed email delivery retry tests where status remains abandoned and retry uses the same occurrence key in `Portal.Tests/EventNotifications/FB055_AbandonedSessionTimeoutTests.cs`
- [x] T033 [P] [US3] Add webhook retry and email/webhook duplicate guard coverage for `ChatAbandoned` occurrence key if existing dispatcher tests do not cover failed/rescanned abandoned path in `Portal.Tests/EventNotifications/FB012_EventNotificationDispatcherTests.cs` and `Portal.Tests/EventNotifications/FB013_EventWebhookRetryTests.cs`

### Implementation of user history 3

- [x] T034 [US3] Dispatch `ChatAbandoned` only after first successful `Active -> AbandonedPlaceholder` transition using `session:{sessionId}:abandoned` and `LastActivityUtc + AbandonedTimeout` in `Portal/Services/EventNotifications/AbandonedSessionEventScanner.cs`
- [x] T035 [US3] Add retry handling for already abandoned sessions without attempts and failed email/webhook delivery attempts by stable occurrence key in `Portal/Services/EventNotifications/AbandonedSessionEventScanner.cs`, `Portal/Services/EventNotifications/EventNotificationDispatcher.cs` and `Portal/Services/EventNotifications/EventWebhookRetryService.cs`
- [x] T036 [US3] Log dispatch accepted, duplicate suppressed, email/webhook retry scheduled/exhausted and dispatch failure outcomes without transcript/attachment body/secret data in `Portal/Services/EventNotifications/AbandonedSessionEventScanner.cs`

**Checkpoint: US3 operates independently; event delivery is idempotent by stable occurrence key.

---

## Final Phase: Polish and Cross-cutting Concerns

**Appointment**: Final check, documentation closeout and project gates.

- [x] T037 [P] Update actual verification results or blockers in `specs/FB-055-abandoned-session-timeout/quickstart.md`
- [x] T038 Check no runtime reads of old `AbandonedTimeoutHours` in `Portal/`, `ChatWebApp/`, `Portal.Tests/`, `Portal.UiTests/`; no file changes
- [x] T039 Database seed has `ChatEvents/AbandonedTimeout = 5` and no unintended schema changes in `Database/dbo/PostDeployment/SeedSettings.sql`; no file changes
- [x] T040 Check `.env.example` changed because FB-055 adds no external connections, secrets or bootstrap env variables; no file changes
T041 Perform backend tests `dotnet test Portal.Tests/Portal.Tests.csproj --filter "FB055"|AbandonedSession"` and record result in final report; no file changes
- [x] T042 `dotnet build Portal.sln --no-restore` and record result in final report; no file changes
- [x] T043 Check UI readiness `GET http://localhost:64921/Chats`; if needed start `docker compose -f Util/docker-compose.yml up --build -d`; no file changes
- [x] T044 Run UI tests `dotnet test Portal.UiTests/Portal.UiTests.csproj --settings Portal.UiTests/portal-ui.local.runsettings --filter FB055` and stop compose via `docker compose -f Util/docker-compose.yml down` if started only for tests; no file changes
- [x] T045 Check feature UI conformance against `docs/Portal-UI-Conventions.md` and UILib references `UILib/chat_view.html`, `UILib/empty_page.html`, `UILib/404.html`, `UILib/badges_labels.html`, `UILib/notifications.html`; no file changes
- [x] T046 Playwright launch contract: feature tests use `Portal.UiTests/UiBrowserLauncher.cs` and do not call `playwright.Chromium.LaunchAsync(...)` directly in `Portal.UiTests/FB-055-abandoned-session-timeout.cs`
- [x] T047 After successful implementation and verification, update exactly `FB-055` from `[ ]` to `[x]` in `docs/Feature-Backlog.md`; if blocked, leave `[ ]` and document blocker in `specs/FB-055-abandoned-session-timeout/quickstart.md`

---

## Dependencies and implementation

- **Setup (Phase 1)**: no dependencies.
- **Foundational (Phase 2)**: depends on Setup and blocks all user stories because setting/default/seed are shared.
- **US1 (Phase 3)**: depends on Foundational; MVP scope.
- **US2 (Phase 4)**: depends on Foundational and can be developed after or in parallel with US1 once abandoned status fixtures exist.
- **US3 (Phase 5)**: depends on US1 transition path because dispatch occurs after successful status transition.
- **Final Phase**: after selected user stories; full FB-055 closeout requires US1 + US2 + US3.

## Parallel Execution Examples

### Foundational

```text
T005 can run in parallel with T008.
T006 should complete before T007 and before scanner/dashboard implementation.
```

### US1

```text
T011, T012, T013, T014 can be written in parallel because they target separate test files.
T016 and T017 are same-file scanner work and should stay sequential.
T018, T019, T020 can run in parallel after T006.
```

### US2

```text
T022 and T023 can run in parallel because they target separate test files.
T025 can run before T026/T029/T030.
T026 and T027 are same-file ChatSessionService work and should stay sequential.
```

### US3

```text
T031 and T033 can run in parallel if T031/T032 are coordinated in the same FB055 scanner test file.
T034 must precede T035 because retry-dispatch and email/webhook delivery retry depend on the first-transition dispatch path.
```

## Implementation strategy

### MVP first

1. Complete Phase 1.
2. Complete Phase 2.
3. Complete Phase 3 / US1.
4. Check independently: stale active session becomes persistent `AbandonedPlaceholder`, Portal surfaces show/report `Abandoned`.

### Incremental delivery

1. Foundation: canonical minute timeout and seed.
2. US1: persisted abandoned lifecycle and owner-facing surfaces.
3. US2: ChatWebApp abandoned unavailable state and direct request rejection.
4. US3: event dispatch idempotency/retry hardening.
5. Final gates: build, backend tests, UI tests, old setting removal, no env/schema surprises, backlog closeout.

## Notes

- Do not add EF migrations or Code First schema workflow.
- Do not add new notification channel, new frontend framework, icon pack, package manager or external workflow engine.
- `ChatEvents/AbandonedTimeout` is in minutes everywhere; old `ChatEvents/AbandonedTimeoutHours` may remain only as inert historical data and must not be read by runtime.
- No `AbandonedUtc` or equivalent timestamp is introduced.
- Final statuses and `Needs attention` (`AiState = FailedRecoverable`) are not converted to abandoned.
- ChatWebApp abandoned page must not display transcript, composer, upload controls or stream-start forms.
- Backlog item `FB-055` remains open until implementation and verification succeed.
