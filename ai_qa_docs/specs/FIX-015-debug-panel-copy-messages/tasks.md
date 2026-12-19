# Tasks: Debug Panel copy all messages

**Input data**: Design documents from `specs/FIX-015-debug-panel-copy-messages/`  
**Preconditions**: plan.md, spec.md, research.md, data-model.md, contracts/debug-panel-copy-contract.md, quickstart.md

**Tests**: Fix changes shared UI behavior. Pre-fix and post-fix UI trace via `Portal.UiTests` are mandatory.

## Phase 1: Setup

**Appointment**: confirm the context of `FIX-015` and prepare the implementation without changing the production behavior.

- [X] T001 Check that the current git branch `FIX-015-debug-panel-copy-messages` and the `FIX-015` record in `docs/Bug-Backlog.md` match; file changes are not required
- [X] T002 Verify that `specs/FIX-015-debug-panel-copy-messages/spec.md` contains a consistent UI solution; file changes are not required
- [X] T003 Check UI reference pages `UILib/clipboard.html` and `UILib/buttons.html`; file changes are not required

---

## Phase 2: Foundational

**Appointment**: Create a mandatory pre-fix trace prior to production code changes.

**CRITICAL**: production files in `Portal/` must not be changed before T005 records pre-fix evidence.

- [X] T004 Add feature-specific pre-fix UI test scaffold to `Portal.UiTests/FIX-015-debug-panel-copy-messages.cs` with browser launch only via `Portal.UiTests/UiBrowserLauncher.cs`
- [X] T005 Run pre-fix UI run `dotnet test Portal.UiTests/Portal.UiTests.csproj --settings Portal.UiTests/portal-ui.local.runsettings --filter FullyQualifiedName~FIX_015_debug_panel_copy_messages` and write fail/diagnostic result in `specs/FIX-015-debug-panel-copy-messages/quickstart.md`
- [X] T006 Check no direct `playwright.Chromium.LaunchAsync(...)` calls in `Portal.UiTests/FIX-015-debug-panel-copy-messages.cs`; file changes are not required

**Checkpoint**: Pre-fix trace saved, production code can be changed.

---

## Phase 3: User Story 1 - Footer entry point renamed (Priority: P1)

**Purpose**: footer toggle shows `Debug Panel` and no longer shows `Service debug`.

**Independent verification**: UI test asserts visible toggle text and absence of legacy label.

- [X] T007 [US1] Update `Portal/Views/Shared/Components/ServiceDebugPanel/Default.cshtml` toggle label from `Service debug` to `Debug Panel`
- [X] T008 [US1] Add UI assertion in `Portal.UiTests/FIX-015-debug-panel-copy-messages.cs` for toggle label and legacy label absence

**Checkpoint**: footer entry label verified independently.

---

## Phase 4: User Story 2 - Copy all visible runtime messages (Priority: P1)

**Purpose**: authorized debug user copies all rendered debug messages to clipboard.

**Independent verification**: UI test stubs `navigator.clipboard.writeText`, opens panel, clicks copy button and verifies copied text.

- [X] T009 [US2] Add `Copy all messages to clipboard` button with `fa-copy` and stable `data-testid` to `Portal/Views/Shared/Components/ServiceDebugPanel/Default.cshtml`
- [X] T010 [US2] Add copy formatter, clipboard API/fallback and notification handling in `Portal/wwwroot/js/script.js`
- [X] T011 [US2] Ensure live appended messages update copy button enabled state in `Portal/wwwroot/js/script.js`
- [X] T012 [US2] Add or adjust compact responsive heading/button CSS in `Portal/wwwroot/css/style.css`
- [X] T013 [US2] Add UI assertions for copy button icon/text, copied content, and mobile no-overflow in `Portal.UiTests/FIX-015-debug-panel-copy-messages.cs`

**Checkpoint**: copy flow verified by UI test.

---

## Final Phase: Polish & Cross-Cutting Concerns

- [X] T014 Run `dotnet build Portal/Portal.csproj` and record the result in `specs/FIX-015-debug-panel-copy-messages/quickstart.md`
- [X] T015 Check readiness `http://localhost:64921/Chats`; if Portal is not running, raise stack `docker compose -f Util/docker-compose.yml up --build -d`
- [X] T016 Run post-fix UI regression `dotnet test Portal.UiTests/Portal.UiTests.csproj --settings Portal.UiTests/portal-ui.local.runsettings --filter FullyQualifiedName~FIX_015_debug_panel_copy_messages` and write pass/diagnostics to `specs/FIX-015-debug-panel-copy-messages/quickstart.md`Z
- [X] T017 If compose stack was run only for UI tests, stop it `docker compose -f Util/docker-compose.yml down`; file changes are not required
- [X] T018 Check observability/security: copy reads already-rendered sanitized messages only, no server call, no DB persistence, no new config variables; record the result in quickstart
- [X] T019 Check no schema/config impact: no changes under `Database/`, no changes to `Portal/Data/ApplicationDbContext.cs`, no new `.env.example` variables; record the result in quickstart
- [X] T020 Check that `Portal.UiTests/FIX-015-debug-panel-copy-messages.cs` uses `UiBrowserLauncher` and has no direct `playwright.Chromium.LaunchAsync(...)`; file changes only if violation found
- [X] T021 Update `docs/Bug-Backlog.md` for `FIX-015` only after pre/post UI trace, build, observability and no-schema checks are complete; leave open with blocker if any gate fails
- [X] T022 Stage only `FIX-015` files and create final commit `fix(FIX-015): debug-panel-copy-messages`; record commit hash or blocker in `quickstart.md`

## Dependencies and implementation

- **Phase 1 Setup: no dependencies.
- **Phase 2 Foundational**: dependent on Phase 1; T005 blocks production code tasks.
- **US1**: depends on Phase 2.
- **US2**: depends on Phase 2 and integrates with the same shared component.
- **Final Phase**: depends on US1-US2.

## Independent Test Criteria

- **US1**: footer label is `Debug Panel`; `Service debug` absent.
- **US2**: copy button exists, clipboard receives all rendered messages, mobile layout has no horizontal overflow.

## Notes

- Do not add new endpoint, EF migrations, Database changes or frontend package.
- Do not change access gating or storage behavior of `FB-038`.
- Do not close `FIX-015` in `docs/Bug-Backlog.md` until stored pre/post UI trace, build/security/no-schema checks and final commit.
