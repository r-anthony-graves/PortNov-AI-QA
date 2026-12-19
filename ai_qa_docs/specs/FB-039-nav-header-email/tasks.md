# Tasks: Email of the current user in nav-header

**Input data**: Design documents from `specs/FB-039-nav-header-email/`  
**Preconditions**: [plan.md](plan.md), [spec.md](spec.md), [research.md](research.md), [data-model.md](data-model.md), [contracts/nav-header-email-contract.md](contracts/nav-header-email-contract.md), [quickstart.md](quickstart.md)

**Tests**: UI-only change shared navigation shell requires feature-specific Playwright regression in `Portal.UiTests/FB-039-nav-header-email.cs` via `UiBrowserLauncher`; backend tests are not required if implementation remains in Razor/Identity context without helper/service.

## Phase 1: Setup

**Appointment**: confirm the active context of the feature and the UI/navigation contract before changing the production code.

- [x] T001 Verify that `.specify/feature.json` points to `specs/FB-039-nav-header-email` and the current branch is called `FB-039-nav-header-email`; the task does not change files
- [x] T002 Verify that `specs/FB-039-nav-header-email/spec.md` and `specs/FB-039-nav-header-email/plan.md` fix `UILib/layouts.html`, `UILib/profile.html`, `UILib/profile_2.html` as reference for existing `nav-header`; task does not change files
- [x] T003 Check current placeholder `Username`, dropdown routes and logout POST form in `Portal/Views/Shared/_Navigation.cshtml`; task does not change files

---

## Phase 2: Foundational

**Appointment**: Prepare a verifiable framework that blocks the main story.

**Critical*: You cannot start production change until the feature-specific UI test contract is fixed.

- [x] T004 Create `Portal.UiTests/FB-039-nav-header-email.cs` with test class for feature `FB039`, login flow through ZZXPH2ZZ/ZZXPH3ZZ and browser launch only through `Portal.UiTests/UiBrowserLauncher.cs`
- [x] T005 Add to `Portal.UiTests/FB-039-nav-header-email.cs` assertions for `.nav-header .profile-element .font-bold`: displays `PORTAL_UI_EMAIL` and does not display literal `Username`
- [x] T006 Add to `Portal.UiTests/FB-039-nav-header-email.cs` assertions for dropdown contract: `User settings` opens, `/Profile/Main`, `/Billing/Plans` and logout POST form remain visible
- [x] T007 Add `Portal.UiTests/FB-039-nav-header-email.cs` desktop/mobile checks for no horizontal overflow or text overlap in sidebar profile header
- [x] T008 Verify that `Portal.UiTests/FB-039-nav-header-email.cs` does not contain direct `playwright.Chromium.LaunchAsync(...)` calls; the task does not change files

**Checkpoint: UI regression describes the expected behavior and is ready to identify the old placeholder.

---

## Phase 3: User Story 1 - Visible current account email (Priority: P1)

**Purpose**: The authorized user sees the current account email in the sidebar `nav-header` instead of the placeholder `Username`, and the existing dropdown continues to work.

**Independent verification**: run `dotnet test Portal.UiTests/Portal.UiTests.csproj --settings Portal.UiTests/portal-ui.local.runsettings --filter FB039`; the test must pass and confirm rendered email, no `Username`, dropdown actions and responsive checks.

### Tests / Verification for User History 1

- [x] T009 [ZUS1] Run the UI test `dotnet test Portal.UiTests/Portal.UiTests.csproj --settings Portal.UiTests/portal-ui.local.runsettings --filter FB039` before changing `Portal/Views/Shared/_Navigation.cshtml` and fix the expected fail/diagnostic in `specs/FB-039-nav-header-email/quickstart.md`

### Implementation of user history 1

- [x] T010 [ZUS1] Update `Portal/Views/Shared/_Navigation.cshtml` by replacing the literal `Username` with the current ASP.NET Core Identity user email with fallback to authenticated identity name and no dependency on `UserProfile`
- [x] T011 [US1] Preserve the existing structure of `Portal/Views/Shared/_Navigation.cshtml`: brand/logo, `User settings`, `/Profile/Main`, `/Billing/Plans` and logout POST form
- [x] T012 [US1] Verify that `Portal/Views/Shared/_Navigation.cshtml` does not add new runtime logs, env/config reads, Database/EF dependencies or user-supplied route/query/form data to select email; task does not change files
- [x] T013 [ZUS1] Check the fallback path in `Portal/Views/Shared/_Navigation.cshtml`: if the current user's email is not available, authenticated is used.identity name, literal `Username` is not used; if helper/service is added, add focused coverage to `Portal.Tests/Auth/FB039_NavHeaderEmailTests.cs`

**Checkpoint: US1 is functional and verifiable independently.

---

## Final Phase: Polish and Cross-cutting Concerns

**Appointment**: Final check and closeout backlog feature.

- [x] T014 Perform the minimum build of `dotnet build Portal/Portal.csproj --no-restore -v minimal` and record the result in `specs/FB-039-nav-header-email/quickstart.md`
- [x] T015 Check the availability of `http://localhost:64921/Chats`; if the Portal is not running, raise `docker compose -f Util/docker-compose.yml up --build -d`, wait for `/Chats`, then record the result of readiness in `specs/FB-039-nav-header-email/quickstart.md`
- [x] T016 Run `dotnet test Portal.UiTests/Portal.UiTests.csproj --settings Portal.UiTests/portal-ui.local.runsettings --filter FB039` after fixing and write pass/fail to `specs/FB-039-nav-header-email/quickstart.md`
- [x] T017 If the compose stack was raised in T015 only for FB-039 UI tests, stop it by `docker compose -f Util/docker-compose.yml down` command and record the cleanup result in `specs/FB-039-nav-header-email/quickstart.md`
- [x] T018 [P] Check UI conformance: `Portal/Views/Shared/_Navigation.cshtml` adapts agreed `UILib/layouts.html`, `UILib/profile.html`, `UILib/profile_2.html` pattern and does not add demo dependencies or frontend pipeline; the task does not change files
- [x] T019 [P] Check no-schema/no-config impact: `Database/`, `Portal/Data/ApplicationDbContext.cs`, `.env.example`, `Portal/.env.example`, `Util/.env.portal.example` have not changed for FB-039; the task does not change files
- [x] T020 Perform manual UI check desktop/mobile, keyboard access for dropdown trigger, absence of overlap, and fix that empty/error states are not applicable to static nav-header label, in `specs/FB-039-nav-header-email/quickstart.md`
- [x] T021 After successful checks, update exactly item `FB-039` to `docs/Feature-Backlog.md` from `[ ]` to `[x]`; if checks are blocked, leave item open and write blocker to `specs/FB-039-nav-header-email/quickstart.md`

---

## Dependencies and implementation

- **Setup (Phase 1)**: no dependencies.
- **Foundational (Phase 2)**: Depends on Setup and blocks production change.
- **US1 (Phase 3)**: depends on Foundational; `T009` must run to `T010`.
- **Final phase.**: after US1; `T021` is performed only after successful `T014`-`T020` or with explicit blocker.

## Parallel execution examples

- `T004`-`T008` are run sequentially because they form a single feature-specific UI test file.
- Once `T010`-`T013` is implemented, `T018` and `T019` can be executed in parallel while the UI runtime is being prepared.ZZXPH4ZZ/ZZXPH5ZZ; tasks `T014`, `T017` and `T020` are written in `quickstart.md` and executed sequentially.

## Implementation strategy

### MVP first

1. Complete Setup.
2. Add UI regression for `FB039`.
3. Perform the expected failed run.
4. Update `_Navigation.cshtml`.
5. Do build and pass UI run.
6. Close `FB-039` in Feature Backlog.

### Incremental delivery

This feature contains one P1 story. Delivery is considered complete only when US1 has passed focused UI regression, build, no-schema/no-config checks and Feature Backlog closeout.

## Notes

- Do not add EF migrations or Code First schema workflow.
- Do not add a new UI framework, icon pack or frontend build pipeline.
- Do not change profile page, billing page, logout flow, topbar or sidebar menu structure.
- Do not add user runtime logging email.
- UI-test credentials are taken from existing `PORTAL_UI_EMAIL` and `PORTAL_UI_PASSWORD`.
