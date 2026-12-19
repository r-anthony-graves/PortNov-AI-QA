# Tasks: FIX-089 Quick Setup template name

**Input data**: `specs/FIX-089-quick-setup-template-name/spec.md`, `plan.md`  
**Preconditions**: dedicated branch `FIX-089-quick-setup-template-name`

## Phase 1: Setup

- [x] T001 Create a dedicated branch `FIX-089-quick-setup-template-name` before changing the Bug Backlog/spec/tests/production- code.
- [x] T002 Add a `FIX-089` entry to `docs/Bug-Backlog.md`.
- [x] T003 Create `specs/FIX-089-quick-setup-template-name/spec.md`, `plan.md`, `tasks.md`, `quickstart.md`.
- [x] T004 Check UI references `docs/Portal-UI-Conventions.md`, `UILib/buttons.html`, `UILib/chat_view.html`, `UILib/form_basic.html`.

## Phase 2: Pre-Fix Trace

- [x] T005 Add `Portal.UiTests/FIX-089-quick-setup-template-name.cs` via `UiBrowserLauncher`.
- [x] T006 Perform pre-fix UI run via `docker compose -f Util/docker-compose.yml up --build -d` if needed and record fail/diagnostic in `quickstart.md`.

## Phase 3: Implementation

- [x] T007 Update `Portal/Views/QuickSetup/Index.cshtml` template buttons to `btn btn-outline btn-success`.
- [x] T008 Update scoped Quick Setup CSS in ZZXPH0Z so template buttons are phrase-width and wrap across rows.
- [x] T009 `Portal/wwwroot/js/quick-setup.js` to track selected-template chat title input state, placeholder and pending template button disabling.
- [x] T010 `Portal/Models/QuickSetup/QuickSetupViewModels.cs` with response contract needed for chat title input state.
- [x] T011 `Portal/Services/QuickSetup/QuickSetupAgentOrchestrator.cs` selected-template flow to ask for chat title, validate it, then continue to calendar/confirmation.
- [x] T012 Update backend selected-template tests in `Portal.Tests/QuickSetup/FB071_SelectedTemplateFlowTests.cs`

## Phase 4: Verification

- [x] T013 Perform focused backend tests for Quick Setup selected template behavior.
- [x] T014 Perform `dotnet build Portal/Portal.csproj --no-restore`.
- [x] T015 Perform post-fix UI test `FullyQualifiedName~FIX_089_quick_setup_template_name` and record pass in `quickstart.md`.
- [x] T016 Check browser-launch contract: no direct `Chromium.LaunchAsync` outside `UiBrowserLauncher`.
- [x] T017 Check no-schema/no-env changes and `git diff --check`.
- [x] T018 `docs/Bug-Backlog.md` `FIX-089` to `[x]` with final evidence after checks.
- [x] T019 Stage only FIX-089 files and create final commit `fix(FIX-089): quick setup template name`.
