---
Description: "Problems of implementing FB-057 Contacts"
---

# Tasks: FB-057 Contacts

**Input data**: Design documents from `specs/FB-057-contacts-section/`  
**Preconditions**: `plan.md`, `spec.md`, `research.md`, `data-model.md`, `contracts/contacts-portal-contract.md`, `quickstart.md`  
**Tests**: required for backend extraction/dedupe/delete/filter logic and for UI/navigation changes via `Portal.UiTests/FB-057-contacts-section.cs`.

**Observability**: feature logs extraction skipped/created/updated/merged/delete/filter events through safe metadata only: ids, owner id, counts/status. Raw phone/email/address/transcript values are not logged in or sent to the debug panel.

## Format: '[ID] [P?] [Story] Description'

- **[P]**: can be executed in parallel if the files are different and do not depend on the unfinished task
- **[Story]**: user story (`US1`, `US2`, `US3`, `US4`) for story phases only
- The description specifies the exact path to the file or explicitly states that the task does not change files.

## Phase 1: Setup (Common Infrastructure)

**Appointment**: Confirm feature context, UI references, and existing integration points without changing behavior.

- [X] T001 Check active feature and branch by `.specify/feature.json` and `specs/FB-057-contacts-section/plan.md` (without changing files)
- [X] T002 Check the UI references `UILib/table_data_tables.html`, `UILib/contacts.html`, `UILib/contacts_2.html`, `UILib/sweetalert.html`, `UILib/notifications.html`, `UILib/toast_notifications.html` and the rules of `docs/Portal-UI-Conventions.md` (no file changes)
- [X] T003 [P] Check current sidebar/layout patterns in `Portal/Views/Shared/_Navigation.cshtml`, `Portal/Views/Shared/_Layout.cshtml`, `Portal/Views/Shared/_TopNavbar.cshtml` (no file changes)
- [X] T004 [P] Check current Chat Sessions route/filter/query patterns in `Portal/Controllers/ChatSessionsController.cs`, `Portal/Services/ChatSessions/ChatSessionDashboardQueryService.cs`, `Portal/Models/ChatSessions/ChatSessionDashboardViewModels.cs`, `Portal/Views/ChatSessions/Index.cshtml` (no file changes)
- [X] T005 [P] Check the current client-message side effects in `Portal/Services/ChatAi/ChatOrchestrationService.cs` and the existing structured extraction safe-failure pattern in `Portal/Services/ChatAi/SimplePromptStructuredDataCollector.cs`.

---

## Phase 2: Foundational (Blocking Preconditions)

**Appointment**: add a common schema/model/service framework without which user stories cannot be implemented securely.

**Critical: You cannot start a user story work until this phase is complete.

- [X] T006 Create an active contacts table with owner scope, display label and timestamps in `Database/dbo/Tables/Contacts.sql`
- [X] T007 Create contact values table with phone/email/address value types, display value, normalized value, source message/session metadata, constraints and filtered unique indexes on owner-normalized phone/email in ZZXPH0Z
- [X] T008 Create contact-session links table with owner scope, unique `(ContactId, ChatSessionId)` and query indexes in `Database/dbo/Tables/ContactSessions.sql`
- [X] T009 Create an internal audit table deleted contact snapshots with `ValuesJson`, `SessionIdsJson`, `DeletedUtc`, `DeletedByUserId` and `SnapshotSchemaVersion` in `Database/dbo/Tables/DeletedContacts.sql`
- [X] T010 Update Database project Build includes for new SQL table files in `Database/Database.sqlproj`
- [X] T011 Create EF entities, enums and runtime DTOs for `Contact`, `ContactValue`, `ContactSession`, `DeletedContact`, `ContactExtractionResult` in `Portal/Models/Contacts/ContactModels.cs`
- [X] T012 Create Contacts list/delete/filter view models and row formatting contracts in `Portal/Models/Contacts/ContactViewModels.cs`
- [X] T013 Synchronize `DbSet` and `OnModelCreating` mappings for Contacts/ContactValues/ContactSessions/DeletedContacts with Database project in `Portal/Data/ApplicationDbContext.cs`
- [X] T014 [P] Create service skeletons/interfaces for extraction, merge/upsert, query, deletion and normalizers in `Portal/Services/Contacts/ContactExtractionService.cs`, `Portal/Services/Contacts/ContactMergeService.cs`, `Portal/Services/Contacts/ContactQueryService.cs`, `Portal/Services/Contacts/ContactDeletionService.cs`, `Portal/Services/Contacts/ContactNormalizers.cs`
- [X] T015 Register Contacts services in DI without new external connections or `.env.example` variables in `Portal/Program.cs`
- [X] T016 Add safe Serilog event naming/metadata helpers or local logging scopes for Contacts services to `Portal/Services/Contacts/ContactExtractionService.cs`

**Checkpoint**: schema/model/service foundation is ready, user stories can be implemented.

---

## Phase 3: User Story 1 - Automatic contact appearance (Priority: P1)

**Purpose**: After each accepted client message, create the current owner’s contact if a normalized phone or email is detected, and do not create a name/address contact without a key value.  
**Independent verification**: The backend test creates the session/message of the current owner with the name phone/email/address and checks for contact + values + session link; a separate test with name/address only checks for no contact.

### Tests / Verification for User History 1

- [X] T017 [P] [US1] Add backend tests for no-key skip, ambiguous/non-client phone/email skip, create with phone/email, full-name/address capture and no mutation of business JSON in `Portal.Tests/Contacts/FB057_ContactExtractionTests.cs`
- [X] T018 [P] [US1] Add backend tests for email normalization, US-default E.164 phone normalization and display value preservation in `Portal.Tests/Contacts/FB057_ContactNormalizersTests.cs`

### Implementation of user history 1

- [X] T019 [P] [US1] Implement email/phone/address normalization helpers, including E.164 when possible with US default region, in `Portal/Services/Contacts/ContactNormalizers.cs`
- [X] T020 [US1] Create-only path for extracted contact values and idempotent session link in ZZXPH0Z
- [X] T021 [US1] Implement platform-managed contact extraction gate for latest client message plus bounded session context
- [X] T022 [US1] Integrate best-effort `IContactExtractionService.UpdateFromClientMessageAsync` after accepted client message persistence in `Portal/Services/ChatAi/ChatOrchestrationService.cs`
- [X] T023 [US1] Add safe logging for skipped/no-key, created and failed extraction without raw PII to `Portal/Services/Contacts/ContactExtractionService.cs`

**Checkpoint**: US1 is functional and verifiable independently through the backend tests/DB state.

---

## Phase 4: User history 2 - Deduplication and addition of contact (Priority: P1)

**Purpose**: Repeated sessions of the same owner update the existing contact on normalized phone/email, do not affect other owners and combine multiple matching contacts of the current owner.  
**Independent verification**: Backend tests create duplicate sessions with the same email/phone, cross-owner duplicate and conflict merge case; the result is one owner-scoped contact with unique values and all session links.

### Tests / Verification for User History 2

- [X] T024 [P] [US2] Add backend tests for owner-scoped email/phone dedupe, cross-owner isolation and update with new values in `Portal.Tests/Contacts/FB057_ContactMergeTests.cs`
- [X] T025 [P] [US2] Add backend tests for merge two matching contacts, preserving unique values and session links in `Portal.Tests/Contacts/FB057_ContactMergeTests.cs`

### Implementation of user history 2

- [X] T026 [US2] Implement owner-scoped match lookup only by normalized phone/email
- [X] T027 [ZUS2] Implement update existing contact with unique new values, `UpdatedUtc`, `LastExtractedUtc` and session link refresh in `Portal/Services/Contacts/ContactMergeService.cs`
- [X] T028 [US2] Merge of multiple owner contacts with preservation of values, session links and one surviving display label in ZZXPH0Z
- [X] T029 [US2] race/conflict path with safe retry or safe failure status
- [X] T030 [US2] Add safe logging for updated, merged, linked and rejected cross-owner attempts without raw PII in ZZXPH0Z

**Checkpoint**: US1 and US2 operate independently, duplicate/cross-owner cases are covered by backend tests.

---

## Phase 5: User Story 3 - View Contacts and transition to sessions (Priority: P2)

**Purpose**: The user sees Contacts in the sidebar after Chat Templates, opens the owner-scoped table and goes to Chat Sessions with an active contact filter.  
**Independent verification**: UI test checks sidebar order, empty/table states, columns, Sessions redirect and filtered Chat Sessions list; backend tests check owner validation and pagination preserving `ContactId`.

### Tests / Verification for User History 3

- [X] T031 [P] [US3] Add controller/query tests for `GET /Contacts` owner scope, empty state model and table row formatting in `Portal.Tests/Contacts/FB057_ContactsControllerTests.cs`
- [X] T032 [P] [US3] Add backend tests for `ChatSessions?ContactId=` owner validation, invalid/foreign filter behavior and pagination preserving ContactId in `Portal.Tests/ChatSessions/FB057_ChatSessionContactFilterTests.cs`
- [X] T033 [US3] Add Playwright UI tests for sidebar order after Chat Templates, Contacts empty/table states, columns and Sessions redirect/filter in `Portal.UiTests/FB-057-contacts-section.cs`

### Implementation of user history 3

- [X] T034 [US3] Implement owner-scoped Contacts query, value grouping, session count and fallback label in ZZXPH0Z
- [X] T035 [US3] Create `ContactsController` with `[Authorize]`, `GET /Contacts`, safe load failure notification and empty safe model in `Portal/Controllers/ContactsController.cs`
- [X] T036 [ZUS3] Create Razor view Contacts table/empty state with `Home / Contacts` breadcrumbs, `wrapper wrapper-content`, `ibox`, `table-responsive`, Bootstrap table/buttonsZ and Font Awesome icons in `Portal/Views/Contacts/Index.cshtml`
- [X] T037 [ZUS3] Add sidebar `Contacts` immediately after `Chat Templates` with existing active-state helper in `Portal/Views/Shared/_Navigation.cshtml`
- [X] T038 [US3] Add `ContactId`, `ContactLabel`, `HasFilters` and normalization behavior in `Portal/Models/ChatSessions/ChatSessionDashboardViewModels.cs`
- [X] T039 [US3] Implement owner-scoped `ContactId` filter join through `ContactSessions` in dashboard query in `Portal/Services/ChatSessions/ChatSessionDashboardQueryService.cs`
- [X] T040 [US3] `ChatSessionsController.Index` to resolve/validate contact filter and return safe warning for invalid/foreign contacts in `Portal/Controllers/ChatSessionsController.cs`
- [X] T041 [US3] Update Chat Sessions filter UI, active filter label, clear filters behavior and pagination links preserving `ContactId` in `Portal/Views/ChatSessions/Index.cshtml`

**Checkpoint**: The user can view contacts and navigate to linked sessions without access to foreign owner data.

---

## Phase 6: User History 4 - Contact Deletion (Priority: P3)

**Purpose**: The user deletes active contact after confirmation; `DeletedContacts` audit snapshot is created before delete, and sessions/messages/attachments chat remains.  
**Independent verification**: Backend tests confirm snapshot + active aggregate deletion without session deletion; UI tests confirm ZZXPH0Z behavior and notifications.

### Tests / Verification for User History 4

- [X] T042 [P] [US4] Add backend tests for transactional `DeletedContacts` snapshot, active contact/value/link deletion and preserving chat sessions/messages in `Portal.Tests/Contacts/FB057_ContactDeletionAuditTests.cs`
- [X] T043 [P] [US4] Add controller tests for owner validation, missing/foreign contact safe result and POST delete redirect notifications to `Portal.Tests/Contacts/FB057_ContactsControllerTests.cs`
- [X] T044 [US4] Add Playwright UI tests for Delete confirmation cancel/confirm, notification stack and absence of owner-facing DeletedContacts UI/search/restore/export in `Portal.UiTests/FB-057-contacts-section.cs`

### Implementation of user history 4

- [X] T045 [US4] `ContactDeletionService.DeleteAsync` with owner validation, transaction, audit snapshot write and active aggregate delete in `Portal/Services/Contacts/ContactDeletionService.cs`
- [X] T046 [US4] Add POST `Delete` action with antiforgery, safe missing/foreign behavior and TempData notifications in `Portal/Controllers/ContactsController.cs`
- [X] T047 [ZUS4] Add Delete POST forms using shared confirmation dialog `data-confirm-*` or `data-confirm-form` pattern in Contacts table in `Portal/Views/Contacts/Index.cshtml`
- [X] T048 [US4] Add safe logging for audit snapshot saved, delete success/failure and owner validation rejected without raw PII in `Portal/Services/Contacts/ContactDeletionService.cs`

**Checkpoint**: contact delete is user-managed, audited and does not delete the original chat sessions.

---

## Final Phase: Polish and Cross-cutting Concerns

**Appointment**: Final check, UI/Database conformance and backlog closeout.

- [X] T049 [P] Update `specs/FB-057-contacts-section/quickstart.md` with actual commands/verification results or blocker notes after implementation
- [X] T050 Check the absence of EF migrations and Code First schema workflow in `Portal/` and `Database/` (no file changes)
- [X] T051 Verify that `.env.example` is not modified for FB-057 or contains only already-existing documented variables without secrets in `.env.example`
- [X] T052 Implement owner-visible create/update contact notification handling through shared notification stack, without page-wide banners or raw PII, in `Portal/Controllers/ContactsController.cs` and `Portal/Views/Contacts/Index.cshtml`
- [X] T053 Perform a minimum build of `dotnet build Portal.sln --no-restore` from the root of the repository (without changing files)
- [X] T054 Perform focused backend tests `dotnet test Portal.Tests/Portal.Tests.csproj --filter "FB057|"Contact" from the root of the repository (without changing files)
- [X] T055 Database project schema artifacts and includes for Contacts/ContactValues/ContactSessions/DeletedContacts in `Database/Database.sqlproj` and `Database/dbo/Tables/` (no file changes)
- [X] T056 Database schema compare/sync plan against remote target DB: additive tables/indexes/constraints only, no destructive changes to sessions/messages/attachments
- [X] T057 Check the availability of `http://localhost:64921/Chats`; if the Portal is not running, raise the stack `docker compose -f Util/docker-compose.yml up --build -d` and wait for `/Chats` (no file changes)
- [X] T058 Run UI tests `dotnet test Portal.UiTests/Portal.UiTests.csproj --settings Portal.UiTests/portal-ui.local.runsettings --filter FB057` and stop compose with `docker compose -f Util/docker-compose.yml down` if started only for tests
- [X] T059 Check that feature-specific Playwright tests use `Portal.UiTests/UiBrowserLauncher.cs` and do not add direct `playwright.Chromium.LaunchAsync(...)` to `Portal.UiTests/FB-057-contacts-section.cs`
- [X] T060 Check UI conformance: desktop/mobile layout, empty/error states, no overlap/horizontal overflow, shared confirmation dialog and notification stack in `Portal/Views/Contacts/Index.cshtml` and `Portal/Views/ChatSessions/Index.cshtml`
- [X] T061 Verify that implementation adapts agreed `UILib/*.html` references and does not copy demo dependencies or add a new frontend framework/pipeline in `Portal/Views/Contacts/Index.cshtml`
- [X] T062 Check observability: logs contain ids/counts/status only and no raw phone/email/address/transcript values in `Portal/Services/Contacts/`
- [X] T063 After successful checks, update only item `FB-057` with `[ ]` on `[x]` in `docs/Feature-Backlog.md`; if the blocker remains, leave `[ ]` and lock the blocker in `specs/FB-057-contacts-section/quickstart.md`

---

## Dependencies and implementation

- **Setup (Phase 1)**: no dependencies.
- **Foundational (Phase 2)**: Depends on Setup and blocks all user stories.
- **US1 (Phase 3)**: depends on Foundational; MVP cut for automatic contact creation.
- **US2 (Phase 4)**: depends on US1 create path and extends merge/upsert logic.
- **US3 (Phase 5)**: depends on Foundational; uses data generated by ZZXPH1ZZ/ZZXPH2ZZ for the full UI scenario, but controller/query/view can be developed after foundation.
- **US4 (Phase 6)**: depends on Foundational and Contacts UI/service contracts; delete UI depends on US3 view.
- **Final phase.**: After the selected amount of user stories.

## Parallel opportunities

- **Setup**: T003, T004, T005 can be done in parallel because it reads different integration areas.
- **Foundation**: T006-T009 can be executed in parallel as different SQL files; T011-T012 and T014 can be prepared in parallel after agreeing entity names.
- **US1*: T017 and T018 can be written in parallel; T019 can be implemented in parallel with T020 if the public normal contractor is agreed.
- **US2**: T024 and T025 can be written in parallel in the same test file when coordinating test fixtures; T026-ZT030 must go sequentially because of shared merge service.
- **US3**: T031 and T032 can be written in parallel; T034-ZT037 and T038-ZT041 affect different vertical slices and can go parallel after ZZXPH6ZZ/ZZXPH7ZZ.
- **US4**: T042 and T043 can be written in parallel; T045-T048 go sequentially because controller/view depend on deletion service contract.

## Implementation strategy

### MVP first

1. Complete Phase 1.
2. Complete Phase 2.
3. Complete Phase 3 / US1.
4. Run backend tests for `FB057_ContactExtractionTests` and `FB057_ContactNormalizersTests`.
5. Stop and check that contact appears only at phone/email and links current session.

### Incremental delivery

1. Add US2 dedupe/merge and run `Portal.Tests/Contacts/FB057_ContactMergeTests.cs`.
2. Add US3 UI/filter and run controller/query tests plus UI tests for navigation/table/sessions redirect.
3. Add US4 delete/audit and run deletion/controller/UI delete tests.
4. Complete full build, backend, UI, Database schema compare/sync validation and backlog closeout.

## Notes

- Do not add EF migrations or Code First schema workflow.
- Do not add a new UI framework, icon pack, DataTables dependency or frontend build pipeline.
- `DeletedContacts` is an internal audit storage only: do not add owner/admin UI, search, restore or export.
- Contact extraction must not change `ChatSessionStructuredDataState.BusinessDataJson`.
- Backfill historical sessions are not included in the MVP.
- The `FB-057` backlog feature is considered complete only after successful checks and updates to `docs/Feature-Backlog.md` on `[x]`.
