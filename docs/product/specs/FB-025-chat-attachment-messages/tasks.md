# Tasks: Display attachments in ChatWebApp messages

**Input**: design documents from `specs/FB-025-chat-attachment-messages/`
**Prerequisites**: `plan.md`, `spec.md`, `research.md`, `data-model.md`, `contracts/chatwebapp-attachment-message-ui.md`, `quickstart.md`

**Tests**: the feature changes the ChatWebApp UI and session transcript composition, so you need feature-specific PlaywrightUI tests in `Portal.UiTests/FB-025-chat-attachment-messages.cs`; backend tests are required for reload/mapping behavior if the server-side transcript contract changes.

**Organization: Tasks are grouped by user story so that each story can be implemented and verified independently.

## Format: `[ID] [P?] [Story] Description`

- **[P]**: can be executed in parallel if the files are different and there is no dependency
- **[Story]**: user story to which the task relates (`US1`, `US2`, `US3`).
- The description specifies the exact path to the file or explicitly states that the task does not change files.

## Phase 1: Setup (Shared Infrastructure)

**Purpose: Prepare an understanding of current implementation and point of change without changing behavior.

- [X] T001 Check existing attachment upload flow and legacy composer status in `ChatWebApp/Pages/Link.cshtml`
- [X] T002 [P] Check the current page handler logic attachment upload in `ChatWebApp/Pages/Link.cshtml.cs`
- [X] T003 [P] Check existing shared transcript contracts in `Portal/Models/ChatSessions/ChatSessionContracts.cs`
- [X] T004 [P] Check the existing feature-specific attachment UI test setup in `Portal.UiTests/FB-009-chat-attachments.cs`

---

## Phase 2: Foundational (Blocking Prerequisites)

**Purpose**: Create a common framework for inline attachment items that all user stories use.

**Critical: You cannot start a user story work until this phase is complete.

- [X] T005 Add display-level transcript item contract for messages and attachments in `Portal/Models/ChatSessions/ChatSessionContracts.cs`
- [X] T006 Update `ChatWebApp/Models/ChatPageViewModels.cs` to allow ChatWebApp page model to store combined transcript items without legacy `AttachmentStatus`
- [X] T007 Update session entry mapping to include `ChatSessionAttachmentStatus.Available` attachments in `ChatWebApp/Services/ChatSessions/ChatSessionService.cs`
- [X] T008 Add shared Razor markup shape to attachment message item in `ChatWebApp/Pages/Link.cshtml`
- [X] T009 Add basic CSS classes for attachment item, filename wrapping and status icon states in `ChatWebApp/wwwroot/css/chat.css`
- [X] T010 Add backend tests for persisted attachment transcript mapping in `Portal.Tests/ChatSessions/ChatSessionServiceTests.cs`

Checkpoint: combined transcript rendering foundation is ready; successful, failed and legacy-removal stories can be implemented.

---

## Phase 3: User Story 1 - Successful attachment is visible in the chat (Priority: P1)

**Goal**: the client sees selected/uploaded attachment as an item in the message list, pending upload does not block sending text, successful item is restored after reload.

**Independent Test**: Open seeded public chat, select valid file, see pending item in transcript, sendtext during pending upload, wait for green tick, reload page saves item, legacy `Uploaded [filename]` under inputmissing.

### Tests / Verification for User Story 1

- [X] T011 [P] [US1] Playwright test for successful inline upload and no legacy composer status
- [X] T012 [P] [US1] Add Playwright test for reload persisted successful attachment to `Portal.UiTests/FB-025-chat-attachment-messages.cs`
- [X] T013 [P] [US1] Add Playwright test for pending upload allowing text send to `Portal.UiTests/FB-025-chat-attachment-messages.cs`
- [X] T014 [US1] Playwright test for three sequential upload attempts preserving item order and independent terminal statuses in `Portal.UiTests/FB-025-chat-attachment-messages.cs`

### Implementation for User Story 1

- [X] T015 [US1] Successful attachment upload handler to return safe enhanced response and refreshed persisted metadata
- [X] T016 [US1] Implement client-side fetch upload with pending attachment DOM item
- [X] T017 [US1] Success transition from pending to green check attachment item in ZZXPH0Z
- [X] T018 [US1] Continued successful attachment rendering after reload in ZZXPH0Z
- [X] T019 [US1] Message input and Send button are not disabled by pending attachment upload

Checkpoint: User Story 1 is functional and verifiable independently.

---

## Phase 4: User Story 2 - Embedded error visible in chat (Priority: P1)

**Goal: failed attachment remains in the message list with red status icon and safe message; regular text chat remains available.

**Independent Test**: call validation/quota/upload error, check failed attachment item with filename, red exclamation status and safe message; then send a normal text message.

### Tests / Verification for User Story 2

- [X] T020 [P] [US2] Add Playwright test for failed upload safe message to `Portal.UiTests/FB-025-chat-attachment-messages.cs`
- [X] T021 [P] [US2] Add Playwright test for continued text sending after failed upload to `Portal.UiTests/FB-025-chat-attachment-messages.cs`
- [X] T022 [P] [US2] Add backend assertion for safe attachment failure response fallback in `Portal.Tests/Attachments/ChatSessionAttachmentTests.cs`

### Implementation for User Story 2

- [X] T023 [US2] Update failed attachment upload response mapping to expose only safe message in `ChatWebApp/Pages/Link.cshtml.cs`
- [X] T024 [US2] Implement failed attachment DOM transition with red exclamation and safe message in `ChatWebApp/Pages/Link.cshtml`
- [X] T025 [US2] Check safe error rendering does not expose storage keys, internal ids, stack traces or provider details in `ChatWebApp/Pages/Link.cshtml`

Checkpoint: User Story 2 is functional and verifiable independently.

---

## Phase 5: User Story 3 - Chat history is not contaminated by service text (Priority: P2)

**Goal**: legacy `Uploaded [filename]` and equivalent attachment status under composer are removed for all terminal upload states.

**Independent Test**: after successful and failed uploads, composer area has no `Uploaded [filename]` or replacement legacy status text; mobile composer has no reserved status gap.

### Tests / Verification for User Story 3

- [X] T026 [P] [US3] Add Playwright assertions for absence of legacy upload status under composer in `Portal.UiTests/FB-025-chat-attachment-messages.cs`
- [X] T027 [P] [US3] Add mobile viewport overflow and overlap assertions for attachment item and composer in `Portal.UiTests/FB-025-chat-attachment-messages.cs`

### Implementation for User Story 3

- [X] T028 [US3] Remove legacy `AttachmentStatus` rendering under composer from `ChatWebApp/Pages/Link.cshtml`
- [X] T029 [US3] Remove unused legacy attachment status view model/property usage from `ChatWebApp/Models/ChatPageViewModels.cs`

**Checkpoint**: User Stories 1, 2 and 3 work without legacy composer status.

---

## Final Phase: Polish & Cross-Cutting Concerns

**Purpose**: Final check, diagnostics and no unexpected schema/config changes.

- [X] T030 [P] Verify no EF migrations or Database schema changes were added for FB-025 in `Database/`
- [X] T031 [P] Verify no new secrets, connection strings, storage paths or provider details were introduced in `ChatWebApp/Pages/Link.cshtml.cs`
- [X] T032 [P] Verify attachment upload success/failure logging remains handled by existing services without raw file content in `Portal/Services/Attachments/ChatSessionAttachmentService.cs`
- [X] T033 Run backend tests with `dotnet test Portal.Tests/Portal.Tests.csproj --filter Attachments` (no files changed)
- [X] T034 Run minimal build with `dotnet build Portal.sln` or record SSDT-related `Database.sqlproj` limitation and build relevant .NET projects (no files changed)
- [X] T035 Check UI readiness at `http://localhost:64921/Chats`; if unavailable, start `docker compose -f Util/docker-compose.yml up --build -d` (no files changed)
- [X] T036 Run `dotnet test Portal.UiTests/Portal.UiTests.csproj --settings Portal.UiTests/portal-ui.local.runsettings --filter FB_025_chat_attachment_messages` and stop compose stack if it was started only for this run (passed locally after setting host-reachable `DB_CONNECTION_STRING` in `portal-ui.local.runsettings`)
- [X] T036A Route Playwright browser launch through shared `Portal.UiTests/UiBrowserLauncher.cs` and verify no direct `playwright.Chromium.LaunchAsync(...)` calls remain outside the helper
- [X] T037 Update `specs/FB-025-chat-attachment-messages/quickstart.md` only if actual verification commands or constraints differ from the planned flow

---

## Dependencies & Execution Order

- **Setup (Phase 1)**: no dependencies.
- **Foundational (Phase 2)**: depends on Setup and blocks all user stories.
- **US1 (Phase 3)**: depends on Foundation; delivers MVP success/reload/pending behavior.
- **US2 (Phase 4)**: depends on Foundation and can start after shared response/DOM helpers from US1 exist; validates failed state.
- **US3 (Phase 5)**: depends on US1 and US2 terminal state rendering, then removes legacy composer status completely.
- **Final Phase**: after selected user stories; for full FB-025, after US1-US3.

## Parallel Execution Examples

### User Story 1

```text
T011, T012, T013 and T014 can be drafted as one coordinated UI-test batch in Portal.UiTests/FB-025-chat-attachment-messages.cs after seeded helpers are agreed.
T015 can proceed before T016 once foundational transcript contracts are in place.
```

### User Story 2

```text
T019, T020 and T021 can be authored in parallel because they cover UI failure flow and backend safe response behavior.
T022 should complete before T023 finalizes DOM status mapping.
```

### User Story 3

```text
T025 and T026 can be authored in parallel with T027/T028 because they target observable removal of legacy composer status and mobile layout.
```

## Implementation Strategy

### MVP First

1. Complete Phase 1.
2. Complete Phase 2.
3. Complete Phase 3 / US1.
4. Validate successful inline upload, reload persistence and non-blocking pending upload.

### Incremental Delivery

1. Add US1 success/reload path and verify independently.
2. Add US2 failed state and safe message path without breaking US1.
3. Add US3 legacy cleanup and mobile overflow checks.
4. Run backend/build/UI verification from Final Phase.

## Notes

- Do not add EF migrations, Code First schema workflow or Database schema changes for FB-025.
- Do not add a new UI framework, icon package or frontend build pipeline.
- Keep Portal authorized UI unchanged; `docs/Portal-UI-Conventions.md` is not directly applied unless implementation unexpectedly touches Portal views.
- Do not expose `StoredObjectKey`, storage root, internal ids, stack traces, provider details or secrets in ChatWebApp UI or upload responses.
- Pending/failed client-side upload attempts do not need to survive reload; successful attachments must survive reload through persisted FB-009 metadata.
