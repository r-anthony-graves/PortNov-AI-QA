# Tasks: Onboarding tour

**Input data**: Design documents from `specs/FB-067-onboarding-tour/`  
**Preconditions**: `plan.md`, `spec.md`, `research.md`, `data-model.md`, `contracts/`, `quickstart.md`  
**Branch**: `FB-067-onboarding-tour`

**Tests**: mandatory because the feature changes Identity enrollment, EF/SQL state, authorization/antiforgery API and UI. Backend testsPlaywright UI tests are added to `Portal.UiTests/FB-067-onboarding-tour.cs` and use only `Portal.UiTests/UiBrowserLauncher.cs`.

**UI references**: the implementation must adapt `UILib/tour.html`, `UILib/buttons.html`, `UILib/form_basic.html` and `UILib/notifications.html` to the existing Portallayout. Owner-approved Bootstrap Tour plugin assets from `UILib` can be vendored-copy as static assets in `Portal/wwwroot/lib/bootstrapTour/`Do not copy the entire page and do not add a new frontend pipeline.

## Format: '[ID] [P?] [Story] Description'

- **[P]**: can be executed in parallel if the files are different and there is no dependency
- **[Story]**: `US1`, `US2`, `US3` for in-phase user stories only
- Each task specifies the exact path to the file or explicitly states that the task does not change files.

## Phase 1: Setup (Common Infrastructure)

**Appointment**: Prepare feature structure and local UI assets without changing behavior.

- [X] T001 Check the agreed UI/navigation solution and no unresolved clarification markers in `specs/FB-067-onboarding-tour/spec.md` and `specs/FB-067-onboarding-tour/plan.md`
- [X] T002 Check Bootstrap Tour reference and existing Portal layout/style connection points in `UILib/tour.html`, `Portal/Views/Shared/_Layout.cshtml`, `Portal/Views/Shared/_Navigation.cshtml` and `Portal/wwwroot/css/style.css`
- [X] T003 [P] Create directories for onboarding layer in `Portal/Models/Onboarding/`, `Portal/Services/Onboarding/` and `Portal.Tests/Onboarding/`
- [X] T004 Copy owner-approved local Bootstrap Tour CSS from `UILib/css/plugins/bootstrapTour/bootstrap-tour.min.css` to `Portal/wwwroot/lib/bootstrapTour/bootstrap-tour.min.css`
- [X] T005 Copy owner-approved local Bootstrap Tour JS from `UILib/js/plugins/bootstrapTour/bootstrap-tour.min.js` to `Portal/wwwroot/lib/bootstrapTour/bootstrap-tour.min.js`

---

## Phase 2: Foundational (Blocking Preconditions)

**Appointment**: Create a common tour state/content/API/runtime layer that blocks all user stories.

**Critical: You cannot start a user story work until this phase is complete.

- [X] T006 Create canonical tour/page/step constants and resource key map in `Portal/Services/Onboarding/OnboardingTourKeys.cs`
- [X] T007 [P] Create a request/response DTO for the tour API in `Portal/Services/Onboarding/OnboardingTourContracts.cs`
- [X] T008 [P] Create a marker class for localization in `Portal/OnboardingTourResources.cs`
- [X] T009 Add default English resource keys and button labels to `Portal/Resources/OnboardingTourResources.resx`
- [X] T010 Create an EF entity `OnboardingTourState` in `Portal/Models/Onboarding/OnboardingTourState.cs`
- [X] T011 Create an EF entity `OnboardingTourStepState` in `Portal/Models/Onboarding/OnboardingTourStepState.cs`
- [X] T012 Create a SQL table script for `dbo.OnboardingTourStates` in `Database/dbo/Tables/OnboardingTourStates.sql`
- [X] T013 [P] Create a SQL table script for `dbo.OnboardingTourStepStates` in `Database/dbo/Tables/OnboardingTourStepStates.sql`
- [X] T014 Add both onboarding table scripts to `Database/Database.sqlproj` via `<Build Include="dbo\Tables\...sql" />`
- [X] T015 Synchronize EF DbSets, relationships, max lengths, indexes and rowversion mapping in `Portal/Data/ApplicationDbContext.cs`
- [X] T016 Create an onboarding service interface in `Portal/Services/Onboarding/IOnboardingTourService.cs`
- [X] T017 Implement enrollment, eligibility, resource fail-closed, step shown, persisted completion and end-tour logic in ZZXPH0Z
- [X] T018 Register `IOnboardingTourService` with DI in `Portal/Program.cs`
- [X] T019 Create an authenticated controller for `GET /OnboardingTour/Page`, `POST /OnboardingTour/Steps/Shown` and `POST /OnboardingTour/End` in `Portal/Controllers/OnboardingTourController.cs`
- [X] T020 Create shared onboarding partial with page key, endpoints and antiforgery token in ZZXPH0Z
- [X] T021 Connect `_OnboardingTour.cshtml`, Bootstrap Tour CSS/JS and `portal-onboarding-tour.js` for authenticated layout in `Portal/Views/Shared/_Layout.cshtml`
- [X] T022 Implement scoped Bootstrap Tour adapter, custom template, AJAX antiforgery POSTs, missing-anchor deferral and stale-backdrop cleanup in `Portal/wwwroot/js/portal-onboarding-tour.js`
- [X] T023 Add Portal-specific tour CSS for button order, warning `End Tour`, responsive popover and background cleanup in `Portal/wwwroot/css/style.css`
- [X] T024 Add shared backend test helpers for onboarding state/users/resources to `Portal.Tests/Onboarding/FB067_OnboardingTourTestData.cs`
- [X] T025 Add backend resource fail-closed and no-raw-key tests in ZZXPH0Z
- [X] T026 Add backend schema/model alignment tests for onboarding tables and no EF migrations in `Portal.Tests/Onboarding/FB067_OnboardingTourSchemaTests.cs`
- [X] T027 Add safe serilog logging and non-blocking error handling checks in `Portal/Services/Onboarding/OnboardingTourService.cs` and `Portal/Controllers/OnboardingTourController.cs`
- [X] T028 Add backend controller security tests for unauthenticated access, missing/invalid antiforgery token, unknown tour/page/step keys and current-user owner scoping in `Portal.Tests/Onboarding/FB067_OnboardingTourControllerSecurityTests.cs`

**Checkpoint: foundation is ready; onboarding state/content/API/runtime exists, but page-specific anchors are not yet connected.

---

## Phase 3: User Story 1 - First landmark after login (Priority: P1)

**Purpose**: The new user after login sees the first tour step next to the sidebar item `Chat Templates` with the text `Configure your first chat template`.

**Independent verification**: create a new user, log into the authenticated Portal page and check popover at `Chat Templates`; `OK` hides step, `End Tour` disables all onboarding.

### Tests / Verification for User History 1

- [X] T029 [P] [US1] Add backend enrollment tests for password registration, external-login account creation and existing-user non-enrollment to `Portal.Tests/Onboarding/FB067_OnboardingEnrollmentTests.cs`
- [X] T030 [P] [US1] Add backend API/service tests for `portal-shell` eligibility, `StepShown` idempotency and `EndTour` suppression in `Portal.Tests/Onboarding/FB067_OnboardingTourStateTests.cs`
- [X] T031 [ZUS1] Add Playwright UI tests for first login/sidebar step, exact text, `OK`, `End Tour` and a revisit to `Portal.UiTests/FB-067-onboarding-tour.cs`

### Implementation of user history 1

- [X] T032 [US1] Implement `IOnboardingTourService` in password registration flow and enroll only after successful account creation in `Portal/Areas/Identity/Pages/Account/Register.cshtml.cs`
- [X] T033 [US1] Implement `IOnboardingTourService` in external-login new account flow and enroll only when creating a new Identity user in `Portal/Areas/Identity/Pages/Account/Login.cshtml.cs`
- [X] T034 [ZUS1] Add stable anchor `data-onboarding-tour-anchor="chat-templates-nav"` to sidebar link `Chat Templates` in `Portal/Views/Shared/_Navigation.cshtml`
- [X] T035 [US1] Install default onboarding page key `portal-shell` for authenticated layout in `Portal/Views/Shared/_OnboardingTour.cshtml`
- [X] T036 [ZUS1] Check that `portal-shell` step uses exact resource text `Configure your first chat template` in `Portal/Resources/OnboardingTourResources.resx`
- [X] T037 [US1] Add safe logging for enrollment, sidebar step shown and global end-tour events in ZZXPH0Z

**Checkpoint: US1 is functional and verifiable independently.

---

## Phase 4: User Story 2 - Template Creation Tips (Priority: P1)

**Purpose**: A new user on `/Chats` sees tour step on the available top action `New template` with `Create new chat template` text.

**Independent verification**: after first-login step, open `/Chats` for enrolled user and check popover at top `New template`; single-step page shows `OK` and `End Tour`, but not ZZXPH4ZZ/ZZXPH5ZZ.

### Tests / Verification for User History 2

- [X] T038 [P] [US2] Add backend tests for `chat-templates-index` eligibility, shown persistence and disabled `New template` deferral to `Portal.Tests/Onboarding/FB067_OnboardingTourStateTests.cs`
- [X] T039 [US2] Add Playwright UI tests for `/Chats` `New template` step, exact text, no ZZXPH2ZZ/ZZXPH3ZZ, no rerender after shown and disabled CTA deferral in `Portal.UiTests/FB-067-onboarding-tour.cs`

### Implementation of user history 2

- [X] T040 [ZUS2] Add active anchor `data-onboarding-tour-anchor="chat-template-new-template"` to available top action `New template` in `Portal/Views/Chats/Index.cshtml`
- [X] T041 [US2] Ensure that disabled `New template` control does not receive active onboarding anchor in `Portal/Views/Chats/Index.cshtml`
- [X] T042 [US2] Install page key `chat-templates-index` for `/Chats` via `ViewData` or shared partial data in `Portal/Views/Chats/Index.cshtml`
- [X] T043 [ZUS2] Check exact resource text `Create new chat template` for `new-template` step in `Portal/Resources/OnboardingTourResources.resx`
- [X] T044 [US2] Check that `portal-onboarding-tour.js` does not show ZZXPH1ZZ/ZZXPH2ZZ for single-step response in `Portal/wwwroot/js/portal-onboarding-tour.js`

**Checkpoint**: US1 and US2 operate independently and do not break the existing `/Chats` list/create flow.

---

## Phase 5: User Story 3 - Tips on Create page (Priority: P1)

**Purpose**: On `/Chats/Create`, a new user sees a multi-step tour for `Title`, ZZXPH2ZZ/Bot and `Opening message`, including a greeting example.

**Independent verification**: open `/Chats/Create` for eligible user and check the three steps in order `Title` -> `Bot initiator` -> `Opening message`; ZZXPH4ZZ/ZZXPH5ZZ, `OK` and orange `End Tour` have the required order.

### Tests / Verification for User History 3

- [X] T045 [P] [US3] Add backend tests for `chat-template-create` step ordering, missing resource fail-closed and completion after all steps shown in `Portal.Tests/Onboarding/FB067_OnboardingTourStateTests.cs`
- [X] T046 [US3] Add Playwright UI tests for `/Chats/Create` three steps, ZZXPH1ZZ/ZZXPH2ZZ, `OK` auto-next, final close, `End Tour`, button order/style and greeting example in `Portal.UiTests/FB-067-onboarding-tour.cs`Z
- [X] T047 [US3] Add Playwright UI tests for `/Chats/Create`: fill in `Title`, select `Dialog initiator`, fill in `Opening message`, passtour through ZZXPH4ZZ/ZZXPH5ZZ/ZZXPH6ZZ/save/create, then check that form values, validation state, active tab and save/create behavior have not changed in the course of the tour.`Portal.UiTests/FB-067-onboarding-tour.cs`ZZ
- [X] T048 [US3] Add Playwright UI tests for desktop/mobile no-overlap, keyboard reachability and duplicate background cleanup on back/forward navigation in `Portal.UiTests/FB-067-onboarding-tour.cs`

### Implementation of user history 3

- [X] T049 [ZUS3] Add stable anchor `data-onboarding-tour-anchor="chat-template-title"` near `Title` label/control in `Portal/Views/Chats/_Editor.cshtml`
- [X] T050 [ZUS3] Add stable anchor `data-onboarding-tour-anchor="chat-template-bot-initiator"` near `Dialog initiator` label/select in `Portal/Views/Chats/_Editor.cshtml`
- [X] T051 [ZUS3] Add stable anchor `data-onboarding-tour-anchor="chat-template-opening-message"` near `Opening message` label/textarea in `Portal/Views/Chats/_Editor.cshtml`
- [X] T052 [ZUS3] Install page key `chat-template-create` only to create flow in `Portal/Views/Chats/Create.cshtml` or `Portal/Views/Chats/_Editor.cshtml`
- [X] T053 [US3] Add/check `Title`, `Bot initiator`, `Opening message` resource title/content keys and required greeting example `Hi, thanks for reaching out. I will ask a few quick questions to help us get started.` in `Portal/Resources/OnboardingTourResources.resx`
- [X] T054 [US3] Multi-step `OK` auto-next, last-step close and ZZXPH1ZZ/ZZXPH2ZZ navigation behavior

Checkpoint: All three user stories work independently and together cover a full onboarding tour.

---

## Final Phase: Polish and Cross-cutting Concerns

**Appointment**: Final check, result documentation and closeout backlog item.

- [X] T055 Update `specs/FB-067-onboarding-tour/quickstart.md` with actual build/test/schema/UI commands, dates and results
- [X] T056 App-only build `dotnet build Portal/Portal.csproj --no-restore`; fix the result in `specs/FB-067-onboarding-tour/quickstart.md`
- [X] T057 Perform backend tests `dotnet test Portal.Tests/Portal.Tests.csproj --filter "FullyQualifiedName~OnboardingTour"|FullyQualifiedName~FB067"; result recorded in "specs/ZZXPH0ZZ/quickstart.md"
- [X] T058 Perform DB/full-solution validation via Visual Studio MSBuild with SSDT `MSBuild.exe Portal.sln /restore:false`; do not use `dotnet build Portal.sln` as full-solution DB check; fix the result in `specs/FB-067-onboarding-tour/quickstart.md`
- [X] T059 Check readiness `Invoke-WebRequest http://localhost:64921/Chats -UseBasicParsing`; if the Portal is not running, pick up `docker compose -f Util/docker-compose.yml up --build -d` and fix it in `specs/FB-067-onboarding-tour/quickstart.md`
- [X] T060 Run UI tests `dotnet test Portal.UiTests/Portal.UiTests.csproj --settings Portal.UiTests/portal-ui.local.runsettings --filter "FullyQualifiedName~FB 067"|FullyQualifiedName~OnboardingTour"; result recorded in "specs/ZZXPH0ZZ/quickstart.md"
- [X] T061 If the compose stack was raised only for UI tests, stop it with the command `docker compose -f Util/docker-compose.yml down`; the result is fixed in `specs/FB-067-onboarding-tour/quickstart.md`
- [X] T062 Perform source scan `rg "InlineHelpItems"|SeedInlineHelpItems|IInlineHelpCatalogService|InlineHelpCatalogService" Portal Database Portal.Tests Portal.UiTests" and confirm that DB-backed inline help is not restored; the result is recorded in "Zspecs/ZZXPH0ZZ/quickstart.md"
- [X] T063 Perform source scan `rg "playwright\\.Chromium\\.LaunchAsync" Portal.UiTests` and confirm that feature-specific tests are using `Portal.UiTests/UiBrowserLauncher.cs`; fix the result in `specs/FB-067-onboarding-tour/quickstart.md`
- [X] T064 Check the absence of new secrets, connection strings, tokens and excess PII in `Portal/Services/Onboarding/OnboardingTourService.cs`, `Portal/Controllers/OnboardingTourController.cs`, `Portal/Resources/OnboardingTourResources.resx` and `Portal/wwwroot/js/portal-onboarding-tour.js`
- [X] T065 Check UI manually on desktop/mobile, empty state, disabled `New template`, keyboard access, no overlap, no clipped buttons and no stale background in `Portal/Views/Shared/_Navigation.cshtml`, `Portal/Views/Chats/Index.cshtml`, `Portal/Views/Chats/_Editor.cshtml` and `Portal/wwwroot/css/style.css`Z
- [X] T066 Check compliance with `docs/Portal-UI-Conventions.md` and adaptation of `UILib/tour.html`, `UILib/buttons.html`, `UILib/form_basic.html`, `UILib/notifications.html` without demo dependencies in `Portal/Views/Shared/_Layout.cshtml` and `Portal/wwwroot/`
- [X] T067 Check Database schema compare/sync plan against remote target DB: only onboarding tables/indexes/FKs are added and no SQL users/logins/server principals/role memberships are included; the result is recorded in `specs/FB-067-onboarding-tour/quickstart.md`
- [X] T068 Verify that `.env.example` does not require changes because feature does not add external integrations/secrets; the result is recorded in `specs/FB-067-onboarding-tour/quickstart.md`
- [X] T069 After successful checks, update only the item `FB-067` with `[ ]` on `[x]` in `docs/Feature-Backlog.md`; if the blocker remains, leave the item open and describe the blocker in `specs/FB-067-onboarding-tour/quickstart.md`
- [X] T070 Check `git diff --stat` and make sure the changes are only for FB-067 files, planned Portal/Database/test files and `docs/Feature-Backlog.md`

---

## Dependencies and implementation

Phase 1 has no dependencies. Phase 2 depends on Phase 1 and blocks every user story because it creates state, resources, API and JS runtime. All three user stories are P1, but recommended order is US1 -> US2 -> US3 because it mirrors the onboarding journey and reduces UI test setup friction. Final phase depends on the selected implemented user story scope.

Story dependency graph:

```text
Setup -> Foundational -> US1 -> US2 -> US3 -> Final
                    \-> US2 can be tested with seeded enrollment after Foundation
                    \-> US3 can be tested with seeded enrollment after Foundation
```

## Parallel execution examples

After Phase 1, these foundational tasks can run in parallel: T007 DTOs, T008 marker class, T010 state entity, T011 step entity, T013 step SQL table, T025 resource tests, T026 schema tests and T028 controller security tests.

For US1, T029 and T030 can run in parallel before T031, while T032/T033 Identity enrollment can be done separately from T034 navigation anchor.

For US2, T038 backend tests and T039 UI tests can be drafted in parallel with T040/T041 view anchor work.

For US3, T045 backend tests can run in parallel with T046/T047/T048 UI test drafting, while T049/T050/T051 anchors can be added independently in the same Razor partial if coordinated carefully.

## Implementation strategy

### MVP first

1. Complete Phase 1.
2. Complete Phase 2.
3. Implement US1 and run its backend/UI checks.
4. Stop and verify a newly created user sees `Configure your first chat template`.

### Incremental delivery

1. Add US2 and verify `/Chats` single-step behavior.
2. Add US3 and verify `/Chats/Create` multi-step behavior.
3. Run final backend, UI, DB, source-scan and closeout checks.

## Notes

- Do not add EF migrations or code first schema workflow.
- Do not use DB-backed storage for tour content; only per-user state/progress goes to SQL.
- Do not add SQL Server users/logins/server principals/role memberships to `Database.sqlproj`, DACPAC or schema sync.
- Do not add a new UI framework, icon pack or frontend build pipeline.
- Owner-approved Bootstrap Tour plugin assets from `UILib` may be copied only as static assets into `Portal/wwwroot/lib/bootstrapTour/`; do not copy demo pages or use a package manager.
- Do not mark step shown until Bootstrap Tour popover is successfully rendered.
- Missing/hidden/disabled anchors defer steps and must not create `OnboardingTourStepState` rows.
- Backlog feature `FB-067` is considered complete only after successful checks and `docs/Feature-Backlog.md` closeout.
