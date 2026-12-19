# Tasks: Chat investments

**Input**: design documents from `specs/FB-009-chat-attachments/`
**Prerequisites**: [plan.md](./plan.md), [spec.md](./spec.md), [research.md](./research.md), [data-model.md](./data-model.md), [contracts/attachment-endpoints.md](./contracts/attachment-endpoints.md), [quickstart.md](./quickstart.md)

**Tests**: backend tests are required for validation/quota/authorization/data access; UI tests are required in the feature-specific `Portal.UiTests/FB-009-chat-attachments.cs` file.

**Organization: Tasks are grouped by user story so that upload, Portal browsing, and quota/limit behavior can be verified independently after the common foundation.

## Format: `[ID] [P?] [Story] Description`

- **[P]**: can be executed in parallel if the files are different and there is no dependency
- **[Story]**: `US1`, `US2`, `US3`
- The description specifies the exact path to the file or explicitly states that the task does not change files.

## Phase 1: Setup (Shared Infrastructure)

**Purpose**: Prepare a feature structure without user behavior.

- [X] T001 Verify that UI/navigation agreed FB-009 solutions are saved in `specs/FB-009-chat-attachments/spec.md`
- [X] T002 Check Constitution Check and selected technical decisions in `specs/FB-009-chat-attachments/plan.md`
- [X] T003 [P] Add `CHAT_ATTACHMENTS_STORAGE_ROOT` with safe placeholder/comment to `.env.example`, `Portal/.env.example`, `ChatWebApp/.env.example`, `Util/.env.portal.example` and `Util/.env.chatwebapp.example` according to the actual env examples structure
- [X] T004 [P] Create feature-specific test skeleton `Portal.UiTests/FB-009-chat-attachments.cs` with naming/fixtures from existing UI tests
- [X] T005 [P] Create backend test skeleton `Portal.Tests/Attachments/ChatSessionAttachmentTests.cs` for validation, storage metadata and script authorization

---

## Phase 2: Foundational (Blocking Prerequisites)

**Purpose**: general scheme, models and service contracts without which user stories will not start.

**Critical: You cannot start a user story work until this phase is complete.

- [X] T006 Add the metadata table of investments in `Database/dbo/Tables/ChatSessionAttachments.sql` with FK on `ChatSessions`, checks and indices from `specs/FB-009-chat-attachments/data-model.md`
- [X] T007 Add `dbo\Tables\ChatSessionAttachments.sql` to `Database/Database.sqlproj`
- [X] T008 Add `ChatSessionAttachment` entity and `ChatSessionAttachmentStatus` to `Portal/Models/ChatSessions/ChatSessionModels.cs`
- [X] T009 Update `Portal/Data/ApplicationDbContext.cs`: `DbSet<ChatSessionAttachment>`, relationship `ChatSession.Attachments`, indexes, max lengths and enum conversion
- [X] T010 Add SQL schema coverage tests for `ChatSessionAttachments.sql` and `Database.sqlproj` to `Portal.Tests/Attachments/ChatSessionAttachmentSchemaTests.cs`
- [X] T011 Create attachment contracts/results in `Portal/Services/Attachments/AttachmentContracts.cs`
- [X] T012 Create storage options/validation bootstrap config in `Portal/Services/Attachments/AttachmentStorageOptions.cs`
- [X] T013 Create a private filesystem storage abstraction in `Portal/Services/Attachments/IAttachmentStorage.cs` and `Portal/Services/Attachments/FileSystemAttachmentStorage.cs`
- [X] T014 Create attachment validation service in `Portal/Services/Attachments/AttachmentValidationService.cs` for non-empty, size, extension/content type allowlist and sanitized file name
- [X] T015 Create attachment application service in `Portal/Services/Attachments/ChatSessionAttachmentService.cs` for session lookup, quota/capability checks, storage save and metadata persistence
- [X] T016 Register attachment options/services in DI for Portal in `Portal/Program.cs`
- [X] T017 Register attachment options/services in DI for ChatWebApp in `ChatWebApp/Program.cs`
- [X] T018 Add Serilog event names/message templates for accepted/rejected/storage/forbidden attachment paths to `Portal/Services/Attachments/ChatSessionAttachmentService.cs`
- [X] T019 Verify that foundation does not change default route/layout/sidebar/topbar manually without file changes; task does not change files

**Checkpoint: Database project, EF model and shared attachment services are ready; user stories can be implemented.

---

## Phase 3: User Story 1 - Customer Upload (Priority: P1)

**Goal**: The end client uploads a valid document/photo to an active chat session via the icon button next to the message field.

**Independent Test**: Open an active chat link as a client, select a valid file, upload and see safe confirmation without registering.

### Tests / Verification for User Story 1

- [X] T020 [P] [US1] Add backend tests for successful upload metadata/storage in `Portal.Tests/Attachments/ChatSessionAttachmentTests.cs`
- [X] T021 [P] [US1] Add backend tests for unsupported type, empty file and unsafe filename validation to ZZXPH0Z
- [X] T022 [US1] Add Playwright test for visible/enabled upload icon and successful upload in `Portal.UiTests/FB-009-chat-attachments.cs`
- [X] T023 [US1] Add Playwright test for ChatWebApp mobile composer layout without overlap after adding upload icon to `Portal.UiTests/FB-009-chat-attachments.cs`

### Implementation for User Story 1

- [X] T024 [P] [US1] Add ZZXPH0ZZ/upload result field to `ChatWebApp/Models/ChatPageViewModels.cs`
- [X] T025 [US1] Add `OnPostAttachmentAsync` handler to `ChatWebApp/Pages/Link.cshtml.cs` with resolve session token, active chat guard and safe error mapping
- [X] T026 [US1] Update composer markup in `ChatWebApp/Pages/Link.cshtml`: hidden file input, Font Awesome-compatible/icon-style upload button next to message input, antiforgery and upload status/error area
- [X] T027 [US1] Update client-side behavior in `ChatWebApp/Pages/Link.cshtml` or local JS block for file selection, submit upload form and save existing streaming message behavior
- [X] T028 [US1] Update mobile styles composer/upload states in `ChatWebApp/wwwroot/css/chat.css`
- [X] T029 [US1] Add safe upload confirmation rendering to `ChatWebApp/Pages/Link.cshtml` without disclosing storage key/path
- [X] T030 [US1] Integrate accepted upload logging and validation failure logging into `Portal/Services/Attachments/ChatSessionAttachmentService.cs`

**Checkpoint**: US1 is functional and verifiable independently via ChatWebApp upload flow.

---

## Phase 4: User Story 2 - User viewing of attachments (Priority: P1)

**Goal**: The authorized session owner sees a temporary minimum list of attachments and can open/download the available file.

**Independent Test**: After upload, log in to the Portal owner, open the temporary session attachments list and make sure the attachment is only visible to the owner.

### Tests / Verification for User Story 2

- [X] T031 [P] [US2] Add backend authorization tests for owner-only list/download access to ZZXPH0Z
- [X] T032 [P] [US2] Add backend tests for missing metadata/missing file safe failure in `Portal.Tests/Attachments/ChatSessionAttachmentTests.cs`
- [X] T033 [US2] Add Playwright test for Portal temporary attachments list, empty state and download action in `Portal.UiTests/FB-009-chat-attachments.cs`
- [X] T034 [US2] Add Playwright test that another user does not see / download attachment of another owner in `Portal.UiTests/FB-009-chat-attachments.cs`

### Implementation for User Story 2

- [X] T035 [P] [US2] Create view models `AttachmentListViewModel` and `AttachmentListItemViewModel` in `Portal/Models/ChatSessions/ChatSessionAttachmentViewModels.cs`
- [X] T036 [ZUS2] Create owner-only controller `Portal/Controllers/ChatSessionAttachmentsController.cs` with `Index(Guid sessionId)` and `Download(Guid sessionId, Guid attachmentId)`
- [X] T037 [US2] Implement owner/session filtering for list/download in `Portal/Controllers/ChatSessionAttachmentsController.cs` through the current Identity user id
- [X] T038 [US2] Implement Razor view temporary list in `Portal/Views/ChatSessionAttachments/Index.cshtml` with `_Layout`, `wrapper wrapper-content`, `ibox`, Bootstrap table and Font Awesome download action
- [X] T039 [US2] Add empty/error states and Portal notification stack usage to `Portal/Views/ChatSessionAttachments/Index.cshtml`
- [X] T040 [US2] Implement private file streaming without `StoredObjectKey` disclosure in `Portal/Controllers/ChatSessionAttachmentsController.cs`
- [X] T041 [US2] Add forbidden/not-found/storage-missing Serilog logging without file content to `Portal/Controllers/ChatSessionAttachmentsController.cs`

**Checkpoint**: US2 is functional and verifiable independently through Portal owner-only list/download.

---

## Phase 5: User Story 3 - Application of investment limits (Priority: P2)

**Goal**: The system allows attachments on all current Free/Basic/Gold plans, but blocks upload when capability/config override is disabled and DB-backed max size is exceeded.

**Independent Test**: configure Free/Basic/Gold capability/limits in the database and check upload on all current plans without changing the code; blocked upload is checked through disabled capability/override/config scripts, not through Free by default.

### Tests / Verification for User Story 3

- [X] T042 [P] [US3] Add backend quota/capability tests for enabled attachments on current plans and blocked capability/config scenarios in `Portal.Tests/Attachments/ChatSessionAttachmentQuotaTests.cs`
- [X] T043 [P] [US3] Add backend tests for max size from DB-backed limit in `Portal.Tests/Attachments/ChatSessionAttachmentQuotaTests.cs`
- [X] T044 [US3] Playwright test for safe UI error "Attachments are not available for this chat"
- [X] T045 [US3] Playwright test for safe UI error "File is too large" in `Portal.UiTests/FB-009-chat-attachments.cs`

### Implementation for User Story 3

- [X] T046 [US3] Connect `QuotaKeys.Attachments` capability check to `Portal/Services/Attachments/ChatSessionAttachmentService.cs`
- [X] T047 [US3] Connect DB-backed max attachment size lookup to `Portal/Services/Attachments/AttachmentValidationService.cs`
- [X] T048 [US3] Update seed/runtime settings for attachment max size in `Database/dbo/PostDeployment/SeedSettings.sql` without hardcoded business limits in code/config
- [X] T049 [US3] Update quota block logging for tariff disabled and size exceeded in `Portal/Services/Attachments/ChatSessionAttachmentService.cs`
- [X] T050 [US3] Verify that rejected upload does not create a `ChatSessionAttachment` row and does not store a binary file in `Portal.Tests/Attachments/ChatSessionAttachmentQuotaTests.cs`

**Checkpoint: US3 is functional and verifiable independently through DB-backed tariff restrictions.

---

## Final Phase: Polish & Cross-Cutting Concerns

**Purpose**: Final inspection, diagnostics and launch documentation.

- [X] T051 Update `specs/FB-009-chat-attachments/quickstart.md` with actual test filters, storage path setup and schema sync notes after implementation
- [X] T052 `.env.example`, `Portal/.env.example`, `ChatWebApp/.env.example`, `Util/.env.portal.example` and `Util/.env.chatwebapp.example`: all new variables have safe placeholders and no real secrets
- [X] T053 Check no storage keys, raw file content, connection strings, tokens and real paths in tracked source files; task does not change files
- [ ] T054 Execute `dotnet build Portal.sln`; the task does not change files
- [X] T055 Perform 'dotnet test Portal.Tests/Portal.Tests.csproj --filter' Attachments|Quotas|Chat; the task does not change files
- [X] T056 Check availability of `http://localhost:64921/Chats`; if Portal is not running, raise Portal and ChatWebApp via `docker compose -f Util/docker-compose.yml up --build -d`; task does not change files
T057 Run `dotnet test Portal.UiTests/Portal.UiTests.csproj --settings Portal.UiTests/portal-ui.local.runsettings --filter "FB 009"|FB-009|Attachments"; if the compose stack was run only for the test, stop "docker compose -f Util/docker-compose.yml down"; the task does not change files
- [X] T058 Check UI desktop/mobile, empty state, error state, no overlays and keyboard availability upload/download controls; task does not change files
- [X] T059 Check Database schema compare/sync plan for development/test MS SQL target: diff only adds `ChatSessionAttachments` and expected constraints/indexes; the task does not change files
- [X] T060 Check observability: accepted/rejected/storage/forbidden events are diagnosable, and logs contain no secrets, raw file content or redundant PII; the task does not change files
- [X] T061 Check compliance with `docs/Portal-UI-Conventions.md`: notifications are used for Portal errors/results, destructive confirmation/tabs is not applicable; task does not change files

---

## Dependencies & Execution Order

- **Setup (Phase 1)**: no dependencies.
- **Foundational (Phase 2)**: depends on Setup; blocks all user stories.
- **US1 Upload (Phase 3)**: depends on the Foundation; gives the first MVP slice to the client.
- **US2 Portal View/Download (Phase 4)**: Depends on the Foundation and is practically more useful after US1, but owner-only list/download can be tested using seeded metadata.
- **US3 Limits (Phase 5)**: Depends on Foundation; may run in parallel with US2 after shared service contracts, but final acceptance depends on upload flow US1.
- **Final Phase**: After the selected user stories

## Parallel Execution Examples

### After Setup.

```text
T010 schema tests, T011 contracts, T012 options, T013 storage abstraction can be started by separate workers after T006-T009 ownership is clear.
```

### User Story 1

```text
T020/T021 backend tests and T024 view model updates can proceed in parallel with T028 CSS work; T025-T027 depend on service contracts from Foundation.
```

### User Story 2

```text
T031/T032 authorization tests can proceed in parallel with T035 view models; T038 view can proceed after T036 route/controller shape is known.
```

### User Story 3

```text
T042/T043 quota tests can proceed in parallel with T048 seed settings; T046/T047 should be coordinated because they touch attachment services.
```

## Implementation Strategy

### MVP First

1. Complete Phase 1.
2. Complete Phase 2.
3. Complete Phase 3 / US1 upload.
4. Complete the minimum of Phase 4 needed to view uploaded files.
5. Validate build, backend tests and a narrow UI happy path.

### Incremental Delivery

1. Deliver Foundation with schema/model/service contracts.
2. Deliver US1 upload and validate independently.
3. Deliver US2 owner Portal list/download and validate independently.
4. Deliver US3 tariff/size enforcement and validate negative paths.
5. Run Final Phase checks.

## Notes

- Do not add EF migrations or Code First schema workflow.
- Do not add an external storage service, microservice, queue, new UI framework, icon pack or frontend build pipeline.
- Binary files are stored only in private storage root; MS SQL stores metadata and business settings.
- Direct mobile camera capture is not mandatory acceptance criteria; file picker/gallery/files flow is guaranteed.
- For UI tests, check `http://localhost:64921/Chats` before starting and run `Util/docker-compose.yml` if necessary.
