# Tasks: Correction of deleting the chat link

**Input**: design documents from `/specs/FIX-002-fix-chat-link-delete/`
**Prerequisites**: plan.md (required), spec.md (required), research.md, data-model.md, contracts/

**Tests**: Backend tests are required for data access, branching, authorization and resolver behavior. Required.feature-specific Playwright UI test because user state-changing UI deletion flow must stopShow developer exception.

**Observability**: Check Serilog logging for successful soft-delete, denied/missing delete and persistence/concurrency errors without PII, session token hash, password hash and transcript content.

**Organization: Tasks are grouped by user story so that each story can be implemented and verified independently.

## Format: `[ID] [P?] [Story] Description`

- **[P]**: can be executed in parallel if the files are different and there is no dependency
- **[Story]**: user story to which the task relates (`US1`, `US2`,...)
- The description specifies the exact path to the file or explicitly states that the task does not change files.

## Phase 1: Setup (Shared Infrastructure)

**Purpose**: Confirm the context of FIX-002 and prepare work points for change without changing behavior.

- [x] T001 Check what active feature points to `specs/FIX-002-fix-chat-link-delete` in `.specify/feature.json`
- [x] T002 Check the agreed soft-delete solution, identifier reservation and UI/navigation constraints in `specs/FIX-002-fix-chat-link-delete/spec.md`
- [x] T003 Check Constitution Check and planned source paths in `specs/FIX-002-fix-chat-link-delete/plan.md`
- [x] T004 View the current `ChatLink` model and view models in `Portal/Models/ChatLinks/ChatLinkModels.cs` and `Portal/Models/ChatLinks/ChatLinkViewModels.cs`
- [x] T005 [P] View current schema constraints/indexes for chat links and sessions in ZZXPH0Z and `Database/dbo/Tables/ChatSessions.sql`
- [x] T006 [P] View current chat link backend tests in `Portal.Tests/ChatLinks/ChatLinkAuthorizationTests.cs`, `Portal.Tests/ChatLinks/ChatLinkResolutionApiTests.cs` and `Portal.Tests/ChatLinks/ChatLinkSchemaTests.cs`

---

## Phase 2: Foundational (Blocking Prerequisites)

**Purpose**: Add a common soft-delete state to schema/model and synchronize data access to user story work.

**Critical: You cannot start a user story work until this phase is complete.

- [x] T007 Add nullable `[DeletedUtc] DATETIME2(7) NULL` to the `dbo.ChatLinks` table in `Database/dbo/Tables/ChatLinks.sql`
- [x] T008 `UX_ChatLinks_ServerIdentifier` in `Database/dbo/Tables/ChatLinks.sql` remains unfiltered unique index and reserves deleted identifiers
- [x] T009 Verify that `FK_ChatSessions_ChatLinks` in `Database/dbo/Tables/ChatSessions.sql` does not receive `ON DELETE CASCADE`
- [x] T010 Add `DeletedUtc` property to `Portal/Models/ChatLinks/ChatLinkModels.cs`
- [x] T011 Synchronize EF Core mapping/default expectations for `ChatLink.DeletedUtc` in `Portal/Data/ApplicationDbContext.cs`
- [x] T012 [P] Update schema assertions for `DeletedUtc`, unique reservation and non-cascade FK in `Portal.Tests/ChatLinks/ChatLinkSchemaTests.cs`
- [x] T013 [P] Update shared test data helpers for deleted/used chat links in `Portal.Tests/ChatLinks/ChatLinkTestData.cs`
- [x] T014 [P] Prepare shared UI test helper or fixture support for FIX-002 used-link scenario in `Portal.UiTests/FIX-002-fix-chat-link-delete.cs`

**Checkpoint**: schema/model foundation is ready, user stories can be implemented.

---

## Phase 3: User Story 1 - Delete used link without error (Priority: P1)

**Goal**: The owner deletes the used chat link from tab `Chat links`, does not see the developer exception, the link is hidden and the public URL becomes inaccessible.

**Independent Test**: create a link, create a linked `ChatSession`, delete a link through service/UI, check success result, no link in the list tab and unavailable public resolver status.

### Tests / Verification for User Story 1

- [x] T015 [P] [US1] Add backend test `DeleteAsync_SoftDeletesOwnedLinkWithSessions` to `Portal.Tests/ChatLinks/ChatLinkAuthorizationTests.cs`
- [x] T016 [P] [US1] Add backend test `BuildLinksTabAsync_ExcludesDeletedLinks` to `Portal.Tests/ChatLinks/ChatLinkAuthorizationTests.cs`
- [x] T017 [P] [US1] Add resolver test `ResolveAsync_ReturnsInactiveForDeletedLink` in `Portal.Tests/ChatLinks/ChatLinkResolutionApiTests.cs`
- [x] T018 [P] [US1] Add Playwright test `FIX_002_DeleteUsedChatLink_DoesNotShowDeveloperException` to `Portal.UiTests/FIX-002-fix-chat-link-delete.cs`

### Implementation for User Story 1

- [x] T019 [ZUS1] `BuildLinksTabAsync` to filter `DeletedUtc == null` in `Portal/Services/ChatLinks/ChatLinkService.cs`
- [x] T020 [US1] Update ZZXPH0Z or add delete-specific lookup so deleted links are excluded from normal operations in `Portal/Services/ChatLinks/ChatLinkService.cs`
- [x] T021 [US1] Implement used-link soft-delete in `DeleteAsync` by setting `DeletedUtc`, `IsActive=false`, `UpdatedUtc` in ZZXPH4Z
- [x] T022 [US1] `LinkResolutionService.ResolveAsync` so deleted links return unavailable status and never `Ready` or `PasswordRequired` in `Portal/Services/ChatLinks/LinkResolutionService.cs`
- [x] T023 [US1] Check redirect success message remains standard notification stack for delete flow in `Portal/Controllers/ChatsController.cs`
- [x] T024 [US1] Check existing confirmation dialog attributes remain intact for delete button in `Portal/Views/Chats/_LinksTab.cshtml`

Checkpoint: User Story 1 is functional and verifiable independently.

---

## Phase 4: User Story 2 - Preserve Session History (Priority: P1)

**Goal**: deleting chat link saves existing sessions and dependent data for future dashboard/audit.

**Independent Test**: after deleting the used link, verify that `ChatSessions` and dependent rows remain and keep valid `ChatLinkId`.

### Tests / Verification for User Story 2

- [x] T025 [P] [US2] Add backend test `DeleteAsync_PreservesChatSessionsForDeletedLink` to `Portal.Tests/ChatLinks/ChatLinkAuthorizationTests.cs`
- [x] T026 [P] [US2] Add backend test for dependent session messages/field values preservation in `Portal.Tests/ChatLinks/ChatLinkAuthorizationTests.cs`
- [x] T027 [P] [US2] Add regression assertion that deleting used link does not throw `DbUpdateException` in `Portal.Tests/ChatLinks/ChatLinkAuthorizationTests.cs`

### Implementation for User Story 2

- [x] T028 [ZUS2] Add session existence check in `DeleteAsync` using `context.ChatSessions.AnyAsync` in `Portal/Services/ChatLinks/ChatLinkService.cs`
- [x] T029 [US2] Ensure used-link branch never calls `context.ChatLinks.Remove(link)` in `Portal/Services/ChatLinks/ChatLinkService.cs`
- [x] T030 [US2] Add Serilog information log for soft-delete with LinkId, TemplateId, UserId and HasSessions/count without PII in `Portal/Services/ChatLinks/ChatLinkService.cs`
- [x] T031 [US2] Add Serilog warning/error handling for persistence conflict without transcript, password hash or session token hash in `Portal/Services/ChatLinks/ChatLinkService.cs`

**Checkpoint: User Stories 1 and 2 operate independently and store historical data.

---

## Phase 5: User Story 3 - Protection against the removal of someone else's link (Priority: P2)

**Goal**: not-owned, missing and already-deleted delete attempts are controlled, non-disclosing business results.

**Independent Test**: alien user or repeated delete cannot modify link/session data and receives safe failure result.

### Tests / Verification for User Story 3

- [x] T032 [P] [US3] Update `OwnerOnlyLifecycleOperations_RejectOtherUsers` for deleted-aware lookup in `Portal.Tests/ChatLinks/ChatLinkAuthorizationTests.cs`
- [x] T033 [P] [US3] Add backend test `DeleteAsync_ReturnsFailureForAlreadyDeletedLink` in `Portal.Tests/ChatLinks/ChatLinkAuthorizationTests.cs`
- [x] T034 [P] [US3] Add backend test `CreateAsync_RejectsIdentifierReservedByDeletedLink` in `Portal.Tests/ChatLinks/ChatLinkAuthorizationTests.cs`

### Implementation for User Story 3

- [x] T035 [US3] Ensure update/activate/deactivate/regenerate/delete queries exclude `DeletedUtc != null` in `Portal/Services/ChatLinks/ChatLinkService.cs`
- [x] T036 [US3] Ensure custom identifier uniqueness check still considers deleted rows in `ResolveIdentifierAsync` in `Portal/Services/ChatLinks/ChatLinkService.cs`
- [x] T037 [US3] Ensure random identifier generation remains collision-safe against deleted rows through existing generator uniqueness query in `Portal/Services/ChatLinks/LinkIdentifierGenerator.cs`
- [x] T038 [US3] Verify controller failure redirect uses safe notification and no data disclosure in `Portal/Controllers/ChatsController.cs`

**Checkpoint**: User Stories 1, 2 and 3 work without weakening authorization/security.

---

## Final Phase: Polish & Cross-Cutting Concerns

**Purpose**: final check, schema sync readiness and documentation.

- [x] T039 [P] Update actual verification notes if commands differ in `specs/FIX-002-fix-chat-link-delete/quickstart.md`
- [x] T040 [P] Check that FIX-002 does not add environment variables and `.env.example` remains unchanged unless implementation unexpectedly adds integration in `.env.example`
- [x] T041 Perform backend/schema tests: `dotnet test Portal.Tests/Portal.Tests.csproj --filter "FullyQualifiedName~ChatLink"` without changing files
- [ ] T042 Minimum build: `dotnet build Portal.sln` without changing files
- [x] T043 Check availability of `http://localhost:64921/Chats`; if Portal is not running, raise `docker compose -f Util/docker-compose.yml up --build -d` without changing files
- [x] T044 Run UI tests: `dotnet test Portal.UiTests/Portal.UiTests.csproj --settings Portal.UiTests/portal-ui.local.runsettings --filter "FullyQualifiedName~FIX_002"` without changing files
- [x] T045 If the compose stack was run only for the UI test, stop it `docker compose -f Util/docker-compose.yml down` without changing the files.
- [ ] T046 Check Database schema compare/sync plan for remote target database: only `ChatLinks.DeletedUtc`, no cascade delete, no identifier uniqueness relaxation without changing files
- [x] T047 Check observability: delete/soft-delete, denied delete and persistence errors logged without secrets, PII, transcript, password hash or session token hash in `Portal/Services/ChatLinks/ChatLinkService.cs`
- [x] T048 Check UI manually: desktop/mobile tab `Chat links`, confirmation dialog, notification stack, no text overlap and no developer exception page without changing files

---

## Dependencies & Execution Order

- **Setup (Phase 1)**: no dependencies.
- **Foundational (Phase 2)**: Depends on Setup and blocks all user stories.
- **US1 (Phase 3)**: Depends on Foundational; MVP to correct user error.
- **US2 (Phase 4)**: Depends on Foundational and can be run in parallel with part of US1 tests, but is finally validated after delete implementation.
- **US3 (Phase 5)**: Depends on Foundational; better done after US1 to reuse deleted-aware service behavior.
- **Final Phase**: After the selected user stories

## Parallel Execution Examples

### Setup

- `T004`, `T005`, `T006` can be run in parallel: they read different files and do not change behavior.

### Foundational

- After `T007`, `T012`, `T013`, `T014` can be prepared in parallel with model/service work, as they affect different test files.

### User Story 1

- `T015`, `T016`, `T017`, `T018` can be written in parallel before implementation.
- `T023` and `T024` can be tested in parallel with `T019`-`T022` if the Razor/controller flow does not change.

### User Story 2

- `T025`, `T026`, `T027` can be written in parallel, then integrated with `T028`-`T031`Z.

### User Story 3

- `T032`, `T033`, `T034` can be written in parallel, then complete `T035`-`T038`.

## Implementation Strategy

### MVP First

1. Complete Phase 1.
2. Complete Phase 2.
3. Complete Phase 3 / User Story 1.
4. Run backend ChatLink tests for US1 and manually verify delete link no longer throws.

### Incremental Delivery

1. Foundation ready with schema/model soft-delete state.
2. Add US1 soft-delete and public resolver behavior.
3. Add US2 preservation assertions and logging hardening.
4. Add US3 not-owned/already-deleted/identifier-reservation tests.
5. Run final build, backend tests, UI readiness and Playwright test.

## Notes

- Do not add EF migrations or Code First schema workflow.
- Do not add cascade delete from `ChatLinks` to `ChatSessions`.
- Do not filter deleted rows out of the unique reservation for `(ChatLinkServerId, IdentifierNormalized)`.
- Do not add new UI framework, icon pack or frontend build pipeline.
- Keep the existing Portal tab, confirmation dialog and notification patterns from `docs/Portal-UI-Conventions.md`.
- UI tests require a running Portal at `http://localhost:64921`; if it cannot be started, report that UI tests require a pre-running application.
