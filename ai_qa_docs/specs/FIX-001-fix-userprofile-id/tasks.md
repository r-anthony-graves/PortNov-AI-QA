# Tasks: Email confirmation drops when creating UserProfile

**Input**: design documents from `/specs/FIX-001-fix-userprofile-id/`  
**Prerequisites**: plan.md, spec.md, research.md, data-model.md, contracts/, quickstart.md

**Tests**: backend/data-access bugfix requires tests and explicit Database checks. EF migrations are not used.

**Organization: tasks are grouped by user story so that US1 can be implemented as MVP bugfix and US2 can be added as observability and safe degradation.

## Format: `[ID] [P?] [Story] Description`

- **[P]**: can be executed in parallel if the files are different and there is no dependency
- **[Story]**: user story to which the task relates (`US1`, `US2`)
- The description specifies the exact path to the file or explicitly states that the task does not change files.

## Phase 1: Setup (Shared Infrastructure)

**Purpose: confirm the context of bugfix and prepare the workspace without changing behavior.

- [x] T001 Verify that the active branch of `004-fix-userprofile-id` legacy and `.specify/feature.json` at the time of implementation indicated `specs/FIX-001-fix-userprofile-id`
- [x] T002 Verify that the UI/navigation solution is recorded as "unchanged" in `specs/FIX-001-fix-userprofile-id/spec.md`
- [x] T003 [P] Check the current `UserProfile` SQL circuit in `Database/dbo/Tables/UserProfile.sql`
- [x] T004 [P] Check the current confirmation bootstrap code in `Portal/Areas/Identity/Pages/Account/ConfirmEmail.cshtml.cs`
- [x] T005 [P] Check the current EF model and mappings in `Portal/Data/ApplicationDbContext.cs`

---

## Phase 2: Foundational (Blocking Prerequisites)

**Purpose: A common framework that blocks user stories.

**Critical: You cannot start a user story work until this phase is complete.

- [x] T006 Confirm that `Portal/Areas/Identity/Pages/Account/ConfirmEmail.cshtml` does not require UI/layout/navigation changes
- [x] T007 Confirm that the fix does not require new roles/policies other than the existing `user` role managed through Identity APIs in `Portal/Areas/Identity/Pages/Account/ConfirmEmail.cshtml.cs`
- [x] T008 Plan to check for no EF migrations through the existing `Portal.Tests/Settings/NoEfMigrationsTests.cs` test
- [x] T009 Verify that `Database/dbo/Tables/UserProfile.sql` is the only Database project object required for schema fix

**Checkpoint: Foundation is ready, user stories can be implemented.

---

## Phase 3: User Story 1 - Successful email confirmation after registration (Priority: P1)

**Goal**: new user opens valid confirmation link, email confirmed, `UserProfile` created with non-nullgenerated `Id`, the role of `user` is assigned, Developer Exception Page does not appear.

**Independent Test**: register a new email, open a confirmation link, check one line of `dbo.UserProfile` with non-null `Id` and correct `UserId`; reopening the link does not create duplicates.

### Tests / Verification for User Story 1

- [x] T010 [P] [US1] Add EF mapping test/test for `UserProfile.Id` value generation to `Portal.Tests/Auth/ConfirmEmailBootstrapTests.cs`
- [x] T011 [P] [US1] Add the SQL schema guard test testing `IDENTITY` for `[Id]` in `Database/dbo/Tables/UserProfile.sql`, in `Portal.Tests/Settings/UserProfileSchemaTests.cs`
- [x] T012 [P] [US1] Expand the idempotency test for a repeat confirmation link and a single `UserProfile` in `Portal.Tests/Auth/ConfirmEmailBootstrapTests.cs`

### Implementation for User Story 1

- [x] T013 [US1] Modify `[Id]` to auto-generated integer primary key in `Database/dbo/Tables/UserProfile.sql`
- [x] T014 [US1] Add explicit EF mapping for `UserProfile` table/key/value generation to `Portal/Data/ApplicationDbContext.cs`
- [x] T015 [US1] Add required/max length mapping for `UserProfile.UserId`, `FirstName`, `LastName` in `Portal/Data/ApplicationDbContext.cs`
- [x] T016 [US1] Check and save idempotent profile creation in ZZXPH0Z
- [x] T017 [ZUS1] Check and save the role of creation/assignment through `RoleManager` and `UserManager` in `Portal/Areas/Identity/Pages/Account/ConfirmEmail.cshtml.cs`.

**Checkpoint: US1 is functional and verifiable independently.

---

## Phase 4: User Story 2 - Diagnosable error when a profile crashes (Priority: P2)

**Goal**: If profile bootstrap or role assignment falls, the user sees a secure status message and the developer receives a Serilog event without token/secrets.

**Independent Test**: simulate the failure path in profile bootstrap and check that `OnGetAsync` returns a page with a secure `StatusMessage`, and the exception does not go to the Developer Exception Page.

### Tests / Verification for User Story 2

- [x] T018 [P] [US2] Add failure-path test for `ConfirmEmailModel.OnGetAsync` to `Portal.Tests/Auth/ConfirmEmailBootstrapTests.cs`
- [x] T019 [P] [US2] Add verification that the confirmation token does not fall into the logged data in `Portal.Tests/Auth/ConfirmEmailBootstrapTests.cs`

### Implementation for User Story 2

- [x] T020 [US2] Add `ILogger<ConfirmEmailModel>` dependency to `Portal/Areas/Identity/Pages/Account/ConfirmEmail.cshtml.cs`
- [x] T021 [US2] Wrap profile/role bootstrap failure into safe result path in `Portal/Areas/Identity/Pages/Account/ConfirmEmail.cshtml.cs`
- [x] T022 [US2] Add Serilog-compatible structured logging for successful email confirmation, profile bootstrap success and profile bootstrap failure in ZZXPH0Z
- [x] T023 [US2] Ensure that logs in `Portal/Areas/Identity/Pages/Account/ConfirmEmail.cshtml.cs` do not contain confirmation token, password, connection string, SMTP secrets or redundant personal data

**Checkpoint: US1 and US2 operate independently; failure path is diagnosed and safe.

---

## Final Phase: Polish & Cross-Cutting Concerns

**Purpose**: Final inspection and general warranties.

- [x] T024 Update `specs/FIX-001-fix-userprofile-id/quickstart.md` if actual commands or checks differ after implementation
- [x] T025 [P] Check the absence of EF migration files and new plaintext secrets in `Portal/`, `Database/`, `Portal.Tests/`
- [x] T026 Perform `dotnet test Portal.Tests/Portal.Tests.csproj --no-restore`
- [x] T027 Perform `dotnet build Portal/Portal.csproj --no-restore`
- [x] T028 Perform `dotnet build Portal.sln --no-restore` or fix the blocker SSDT for `Database.sqlproj` in the final report
- [ ] T029 Check Database schema compare/sync plan for `Database/dbo/Tables/UserProfile.sql` against target MS SQL base `portal` without unexpected data loss
- [ ] T030 Check post-sync SQL result for `dbo.UserProfile`: non-null `Id`, no duplicate `UserId`, successful insert of new profile
- [ ] T031 Check manual flow register -> confirmation link -> ConfirmEmail page without Developer Exception Page
- [ ] T032 Reopen confirmation link without duplicate `UserProfile` and duplicate role assignment
- [x] T033 Check that `Portal/Areas/Identity/Pages/Account/ConfirmEmail.cshtml` and account layout did not change sidebar/topbar/breadcrumbs/navigation
- [x] T034 Check observability: confirmation/profile events logged, errors diagnosed, logs do not contain token/secrets/password/connection string

---

## Dependencies & Execution Order

- **Setup (Phase 1)**: no dependencies.
- **Foundational (Phase 2)**: Depends on Setup and blocks user stories.
- **US1 (Phase 3)**: Depends on Foundational; these are MVP bugfix and must-have scope.
- **US2 (Phase 4)**: depends on Foundational; can be executed after US1 or in parallel with US1 only after agreeing to constructor/test updates.
- **Final Phase**: After the selected user stories

## Parallel Execution Examples

### Phase 1

- T003, T004, T005 can be run in parallel: they read different files and do not change behavior.

### US1

- T011 The SQL schema guard test is located in `Portal.Tests/Settings/UserProfileSchemaTests.cs` and the confirmation tests are in `Portal.Tests/Auth/ConfirmEmailBootstrapTests.cs`.
- T013 and ZZXPH0ZZ/ZZXPH1ZZ affect different files, but the final check must be performed after both tasks.

### US2

- T018 and T019 can be prepared together in `Portal.Tests/Auth/ConfirmEmailBootstrapTests.cs`, but the implementation of T020-ZT023 must be done sequentially due to the change in constructor and logging behavior.

## Implementation Strategy

### MVP First

1. Complete Phase 1.
2. Complete Phase 2.
3. Complete Phase 3 / US1.
4. Run T026 and T027.
5. Manually validate confirmation link against SQL Server target or local equivalent.

### Incremental Delivery

1. Ship US1 to remove the registration blocker.
2. Add US2 to make profile bootstrap failures safe and diagnosable.
3. Complete Final Phase with Database schema compare/sync and manual auth flow checks.

## Notes

- Do not add EF migrations or Code First schema workflow.
- Do not add a new UI framework, icon pack, frontend build pipeline, queues, services or microservices.
- Do not change Register/Login/ConfirmEmail UI or navigation without returning to spec clarification.
- Schema changes must go through `Database` project and schema compare/sync.
- SQL Server-specific `IDENTITY` behavior can not be considered covered only by EF InMemory tests.
