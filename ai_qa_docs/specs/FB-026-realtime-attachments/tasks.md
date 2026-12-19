# Tasks: Realtime investments in Portal Sessions

**Input**: design documents from `/specs/FB-026-realtime-attachments/`
**Prerequisites**: plan.md, spec.md, research.md, data-model.md, contracts/, quickstart.md

**Tests**: FB-026 contains backend logic with internal event validation, owner-scoped DB access, SignalR publish andUI-change to session detail/operator page, so tasks include `Portal.Tests` and feature-specific Playwright UI tests in`Portal.UiTests/FB-026-realtime-attachments.cs`.

**Observability**: specification requires Serilog logging for accepted/rejected `ClientAttachmentUploaded`, missing attachment/session, owner mismatch andSignalR publish failures without raw file content, storage paths, session token hash, shared secrets and excessive PII.

**Organization: Tasks are grouped by user story so that each story can be implemented and verified independently after a common foundation.

## Format: `[ID] [P?] [Story] Description`

- **[P]**: can be executed in parallel if the files are different and there is no dependency
- **[Story]**: user story to which the task relates (`US1`, `US2`)
- The description specifies the exact path to the file or explicitly states that the task does not change files.

## Phase 1: Setup (Shared Infrastructure)

**Purpose: Prepare a feature-specific structure without changing behavior.

- [X] T001 Check active feature metadata, branch `FB-026-realtime-attachments` and no unresolved clarifications in `specs/FB-026-realtime-attachments/spec.md`
- [X] T002 Constitution Check, detail-only scope and no-list-realtime decision in `specs/FB-026-realtime-attachments/plan.md`
- [X] T003 [P] Create a placeholder backend test class for FB-026 in `Portal.Tests/ChatSessions/ChatSessionRealtimeAttachmentTests.cs`
- [X] T004 Create a placeholder feature-specific Playwright test class in `Portal.UiTests/FB-026-realtime-attachments.cs` using `Portal.UiTests/UiBrowserLauncher.cs`
- [X] T005 [P] Check existing attachment schema fields and no planned Database diff in `Database/dbo/Tables/ChatSessionAttachments.sql`
- [X] T006 [P] Check existing Portal realtime endpoint and event contracts before modification in `Portal/Controllers/ChatSessionRealtimeEventsController.cs`, `Portal/Models/ChatSessions/ChatSessionContracts.cs` and `Portal/Services/ChatSessions/ChatSessionDashboardContracts.cs`

---

## Phase 2: Foundational (Blocking Prerequisites)

**Purpose: A common framework that blocks user stories.

**Critical: You cannot start a user story work until this phase is complete.

- [X] T007 Nullable `AttachmentId` to internal realtime payload in `Portal/Models/ChatSessions/ChatSessionContracts.cs`
- [X] T008 Add `NotifyClientAttachmentUploadedAsync(Guid sessionId, Guid attachmentId, CancellationToken)` to `IPortalRealtimeNotificationClient` in `Portal/Services/ChatSessions/ChatSessionDashboardContracts.cs`
- [X] T009 Add `NotifyAttachmentAppendedAsync(Guid sessionId, Guid attachmentId, string ownerUserId, CancellationToken)` to `IChatSessionRealtimeNotifier` in `Portal/Services/ChatSessions/ChatSessionDashboardContracts.cs`
- [X] T010 Add owner-scoped attachment DTO query contract `GetAttachmentAsync(Guid sessionId, Guid attachmentId, string ownerUserId, Func<Guid, Guid, string>, CancellationToken)` in `Portal/Services/ChatSessions/ChatSessionDashboardContracts.cs`
- [X] T011 [P] DTO/view model type with safe browser fields in `Portal/Models/ChatSessions/ChatSessionDashboardViewModels.cs`
- [X] T012 Add FB-026 logging event constants or verify reusable constants in `Portal/Services/ChatSessions/ChatSessionOperatorLogEvents.cs`
- [X] T013 Dependency registration remains sufficient for realtime query/notifier services in `Portal/Program.cs` and `ChatWebApp/Program.cs`
- [X] T014 `.env.example` placeholders are already sufficient and no new config variables are introduced in `Portal/.env.example` and `ChatWebApp/.env.example`

**Checkpoint**: shared payload, service interfaces, DTO shape, logging constants and config assumptions ready for user stories.

---

## Phase 3: User Story 1 - Appears in detail without reload (Priority: P1)

**Goal**: Owner holds an open session detail/operator page and sees a successful ChatWebApp attachment appear in the existing `Attachments` block without reload.

**Independent Test**: Open a detail page session by the owner, upload a valid file from ChatWebApp for the same session,Check for attachment item, removal of empty state, owner-only download link and noduplicate on repeated event.

### Tests / Verification for User Story 1

- [X] T015 [P] [US1] Add backend test for accepted `ClientAttachmentUploaded` with existing available attachment in `Portal.Tests/ChatSessions/ChatSessionRealtimeAttachmentTests.cs`
- [X] T016 [P] [US1] Add backend test proving attachment DTO excludes `StoredObjectKey`, storage path, session token hash, shared secret and raw content in `Portal.Tests/ChatSessions/ChatSessionRealtimeAttachmentTests.cs`
- [X] T017 [P] [US1] Add backend test for duplicate event idempotency at service/notifier level in `Portal.Tests/ChatSessions/ChatSessionRealtimeAttachmentTests.cs`
- [X] T018 [P] [US1] Playwright test for realtime append into session detail Attachments block after ChatWebApp upload in `Portal.UiTests/FB-026-realtime-attachments.cs`
- [X] T019 [P] [US1] Playwright test for empty state removal and duplicate attachment DOM prevention in `Portal.UiTests/FB-026-realtime-attachments.cs`
- [X] T020 [P] [US1] Add Playwright test proving general `Sessions` list does not receive new FB-026 realtime attachment count behavior in `Portal.UiTests/FB-026-realtime-attachments.cs`

### Implementation for User Story 1

- [X] T021 [US1] Implement `NotifyClientAttachmentUploadedAsync` in `ChatWebApp/Services/PortalRealtimeNotificationClient.cs`
- [X] T022 [US1] Call `NotifyClientAttachmentUploadedAsync` only after successful persisted upload in `ChatWebApp/Pages/Link.cshtml.cs`
- [X] T023 [US1] Implement owner-scoped available attachment DTO query in `Portal/Services/ChatSessions/ChatSessionDashboardQueryService.cs`
- [X] T024 [US1] Handle `ClientAttachmentUploaded` and required `AttachmentId` in `Portal/Services/ChatSessions/ChatSessionRealtimeEventService.cs`
- [X] T025 [US1] Implement `NotifyAttachmentAppendedAsync` publishing `attachmentAppended` to owner/session SignalR groups in `Portal/Services/ChatSessions/ChatSessionRealtimeNotifier.cs`
- [X] T026 [US1] Add stable FB-026 data attributes to the existing Attachments block in `Portal/Views/ChatSessions/Details.cshtml`
- [X] T027 [US1] Register `attachmentAppended` handler and detail-only session filtering in `Portal/wwwroot/js/chat-session-realtime.js`
- [X] T028 [US1] Implement attachment DOM append, empty-state removal, UTC formatting, filename encoding and duplicate `attachmentId` guard in `Portal/wwwroot/js/chat-session-realtime.js`
- [X] T029 [US1] Ensure existing list handlers do not process `ClientAttachmentUploaded` as a general Sessions list attachment count update in `Portal/wwwroot/js/chat-session-realtime.js`
- [X] T030 [US1] Add Serilog logs for accepted attachment event, missing attachment id, missing attachment/session and SignalR publish failure without file content or secrets in `Portal/Services/ChatSessions/ChatSessionRealtimeEventService.cs` and `Portal/Services/ChatSessions/ChatSessionRealtimeNotifier.cs`

**Checkpoint**: US1 works independently: a successful owned attachment appears online on the detail/operator page without reload and without changing the general Sessions list.

---

## Phase 4: User Story 2 - Non-owner does not receive or see the attachment (Priority: P1)

**Goal: someone else's authenticated user does not receive realtime attachment UI updates and cannot open/download another owner's attachment.

**Independent Test**: create session/attachment owner A, open Portal user B, trigger `ClientAttachmentUploaded`, verify no detail update for B and direct download remains forbidden/not found.

### Tests / Verification for User Story 2

- [X] T031 [P] [US2] Add backend test rejecting or not publishing `ClientAttachmentUploaded` for missing session, missing attachment and non-available attachment in `Portal.Tests/ChatSessions/ChatSessionRealtimeAttachmentTests.cs`
- [X] T032 [P] [US2] Add backend test proving owner-scoped attachment DTO cannot be loaded for a different owner in `Portal.Tests/ChatSessions/ChatSessionRealtimeAttachmentTests.cs`
- [X] T033 [P] [US2] Backend test for direct owner-only attachment download remains forbidden for another user in `Portal.Tests/Attachments/ChatSessionAttachmentAuthorizationTests.cs`
- [X] T034 [P] [US2] Add Playwright test for another user/session not receiving or displaying realtime attachment item in `Portal.UiTests/FB-026-realtime-attachments.cs`
- [X] T035 [P] [US2] Add Playwright test for direct download/open URL forbidden behavior for online-added attachment as another user in `Portal.UiTests/FB-026-realtime-attachments.cs`

### Implementation for User Story 2

- [X] T036 [US2] Harden owner-scope filtering in attachment DTO query in `Portal/Services/ChatSessions/ChatSessionDashboardQueryService.cs`
- [X] T037 [US2] Ensure `ClientAttachmentUploaded` event processing rejects missing/non-available attachments before SignalR publish in `Portal/Services/ChatSessions/ChatSessionRealtimeEventService.cs`
- [X] T038 [US2] Ensure browser payload never includes storage object key, private path, session token hash, shared secret or owner data in `Portal/Models/ChatSessions/ChatSessionDashboardViewModels.cs` and `Portal/Services/ChatSessions/ChatSessionDashboardQueryService.cs`
- [X] T039 [US2] Verify existing owner-only download action is reused for realtime `DownloadUrl` in `Portal/Controllers/ChatSessionAttachmentsController.cs`
- [X] T040 [US2] Add warning/error logs for forbidden owner-scope mismatch and invalid internal event without filename, storage path, token hash or secret in `Portal/Services/ChatSessions/ChatSessionRealtimeEventService.cs`

**Checkpoint**: US2 works independently: only the owning operator page receives the realtime attachment and foreign users cannot view or download it.

---

## Final Phase: Polish & Cross-Cutting Concerns

**Purpose**: Final check and overall improvements.

- [X] T041 Update `specs/FB-026-realtime-attachments/quickstart.md` with actual test filters/classes and any build caveats after implementation
- [X] T042 Check no real secrets/connection strings/tokens and validate no new config variables were added in `Portal/.env.example` and `ChatWebApp/.env.example`; task does not change files
- [X] T043 EF migrations and unexpected Database project diff in `Database/`
- [X] T044 Execute `dotnet build Portal.sln`; the task does not change files
- [X] T045 Execute `dotnet test Portal.Tests/Portal.Tests.csproj --filter FB026`; the task does not change files
- [X] T046 Check availability of `http://localhost:64921/Chats`; if Portal is not running, raise `docker compose -f Util/docker-compose.yml up --build -d` and wait for `/Chats`; task does not change files
- [X] T047 Run `dotnet test Portal.UiTests/Portal.UiTests.csproj --settings Portal.UiTests/portal-ui.local.runsettings --filter FB026`; if the compose stack was raised for test only, stop `docker compose -f Util/docker-compose.yml down`; task does not change files
- [X] T048 Check for no direct calls to `playwright.Chromium.LaunchAsync(...)` in `Portal.UiTests/FB-026-realtime-attachments.cs`; task does not change files
- [X] T049 UI desktop/mobile for `Portal/Views/ChatSessions/Details.cshtml`: attachment block, long filename, empty state, duplicate prevention, reconnect warning, no overlap and no horizontal scroll
- [X] T050 Check keyboard access and focus behavior for online-added attachment download link in `Portal/Views/ChatSessions/Details.cshtml`
- [X] T051 Check observability: accepted/rejected `ClientAttachmentUploaded`, missing attachment/session, owner mismatch and publish failures logged without filecontent, storage paths, session token hash, shared secrets or excessive PII; task does not change files
- [X] T052 `docs/Portal-UI-Conventions.md`: no tabs, no native alert/confirm, standard notification stack for recoverable realtime failures and Font Awesome icons
- [X] T053 Check that default route, sidebar/topbar/profile/search and general `Sessions` list behavior remain unchanged in `Portal/Program.cs`, `Portal/Views/Shared/_Navigation.cshtml` and `Portal/Views/ChatSessions/Index.cshtml`; task does not change files

---

## Dependencies & Execution Order

- **Setup (Phase 1)**: no dependencies.
- **Foundational (Phase 2)**: depends on Setup and blocks both user stories.
- **US1 (Phase 3)**: depends on Foundational; delivers MVP happy path realtime append on detail/operator page.
- **US2 (Phase 4)**: depends on Foundational and can be implemented after US1 baseline DTO/notifier exists; hardens owner isolation and forbidden access.
- **Final Phase**: after selected user stories.

## Parallel Execution Examples

### User Story 1

```text
T015, T016, T017 backend tests and T018, T019, T020 Playwright tests can be authored in parallel after Phase 2.
T021/T022 ChatWebApp notification work can proceed in parallel with T023/T024 Portal event processing after shared contracts exist.
T026 Details.cshtml hooks and T027/T028 JS handler can proceed in parallel after the SignalR payload shape is fixed.
```

### User Story 2

```text
T031, T032, T033 backend/security tests and T034, T035 Playwright tests can be authored in parallel.
T036 query hardening, T037 event rejection and T039 download route verification can proceed in parallel because they touch different files.
```

## Implementation Strategy

### MVP First

1. Complete Phase 1.
2. Complete Phase 2.
3. Complete Phase 3 / US1 and validate detail-only realtime append.
4. Stop and validate US1 independently before owner-isolation hardening if a smallest demo slice is needed.

### Incremental Delivery

1. Establish payload/interface/DTO foundation without changing behavior.
2. Add ChatWebApp successful upload notification.
3. Add Portal DB-backed attachment DTO, SignalR publish and detail-page JS append.
4. Add owner-isolation rejection and forbidden access tests.
5. Finish with build, backend tests, feature-specific UI tests and no-DB/no-list-regression checks.

## Notes

- Do not add EF migrations or Code First schema workflow.
- Do not add new realtime behavior to the general `Sessions` attachment count list.
- Do not add new pages, tabs, drawers, modals, sidebar/topbar/profile/search changes or frontend build pipeline.
- Use existing protected `POST /internal/chat-session-events` and existing `PortalRealtime__*` configuration.
- Browser payloads must be DB-backed and owner-scoped; do not trust filename/content type/size from internal event payload.
- Do not log raw file content, storage paths, session token hash, shared secrets or redundant personal data.
- For UI tests, use only `Portal.UiTests/UiBrowserLauncher.cs`.
