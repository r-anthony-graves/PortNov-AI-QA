# Usage limits and event template editor polish

**Input data**: `spec.md`, `plan.md`  
**Preconditions**: dedicated branch `FIX-078-usage-template-editor-polish`

## Phase 1: Setup

- [x] T001 Check out `docs/Bug-Backlog.md`, `docs/Feature-Backlog.md` and Spec Kit templates.
- [x] T002 Create dedicated branch `FIX-078-usage-template-editor-polish` before changing files.
- [x] T003 Add Bug Backlog entry `FIX-078`.
- [x] T004 Create `specs/FIX-078-usage-template-editor-polish/spec.md`, `plan.md`, `tasks.md`, `quickstart.md`.

## Phase 2: Pre-Fix Evidence

- [x] T005 Add `Portal.UiTests/FIX-078-usage-template-editor-polish.cs` with diagnostics for Usage unlimited display, removed Notification column, Events WYSIWYG editor and confirmation-code style.
- [x] T006 Check readiness `http://localhost:64921/Chats`; if not running, start compose per `AGENTS.md`.
- [x] T007 Run pre-fix UI test filter `FullyQualifiedName~FIX_078_usage_template_editor_polish` and record expected failing/diagnostic result in `quickstart.md`.

## Phase 3: Implementation

- [x] T008 Update `Portal/Services/Usage/UsageLimitOverviewService.cs` and `Portal/Models/Usage/UsageLimitViewModels.cs` so unlimited sentinel displays as `Unlimited` and is not threshold/progress eligible.
- [x] T009 Update `Portal/Views/Usage/Index.cshtml` to remove the Limits table `Notification` column and use formatted quantity properties.
- [x] T010 Update `Portal/Views/Chats/_EventsTab.cshtml`, `_EditorScripts.cshtml` and `_EditorTabs.cshtml` to reuse Summernote HTML editor behavior for event email body templates.
- [x] T011 Update `Portal/Services/EmailTemplates/BrandedEmailTemplates.cs` so fallback values are centered, bold and 18px.

## Phase 4: Tests

- [x] T012 Add focused backend coverage in `Portal.Tests/Usage/UsageLimitOverviewServiceTests.cs` for unlimited usage formatting/eligibility.
- [x] T013 Add focused backend coverage in `Portal.Tests/EventNotifications/FB012_EventRecipientConfirmationTests.cs` or `Portal.Tests/EmailTemplates/BrandedEmailTemplatesTests.cs` for confirmation-code fallback styling.
- [x] T014 Run focused backend tests: `dotnet test Portal.Tests/Portal.Tests.csproj --filter "UsageLimitOverviewServiceTests|FB012_EventRecipientConfirmationTests|BrandedEmailTemplatesTests"`.
- [x] T015 Run post-fix UI test: `dotnet test Portal.UiTests/Portal.UiTests.csproj --settings Portal.UiTests/portal-ui.local.runsettings --filter FullyQualifiedName~FIX_078_usage_template_editor_polish`.
- [x] T016 Run app build: `dotnet build Portal/Portal.csproj --no-restore -v minimal`.
- [x] T017 Check no direct Playwright browser launch outside `UiBrowserLauncher.cs`, no Database files changed, no `.env.example` change needed.

## Phase 5: Closeout

- [x] T018 Record all final commands/results in `quickstart.md`.
- [x] T019 Update `docs/Bug-Backlog.md` item `FIX-078` to closed only after checks pass or record blocker.
- [x] T020 Stage only `FIX-078` files and commit `fix(FIX-078): usage-template-editor-polish`; record commit hash in the final report.
