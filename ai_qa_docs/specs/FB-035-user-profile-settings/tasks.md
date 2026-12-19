# Tasks: User profile settings

**Input data**: Design documents from `specs/FB-035-user-profile-settings/`  
**Preconditions**: [plan.md](plan.md), [spec.md](spec.md), [research.md](research.md), [data-model.md](data-model.md), [contracts/profile-mvc-contract.md](contracts/profile-mvc-contract.md), [quickstart.md](quickstart.md)

**Tests**: backend/data/authorization/UI behavior is not trivial, so tasks for `Portal.Tests` and `Portal.UiTests` are mandatory.  
**Organization**: The tasks are grouped by user story so that each story can be implemented and verified independently after the foundational phase.

## Format: '[ID] [P?] [Story] Description'

- **[P]**: can be executed in parallel if the files are different and there is no dependency
- **[Story]**: user story to which the task relates (`US1`, `US2`, `US3`).
- The description specifies the exact path to the file or explicitly states that the task does not change files.

## Phase 1: Setup (Common Infrastructure)

**Appointment**: Prepare the structure of the feature without changing behavior.

- [X] T001 Check that UI/navigation solutions are closed and checklist green in `specs/FB-035-user-profile-settings/spec.md` and `specs/FB-035-user-profile-settings/checklists/requirements.md` (do not change files)
- [X] T002 Check the constitutional check and the planned structure in `specs/FB-035-user-profile-settings/plan.md` (do not change files)
- [X] T003 [P] Create profile view models file `Portal/Models/UserProfiles/UserProfileViewModels.cs`
- [X] T004 [P] Create a profile service interface `Portal/Services/UserProfiles/IUserProfileService.cs`
- [X] T005 [P] Create a skeleton implementation profile service `Portal/Services/UserProfiles/UserProfileService.cs`
- [X] T006 [P] Create skeleton UI tests for this feature `Portal.UiTests/FB-035-user-profile-settings.cs`

---

## Phase 2: Foundational (Blocking Preconditions)

**Appointment**: General schema, runtime model, DI and baseline tests that block all user stories.

**Critical: You cannot start a user story work until this phase is complete.

- [X] T007 Update `Database/dbo/Tables/UserProfile.sql`: add `BusinessName`, structured mailing/billing columns, `BillingAddressSameAsMailing`, nullable `UpdatedUtc`, unique index/constraint for `UserId`, without destructive changes
- [X] T008 Sync `Portal/Data/ApplicationDbContext.cs` with Database schema: add new properties `UserProfile`, max lengths, `BillingAddressSameAsMailing` default, nullable`UpdatedUtc`, unique index for `UserId`, remove reliance on instance ZZXPH5ZZ/ZZXPH6ZZ anti-pattern if this code is affected
- [X] T009 Register ZZXPH0ZZ/ZZXPH1ZZ with DI in `Portal/Program.cs`
- [X] T010 [P] Update schema alignment tests in `Portal.Tests/Settings/UserProfileSchemaTests.cs` for new columns, `BillingAddressSameAsMailing`, nullable `UpdatedUtc`, `UserId` uniqueness and `Id` identity
- [X] T011 [P] Update no-EF-migrations coverage in `Portal.Tests/Settings/NoEfMigrationsTests.cs` for profile feature paths
- [X] T012 [P] Create profile test fixture/helpers in `Portal.Tests/UserProfiles/FB035_UserProfileTestData.cs`
- [X] T013 [P] Create controller security tests in general controller test file `Portal.Tests/UserProfiles/FB035_ProfileControllerTests.cs` for `[Authorize]` and `[ValidateAntiForgeryToken]` at POST
- [X] T014 Check `Portal/Views/Shared/_Navigation.cshtml`: existing `User settings -> Profile` indicates `/Profile/Main`, new sidebar/topbar entry is not required (files to change only if link is broken)

**Checkpoint: Foundation is ready, user stories can be implemented.

---

## Phase 3: User Story 1 - Open your profile (Priority: P1)

**Purpose**: The authorized user opens `User Settings -> Profile` and sees the completed or empty `Contact Information` form only for their account.

**Independent verification**: log in, open `/Profile/Main` via dropdown, check heading/form/current values; for a user without `UserProfile`, the form opens empty and without error.

### Tests / Verification for User History 1

- [X] T015 [P] [US1] Add service tests for loading existing profile and missing profile empty form to `Portal.Tests/UserProfiles/FB035_UserProfileServiceTests.cs`
- [X] T016 [P] [US1] Add UI test for navigation `User settings -> Profile`, heading `Profile`, ibox `Contact Information` and current values in `Portal.UiTests/FB-035-user-profile-settings.cs`

### Implementation of user history 1

- [X] T017 Implement load/build form methods in `Portal/Services/UserProfiles/UserProfileService.cs`
- [X] T018 [US1] Implement authorized GET `Main` action through current Identity user in ZZXPH1Z
- [X] T019 [US1] Implement Razor page shell with heading, breadcrumb, `Contact Information` ibox and form fields in `Portal/Views/Profile/Main.cshtml`
- [X] T020 [US1] Connect validation partial/client assets to existing MVC pattern in `Portal/Views/Profile/Main.cshtml`

**Checkpoint: User history 1 is functional and verifiable independently.

---

## Phase 4: User History 2 - Save contact information (Priority: P1)

**Purpose**: The user enters the first/last/business name and structured mailing/billing address, saves the profile and sees persistent values after reload.

**Independent verification**: change all fields, save, see success notification, reload page andCheck that values are stored for the current user; invalid values show inline errors without data loss.

### Tests / Verification for User History 2

- [X] T021 [P] [US2] Add service tests for valid save, create missing profile, `UpdatedUtc` on save, optional blank fields, max length validation, ZIP/ZIP+4 validation and owner scoping in `Portal.Tests/UserProfiles/FB035_UserProfileServiceTests.cs`
- [X] T022 [P] [US2] Add controller POST tests to return invalid `ModelState`, successful PRG, `TempData` notification and current-user scoping to `Portal.Tests/UserProfiles/FB035_ProfileControllerTests.cs`
- [X] T023 [P] [US2] Add UI tests for successful save/reload persistence, success notification and invalid ZIP with inline validation in `Portal.UiTests/FB-035-user-profile-settings.cs`

### Implementation of user history 2

- [X] T024 [US2] Implement `ProfileFormViewModel` annotations/custom validation in `Portal/Models/UserProfiles/UserProfileViewModels.cs`
- [X] T025 [US2] Implement `SaveAsync` with trim/null normalization, create-on-save, `UpdatedUtc` timestamp update, validation result and safe error result in ZZXPH2Z
- [X] T026 [US2] Implement POST `Main` action with `[ValidateAntiForgeryToken]`, `ModelState` processing, PRG and `TempData` notifications in `Portal/Controllers/ProfileController.cs`
- [X] T027 [US2] Complete the editable form markup, validation messages, antiforgery token and Font Awesome save button in `Portal/Views/Profile/Main.cshtml`
- [X] T028 [US2] Add PII-safe Serilog events for profile open/save/validation/db failures in `Portal/Controllers/ProfileController.cs` and `Portal/Services/UserProfiles/UserProfileService.cs`

Checkpoint: User Stories 1 and 2 work independently.

---

## Phase 5: User History 3 - Use billing address the same as mailing (Priority: P1)

**Purpose**: Checkbox `Billing address is the same as mailing address` removes re-entry and saves effective billing address equal to mailing when checkbox is enabled.

**Independent verification**: Fill in the mailing address, enable checkbox, save and reload; then turn off checkbox, save separate billing address and reload.

### Tests / Verification for User History 3

- [X] T029 [P] [US3] Add service tests for scripts: same-as-mailing enabled clears stored billing columns, effective billing equals mailing, and deactivated separate billing saved in `Portal.Tests/UserProfiles/FB035_UserProfileServiceTests.cs`
- [X] T030 [P] [US3] Add UI tests for checkbox toggle, disabling/hiding billing block and save separate billing after saving with checkbox off in `Portal.UiTests/FB-035-user-profile-settings.cs`

### Implementation of user history 3

- [X] T031 Implement same-as-mailing persistence semantics and effective billing mapping in ZZXPH0Z
- [X] T032 Implement checkbox-controlled billing block behavior in `Portal/Views/Profile/Main.cshtml` without new frontend framework
- [X] T033 [US3] Make sure that billing field validation only starts when applicable and `ModelState` maps to visible controls in `Portal/Models/UserProfiles/UserProfileViewModels.cs`

**Checkpoint: All P1 user stories are independently verifiable.

---

## Final Phase: Polish and Cross-cutting Concerns

**Appointment**: Final inspection, documentation and general safeguards.

- [X] T034 Update `specs/FB-035-user-profile-settings/quickstart.md` with actual commands/results of post-implementation checks
- [X] T035 Check `AGENTS.md` that SPECKIT plan reference indicates `specs/FB-035-user-profile-settings/plan.md`
- [X] T036 Check the absence of EF migrations directories for profile feature in `Portal/`, `Portal.Tests/`, `Database/` (do not change files)
- [X] T037 Check the absence of new env variables/secrets/connection strings for profile feature in `.env.example`, `Portal/.env.example`, `Util/.env.portal.example` (files to change only if unexpectedly added connection)
- [X] T038 Perform minimum `dotnet build Portal.sln` build or fix SSDT limitation and fallback build in `specs/FB-035-user-profile-settings/quickstart.md`
- [X] T039 Perform backend tests `dotnet test Portal.Tests/Portal.Tests.csproj --filter FB035` and record the result in `specs/FB-035-user-profile-settings/quickstart.md`
- [X] T040 Check the availability of `http://localhost:64921/Chats`; if the Portal is not running, pick up `docker compose -f Util/docker-compose.yml up --build -d` (team, files do not change)
- [X] T041 Perform UI tests `dotnet test Portal.UiTests/Portal.UiTests.csproj --settings Portal.UiTests/portal-ui.local.runsettings --filter FB035` and record the result in `specs/FB-035-user-profile-settings/quickstart.md`
- [X] T042 If the compose stack was raised only for UI tests, stop `docker compose -f Util/docker-compose.yml down` (team, files do not change)
- [X] T043 Verify that `Portal.UiTests/FB-035-user-profile-settings.cs` uses `Portal.UiTests/UiBrowserLauncher.cs` and does not contain direct `playwright.Chromium.LaunchAsync(...)`
- [X] T044 Check Database schema compare/sync plan against development/test target DB for `Database/dbo/Tables/UserProfile.sql` and record additive-only/no data-loss result in `specs/FB-035-user-profile-settings/quickstart.md`
- [X] T045 Perform manual UI verification for desktop/mobile, empty state, validation error state, no overlap, visible primary action,Keyboard access and desktop one-form completion without going to another page in `Portal/Views/Profile/Main.cshtml`
- [X] T046 Check observability: profile logs are diagnostic and do not contain raw names/business/address PII in `Portal/Services/UserProfiles/UserProfileService.cs` and `Portal/Controllers/ProfileController.cs`
- [X] T047 Check compliance with `docs/Portal-UI-Conventions.md`: standard notification stack used, no native alert/confirm, no page-width operation banners in `Portal/Views/Profile/Main.cshtml`

---

## Dependencies and implementation

- **Phase 1 Setup: no dependencies.
- **Phase 2 Foundational**: Depends on Setup and blocks all user stories.
- **US1 Open profile**: Depends on the Foundational; gives the first independently verifiable slice.
- **US2 Save Contact Information**: dependent on US1 form/load foundation; can be developed after US1 tests and view shell.
- **US3 Same As Mailing**: depends on US2 save flow; adds checkbox-specific persistence and UI behavior.
- **Final phase.**: After the selected amount of user stories.

## Examples of parallel execution

### Setup

- T003, T004, T005 and T006 can run in parallel because they create different files.

### Foundational

- T010, T011, T012 and T013 can be performed in parallel after the schema decisions of ZZXPH4ZZ/ZZXPH5ZZ. are known.

### US1

- T015 and T016 can be prepared in parallel before implementation; then T017, T018 and T019 integrate service/controller/view.Z

### US2

- T021, T022 and T023 can be prepared in parallel because they affect different test files; then ZZXPH3ZZ/ZZXPH4ZZ/ZZXPH5ZZ/ZZXPH6ZZ implement flow.

### US3

- T029 and T030 can be prepared in parallel; T031 and T032 can be performed in parallel if service and view ownership are neatly separated.

## Implementation strategy

### MVP first

1. Complete Phase 1.
2. Complete Phase 2.
3. Complete Phase 3/US1 and check the open-profile flow.
4. Continue to US2 and US3 because all requested user-visible behavior is P1.

### Incremental delivery

1. Database + EF mapping + DI + baseline tests.
2. US1: user can open profile and see current values.
3. US2: user can save validated contact information.
4. US3: same-as-mailing behavior is complete.
5. Final check: build, backend tests, UI tests, schema sync checks, observability and UI convention checks.

## Criteria for independent verification

- **US1**: Opening `/Profile/Main` current user shows a `Profile` page with `Contact Information`, current values if available and an empty create-on-save-ready form if no profile is available.
- **US2**: Valid contact values are saved after reload; invalid lengths/ZIP shows inline errors; save only works for current user.
- **US3**: same-as-mailing enabled makes effective billing equal to mailing and does not require repeated billing input; separate billing values are saved when checkbox is turned off.

## Notes

- Do not add EF migrations or Code First schema workflow.
- Do not add a new UI framework, icon pack, frontend build pipeline, external address verification provider, payment provider, or billing subsystem.
- Save the existing navigation `User Settings -> Profile` and do not add a new sidebar item.
- Use the `Database` project as the source of truth for `UserProfile` schema changes.
- Use shared Portal notification stack to save results; native browser alerts are prohibited.
- UI tests must run browsers via `Portal.UiTests/UiBrowserLauncher.cs`.
