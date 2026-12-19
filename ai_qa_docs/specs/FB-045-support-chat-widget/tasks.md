# Tasks: Technical support chat

**Input data**: Design documents from `specs/FB-045-support-chat-widget/`  
**Preconditions**: `plan.md`, `spec.md`, `research.md`, `data-model.md`, `contracts/support-chat-contract.md`, `quickstart.md`

**Tests**: The feature adds authenticated POST endpoint with validation/authorization/logging and global UI overlay, so tasks include backend tests in `Portal.Tests/SupportChat/FB045_SupportChatControllerTests.cs` and Playwright UI tests in `Portal.UiTests/FB-045-support-chat-widget.cs` via `UiBrowserLauncher`.

## Format: '[ID] [P?] [Story] Description'

- **[P]**: can be executed in parallel if the files are different and there is no dependency
- **[Story]**: user story (`US1`, `US2`, `US3`)
- All tasks below have an exact file path or an explicitly specified verification path.

## Phase 1: Setup

**Appointment**: Confirm context, anchors and agreed UI contract prior to production changes.

- [X] T001 Verify that `.specify/feature.json` points to `specs/FB-045-support-chat-widget` and the current branch is called `FB-045-support-chat-widget`; the task does not change files
- [X] T002 Check that `specs/FB-045-support-chat-widget/spec.md` and `specs/FB-045-support-chat-widget/plan.md` fix `UILib/chat_view.html` and lower-left floating placement; the task does not change files
- [X] T003 Check existing small-chat selectors and right-corner styles in `Portal/wwwroot/css/style.css` so that the new implementation uses namespace `support-chat-*` without changing demo selectors
- [X] T004 Check the existing small-chat toggle/slimScroll and Portal notification APIs in `Portal/wwwroot/js/script.js` so that the new logic does not break ZZXPH1ZZ/ZZXPH2ZZZ
- [X] T005 [P] Check shared layout insertion point after ZZXPH0ZZ/ZZXPH1ZZ in `Portal/Views/Shared/_Layout.cshtml` so that widget renders only in authorized layout context

---

## Phase 2: Foundational

**Appointment**: Prepare blocking model/controller/test contracts for all user stories.

**Critical: You cannot start a user story work until this phase is complete.

- [X] T006 [P] Create request/response view models `SupportChatMessageFormViewModel` and `SupportChatMessageResponseViewModel` in `Portal/Models/SupportChat/SupportChatMessageFormViewModel.cs` and `Portal/Models/SupportChat/SupportChatMessageResponseViewModel.cs`
- [X] T007 [P] Create an initial controller test file with reflection checks for `[Authorize]` and `[ValidateAntiForgeryToken]` in `Portal.Tests/SupportChat/FB045_SupportChatControllerTests.cs`
- [X] T008 Create skeleton `SupportChatController` with `[Authorize]`, `[Route("SupportChat")]` and POST action `Message` in `Portal/Controllers/SupportChatController.cs`
- [X] T009 Add Serilog-safe logging plan anchors for accepted/rejected/error outcomes in `Portal/Controllers/SupportChatController.cs` without logging raw message text
- [X] T010 Prepare shared partial skeleton `_SupportChatWidget.cshtml` with hidden antiforgery token and stable `data-testid` selectors in `Portal/Views/Shared/_SupportChatWidget.cshtml`
- [X] T011 Connect `_SupportChatWidget` to `Portal/Views/Shared/_Layout.cshtml` without changing `_Navigation.cshtml`, `_TopNavbar.cshtml` or route `{controller=Home}/{action=Main}/{id?}`

**Checkpoint: Foundation is ready, user stories can be implemented and verified.

---

## Phase 3: User History 1 - Sending a Support Message (Priority: P1)

**Purpose**: The authorized user opens support-widget, sends a valid message, and sees one response from `Message received`.

**Independent verification**: Open any authorized Portal page, open widget, send `Need help`, see one user message item and one support message item with the exact text of `Message received`.

### Tests / Verification for User History 1

- [X] T012 [P] [US1] Add controller tests for valid message, whitespace trimming, empty validation, too-long validation and exact JSON `Message received` in `Portal.Tests/SupportChat/FB045_SupportChatControllerTests.cs`
- [X] T013 [P] [US1] Create Playwright test class `FB_045_support_chat_widget` with login helper and browser launch through `UiBrowserLauncher` in `Portal.UiTests/FB-045-support-chat-widget.cs`
- [X] T014 [US1] Add UI test for valid submit flow: open launcher, fill message, click Send, assert one user message and support reply `Message received` in `Portal.UiTests/FB-045-support-chat-widget.cs`
- [X] T015 [US1] Add UI test assertions for empty and > 1000 character inline validation without creating message items in `Portal.UiTests/FB-045-support-chat-widget.cs`
- [X] T016 [US1] Add UI test assertions that anonymous/login/register/forgot-password pages do not render `[data-testid="fb045-support-chat-launcher"]` in `Portal.UiTests/FB-045-support-chat-widget.cs`
- [X] T017 [US1] Add UI timing assertion that valid submit renders support reply `Message received` within 1 second in `Portal.UiTests/FB-045-support-chat-widget.cs`

### Implementation of user history 1

- [X] T018 Implement server-side trim/validation and `BadRequest` validation JSON in `Portal/Controllers/SupportChatController.cs`
- [X] T019 [ZUS1] Implement success response with exact `Message received` in `Portal/Controllers/SupportChatController.cs`
- [X] T020 [US1] Widget markup with launcher, panel, message list, input, send button, hidden antiforgery token and inline error region in ZZXPH0Z
- [X] T021 [US1] AJAX submit, client-side trim/length validation, single-submit duplicate guard and safe text rendering in `Portal/wwwroot/js/script.js`
- [X] T022 [US1] Add basic `support-chat-*` styles for panel, launcher, messages, validation and sending/failed states in `Portal/wwwroot/css/style.css`
- [X] T023 [US1] Check sanitized logging: accepted/rejected/error logs include metadata only and never raw message text in `Portal/Controllers/SupportChatController.cs` and `Portal.Tests/SupportChat/FB045_SupportChatControllerTests.cs`

**Checkpoint: US1 is functional and verifiable independently.

---

## Phase 4: User Story 2 - Unobtrusive floating component (Priority: P1)

**Purpose**: support-widget remains fixed in the lower left corner, does not shift layout or overlap critical UI on desktop/mobile.

**Independent verification**: collapsed/expanded states pass desktop and mobile Playwright checks at lower-left placement, viewport bounds, no horizontal overflow and no overlap with navigation/topbar/notification stack.

### Tests / Verification for User History 2

- [X] T024 [P] [US2] Add Playwright desktop placement/no-overlap diagnostics for launcher and panel in `Portal.UiTests/FB-045-support-chat-widget.cs`
- [X] T025 [P] [US2] Add Playwright mobile viewport placement/no-overflow diagnostics for launcher, panel, input and send button in `Portal.UiTests/FB-045-support-chat-widget.cs`
- [X] T026 [US2] Add keyboard accessibility checks for launcher focus/Enter and input submit behavior in `Portal.UiTests/FB-045-support-chat-widget.cs`
- [X] T027 [US2] UI assertion that message history remains visible after collapse and reopen within the same page-session in `Portal.UiTests/FB-045-support-chat-widget.cs`

### Implementation of user history 2

- [X] T028 [US2] Harden lower-left fixed positioning, z-index, max-width and mobile viewport constraints for `.support-chat-*` in `Portal/wwwroot/css/style.css`
- [X] T029 [US2] Ensure expanded/collapsed state classes do not shift `#wrapper`, `#page-wrapper`, `.navbar-static-side` or `.navbar-static-top` in `Portal/wwwroot/js/script.js`
- [X] T030 [US2] Verify `_SupportChatWidget` uses Font Awesome comments/times icons and Bootstrap form/input/button classes without adding frontend dependencies in `Portal/Views/Shared/_SupportChatWidget.cshtml`
- [X] T031 [US2] Check UI conformance against `UILib/chat_view.html` small-chat reference and `docs/Portal-UI-Conventions.md`; task documents result in `specs/FB-045-support-chat-widget/quickstart.md`

**Checkpoint: US2 is functional and verifiable independently.

---

## Phase 5: User Story 3 - Ready for future support bot streaming (Priority: P2)

**Purpose**: user/support messages as separate UI states and server response shape can be replaced by future streaming without rewriting the user flow.

**Independent verification**: after submit support reply is a separate support message with `role=support`, server timestamp, final received state, and no mixing with user message text.

### Tests / Verification for User History 3

- [X] T032 [P] [US3] Add backend tests for response role ZZXPH0Z, UTC timestamp and no persistence/service dependencies in `Portal.Tests/SupportChat/FB045_SupportChatControllerTests.cs`
- [X] T033 [P] [US3] UI assertions that user and support messages are distinct elements with stable role/test attributes in `Portal.UiTests/FB-045-support-chat-widget.cs`

### Implementation of user history 3

- [X] T034 [US3] Add role/status data attributes for user/support message rendering in `Portal/wwwroot/js/script.js`
- [X] T035 [US3] Ensure response DTO and contract fields match `specs/FB-045-support-chat-widget/contracts/support-chat-contract.md` in `Portal/Models/SupportChat/SupportChatMessageResponseViewModel.cs`
- [X] T036 [US3] Verify no browser localStorage/sessionStorage persistence is used for support chat history in `Portal/wwwroot/js/script.js`

**Checkpoint: US3 is functional and verifiable independently.

---

## Final Phase: Polish and Cross-cutting Concerns

**Appointment**: Final check, diagnosis and closeout backlog features.

- [X] T037 [P] Check that `Portal.UiTests/FB-045-support-chat-widget.cs` uses `Portal.UiTests/UiBrowserLauncher.cs` and contains no direct `playwright.Chromium.LaunchAsync(...)`
- [X] T038 [P] Check no-schema/no-config impact: `Database/`, `Portal/Data/ApplicationDbContext.cs`, `.env.example`, `Portal/.env.example`, `Util/.env.portal.example` have not changed for FB-045; the task does not change files
- [X] T039 [P] Support chat implementation does not introduce SignalR, external bot calls, queues, operator inbox, attachments or persistence in `Portal/Controllers/SupportChatController.cs` and `Portal/wwwroot/js/script.js`
- [X] T040 Perform targeted backend tests `dotnet test Portal.Tests/Portal.Tests.csproj --filter "FullyQualifiedName~FB045"|FullyQualifiedName~SupportChat"` from repository root and record result in `specs/FB-045-support-chat-widget/quickstart.md`
- [X] T041 `dotnet build Portal.sln` from repository root or record blocker in `specs/FB-045-support-chat-widget/quickstart.md`
- [X] T042 Check availability of `http://localhost:64921/Chats`; if Portal is not running, raise `docker compose -f Util/docker-compose.yml up --build -d` and record readiness result in `specs/FB-045-support-chat-widget/quickstart.md`
- [X] T043 UI tests `dotnet test Portal.UiTests/Portal.UiTests.csproj --settings Portal.UiTests/portal-ui.local.runsettings --filter "FullyQualifiedName~FB_045_support_chat_widget"` and record result in `specs/FB-045-support-chat-widget/quickstart.md`
- [X] T044 If compose stack is raised only for FB-045 UI tests, stop it with `docker compose -f Util/docker-compose.yml down` and record cleanup in `specs/FB-045-support-chat-widget/quickstart.md`
- [X] T045 Check observability/security: logs contain accepted/rejected/error metadata but no raw message text, secrets, tokens or full request bodies in `Portal/Controllers/SupportChatController.cs` and `Portal.Tests/SupportChat/FB045_SupportChatControllerTests.cs`
- [X] T046 Check UI manually or via Playwright diagnostics: desktop/mobile, empty state, error state, keyboard access, absence of overlap and UILib conformance; record result in `specs/FB-045-support-chat-widget/quickstart.md`
- [X] T047 Update `specs/FB-045-support-chat-widget/quickstart.md` with final executed commands, pass/fail results, blockers and no-Database/no-env confirmation
- [X] T048 After successful checks, update exactly item `FB-045` in `docs/Feature-Backlog.md` from `[ ]` to `[x]`; if any verification is blocked, leave `[ ]` and document blocker in `specs/FB-045-support-chat-widget/quickstart.md`

---

## Dependencies and implementation

| Phase | Depends on | Can be performed in parallel |
|-------|------------|-----------------------------|
| Phase 1 Setup | No. | T003, T004, T005 |
| Phase 2 Foundational | Phase 1 | T006 and T007, then T008-T011 |
| US1 Sending Message | Phase 2 | T012 and T013, then T014-T017 and T018-T023 |
| US2 Floating UX | Phase 2 and widget shell from US1 | T024 and T025, then T026-T031 |
| US3 Streaming-ready state | US1 response and rendering | T032 and T033, then T034-T036 |
| Final polish | Selected stories | T037-T039, then T040-T048 |

## Parallel execution examples

```text
Setup:
- T003 Inspect CSS anchors
- T004 Inspect JS anchors
- T005 Inspect layout insertion point
```

```text
US1:
- T012 Backend controller tests
- T013 UI test file/login/browser setup
- T016 Anonymous page non-render assertions
- T017 One-second response timing assertion
```

```text
US2:
- T024 Desktop placement diagnostics
- T025 Mobile placement diagnostics
- T027 Collapse/reopen history assertion
```

```text
US3:
- T032 Backend response-shape tests
- T033 UI distinct-message assertions
```

## Implementation strategy

### MVP first

1. Complete Phase 1 and Phase 2.
2. Implement US1 as a minimum working support chat: authenticated POST + widget submit + `Message received`.
3. Start backend/UI checks for US1 before visual hardening.

### Incremental delivery

1. After US1 add US2 lower-left responsive/no-overlap hardening.
2. Add US3 response-state compatibility for future streaming.
3. Perform final build, backend tests, UI tests, no-schema/no-env/security checks.
4. Close `FB-045` in `docs/Feature-Backlog.md` only after successful inspection.

## Notes

- Do not add EF migrations or Code First schema workflow.
- Do not add a new UI framework, icon pack, frontend build pipeline, SignalR, queue, support bot integration or external provider.
- `UILib/chat_view.html` is used as visual/interaction reference, not as runtime dependency.
- Support chat messages are not stored in Database, browser storage or files for FB-045.
- Full support message text must not be logged.
- Public auth pages and ChatWebApp remain out of scope unless implementation discovers current layout renders authorized partial there; in that case record blocker before widening scope.
