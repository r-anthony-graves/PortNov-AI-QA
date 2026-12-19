# Tasks: FB-068 Pre-chat notice for ChatWebApp

**Input data**: Design documents from `specs/FB-068-pre-chat-notice/`
**Preconditions**: [plan.md](plan.md), [spec.md](spec.md), [research.md](research.md), [data-model.md](data-model.md), [contracts/pre-chat-notice-contract.md](contracts/pre-chat-notice-contract.md), [quickstart.md](quickstart.md)

**Tests**: backend/service tests are required for pre-chat gate and server-side action guards, as well as Playwright UI tests in `Portal.UiTests/FB-068-pre-chat-notice.cs`, because the feature changes the public UI and adds branching with side-effect protection.

**Observability**: Separate tasks are required on Serilog events for notice shown/entered/direct-action-blocked and check the absence of transcript, message text, attachment contents, full session token, secrets or PII-heavy payloads in logs.

## Format: '[ID] [P?] [Story] Description'

- **[P]**: can be executed in parallel if the files are different and there is no dependency
- **[Story]**: user story to which the task relates (`US1`, `US2`, `US3`).
- The description specifies the exact path to the file or explicitly states that the task does not change files.

## Phase 1: Setup (Common Infrastructure)

**Appointment**: Prepare the implementation and test surface without changing behavior.

- [X] T001 Check that the UI/navigation solution for the centered pre-chat page and reference `UILib/buttons.html` are fixed in `specs/FB-068-pre-chat-notice/spec.md`.
- [X] T002 Check constitution gates, no-DB decision and no unresolved clarification in `specs/FB-068-pre-chat-notice/plan.md`.
- [X] T003 Check the existing ChatWebApp public link flow in `ChatWebApp/Pages/Link.cshtml.cs`.
- [X] T004 Check the existing ChatWebApp public markup/style in `ChatWebApp/Pages/Link.cshtml` and `ChatWebApp/wwwroot/css/chat.css`.
- [X] T005 Check the existing ChatWebApp session token contract in `ChatWebApp/Services/ChatSessions/ChatSessionTokenService.cs`.
- [X] T006 Check existing ChatWebApp UI test patterns and seed helpers in `Portal.UiTests/ChatWebAppDiagnosticsTests.cs`.
- [X] T007 Check the existing public legal page URLs and link assertions in `Portal/Controllers/LegalController.cs` and `Portal.UiTests/PublicLegalPagesTests.cs`.

---

## Phase 2: Foundational (Blocking Preconditions)

**Appointment**: Create generic primitives that block user stories.

**Critical: You cannot start a user story work until this phase is complete.

- [X] T008 Create a pre-chat gate interface in `ChatWebApp/Services/PreChatNotice/IPreChatNoticeGate.cs`.
- [X] T009 Implement protected HttpOnly browser-session cookie gate keyed by public link + `cbl_session` token hash in `ChatWebApp/Services/PreChatNotice/PreChatNoticeGate.cs`.
- [X] T010 [P] Implement the legal URL resolver/options for `Server:BaseUrl` / `Server__BaseUrl` in `ChatWebApp/Services/PreChatNotice/PreChatLegalLinkResolver.cs`.
- [X] T011 Register `IPreChatNoticeGate` and legal URL resolver in DI in `ChatWebApp/Program.cs`.
- [X] T012 [P] Expand `ChatPageViewModel` to `preChatNotice`, notice title fallback and legal link fields in `ChatWebApp/Models/ChatPageViewModels.cs`.
- [X] T013 [P] Add unit tests for `PreChatNoticeGate` cookie protection, per-link/per-session scoping and bounded pruning to `Portal.Tests/ChatSessions/FB068_PreChatNoticeGateTests.cs`.
- [X] T014 [P] Add unit tests for legal URL resolver, including absolute `Server__BaseUrl`, same-origin fallback, and ban `PortalApi__BaseUrl` as browser-visible link source in `Portal.Tests/ChatSessions/FB068_PreChatLegalLinkResolverTests.cs`.
- [X] T015 Add shared helper methods for notice state conversion and logging-safe identifiers to `ChatWebApp/Pages/Link.cshtml.cs`.

**Checkpoint: gate primitives ready, user stories can be implemented.

---

## Phase 3: User Story 1 - Log in to regular AI chat via notice (Priority: P1)

**Purpose**: End Customer opens a valid public link, sees AI/data disclosure, presses `Enter Chat` and enters an existing chat UI.

**Independent verification**: Open the seeded valid public link in the new browser context, check the notice without transcript/composer/initial stream, press `Enter Chat`, make sure the active chat UI.

### Tests / Verification for User History 1

- [X] T016 [P] [US1] Add backend tests for chat-ready entry -> `preChatNotice` and marker -> `chat` behavior in `Portal.Tests/ChatSessions/FB068_PreChatNoticePageModelTests.cs`.
- [X] T017 [P] [US1] Add Playwright UI test valid link first open -> notice copy/title/legal links/no transcript/composer in `Portal.UiTests/FB-068-pre-chat-notice.cs`.
- [X] T018 [P] [US1] Add Playwright UI test `Enter Chat` POST/redirect -> active chat UI to `Portal.UiTests/FB-068-pre-chat-notice.cs`.
- [X] T019 [US1] Prepare manual desktop/mobile notice verification notes in `specs/FB-068-pre-chat-notice/quickstart.md`.

### Implementation of user history 1

- [X] T020 [US1] Update `OnGetAsync` to render `preChatNotice` for chat-ready links without marker in `ChatWebApp/Pages/Link.cshtml.cs`.
- [X] T021 [US1] Add `OnPostEnterAsync` with antiforgery-compatible POST, gate marker write and redirect-after-POST in `ChatWebApp/Pages/Link.cshtml.cs`.
- [X] T022 [US1] Render centered notice branch with exact required copy, chat title fallback, legal links and `Enter Chat` form in `ChatWebApp/Pages/Link.cshtml`.
- [X] T023 [US1] Ensure notice branch omits `[data-chat-transcript]`, `[data-chat-composer]` and `data-initial-question-url` in `ChatWebApp/Pages/Link.cshtml`.
- [X] T024 [US1] Add notice CSS using current `ChatWebApp/Pages/Index.cshtml` style cues and existing `.chat-button` conventions in `ChatWebApp/wwwroot/css/chat.css`.
- [X] T025 [US1] Add sanitized `PreChatNoticeShown` and `PreChatNoticeEntered` Serilog events in `ChatWebApp/Pages/Link.cshtml.cs`.
- [X] T026 [US1] Add non-secret `Server__BaseUrl=<portal-public-base-url>` examples if legal resolver needs configured Portal host in `ChatWebApp/.env.example` and `Util/.env.chatwebapp.example`.

**Checkpoint: US1 is functional and verifiable independently.

---

## Phase 4: User History 2 - Preserve existing gated/unavailable flows (Priority: P1)

**Purpose**: Password-protected and unavailable/blocked/completed/abandoned links retain current protective states; notice appears only after a successful password step and only before the actual chat UI.

**Independent verification**: Check password link: password gate -> correct password -> notice -> chat. unknown/unavailable link: existing safe state without notice.

### Tests / Verification for User History 2

- [X] T027 [P] [US2] Add backend tests for password success -> `preChatNotice`, wrong password -> `passwordGate`, and unavailable states bypass notice in `Portal.Tests/ChatSessions/FB068_PreChatNoticePageModelTests.cs`.
- [X] T028 [P] [US2] Add Playwright UI test password gate first, then notice, then chat in `Portal.UiTests/FB-068-pre-chat-notice.cs`.
- [X] T029 [P] [US2] Add Playwright UI test unknown/unavailable link shows existing safe state and no notice in `Portal.UiTests/FB-068-pre-chat-notice.cs`.

### Implementation of user history 2

- [X] T030 [US2] Update `OnPostPasswordAsync` to route successful password result through pre-chat gate evaluation before rendering transcript/composer in `ChatWebApp/Pages/Link.cshtml.cs`.
- [X] T031 [US2] Preserve existing unavailable/password/blocked/completed/abandoned branch ordering and default branding behavior in `ChatWebApp/Pages/Link.cshtml`.
- [X] T032 [US2] Ensure `ToViewModel` keeps unavailable states out of `preChatNotice` and preserves existing error messages in `ChatWebApp/Pages/Link.cshtml.cs`.
- [X] T033 [US2] Verify no plan limits, quota checks, AI provider selection or message retention logic changed in `ChatWebApp/Services/ChatSessions/ChatSessionService.cs`; this task changes no files unless a regression is found.

**Checkpoint**: US1 and US2 work independently and existing protected/unavailable flows are preserved.

---

## Phase 5: User history 3 - Behavior after login and direct action (Priority: P2)

**Purpose**: After `Enter Chat` refresh/back in the same session stays in chat, the new session sees the notice again, and direct message/attachment/stream actions before entry do not create transcript, attachment or AI response.

**Independent verification**: After `Enter Chat` reload the same context -> chat; new browser context -> notice. Direct action without marker -> safe non-destructive result and no side effects.

### Tests / Verification for User History 3

- [X] T034 [P] [US3] Add backend tests for direct `Message`, `Attachment`, `MessageStream` and `InitialQuestionStream` guard without marker in `Portal.Tests/ChatSessions/FB068_PreChatNoticeActionGuardTests.cs`.
- [X] T035 [P] [US3] Add Playwright UI test refresh after enter in same browser context does not show notice in `Portal.UiTests/FB-068-pre-chat-notice.cs`.
- [X] T036 [P] [US3] Add Playwright UI test new browser context for same link shows notice again in `Portal.UiTests/FB-068-pre-chat-notice.cs`.
- [X] T037 [P] [US3] Add Playwright UI mobile overflow and keyboard-access verification for notice screen in `Portal.UiTests/FB-068-pre-chat-notice.cs`.

### Implementation of user history 3

- [X] T038 [US3] Add a shared `EnsurePreChatEnteredAsync` or equivalent guard before chat side-effect handlers in `ChatWebApp/Pages/Link.cshtml.cs`.
- [X] T039 [US3] Guard `OnPostMessageAsync` before `ChatOrchestrationClient.StreamMessageAsync` and return safe non-destructive result when marker missing in `ChatWebApp/Pages/Link.cshtml.cs`.
- [X] T040 [US3] Guard `OnPostAttachmentAsync` before `IChatSessionAttachmentService.UploadAsync` and return safe JSON/page result when marker missing in `ChatWebApp/Pages/Link.cshtml.cs`.
- [X] T041 [US3] Guard `OnPostMessageStreamAsync` before `ChatOrchestrationClient.StreamEventsAsync` and emit safe SSE error when marker missing in `ChatWebApp/Pages/Link.cshtml.cs`.
- [X] T042 [US3] Guard `OnPostInitialQuestionStreamAsync` before `ChatOrchestrationClient.StreamInitialQuestionEventsAsync` and emit safe SSE error when marker missing in `ChatWebApp/Pages/Link.cshtml.cs`.
- [X] T043 [US3] Add sanitized `PreChatNoticeRequiredForChatAction` logging without message text, attachment contents, attachment filenames or full session token in `ChatWebApp/Pages/Link.cshtml.cs`.

**Checkpoint**: US1, US2 and US3 work independently with direct side-effect protection.

---

## Final Phase: Polish and Cross-cutting Concerns

**Appointment**: Final testing and overall improvements.

- [X] T044 [P] Update `specs/FB-068-pre-chat-notice/quickstart.md` with actual build/test commands run, diagnostics paths and any skipped checks.
- [X] T045 [P] Check `ChatWebApp/.env.example`, `Util/.env.chatwebapp.example`, `Portal/.env.example` and `Util/.env.portal.example` contain only safe placeholders and no new secrets.
- [X] T046 [P] Check source for secrets and excessive log payloads in `ChatWebApp/Pages/Link.cshtml.cs`, `ChatWebApp/Services/PreChatNotice/PreChatNoticeGate.cs` and `ChatWebApp/Services/PreChatNotice/PreChatLegalLinkResolver.cs`.
- [X] T047 Run `dotnet build ChatWebApp/ChatWebApp.csproj --no-restore`; if Portal legal/config code changed, also run `dotnet build Portal/Portal.csproj --no-restore`; document explicit reason not to run `dotnet build Portal.sln` because `Database.sqlproj` requires Visual Studio MSBuild/SSDT in `specs/FB-068-pre-chat-notice/quickstart.md`.
- [X] T048 Run backend tests with `dotnet test Portal.Tests/Portal.Tests.csproj --filter FB068` and record result in `specs/FB-068-pre-chat-notice/quickstart.md`.
- [X] T049 Check UI readiness with `GET http://localhost:64921/Chats`; if Portal/ChatWebApp are not running, start `docker compose -f Util/docker-compose.yml up --build -d`; this task changes no files unless diagnostics are documented.
- [X] T050 Run Playwright UI tests with `dotnet test Portal.UiTests/Portal.UiTests.csproj --settings Portal.UiTests/portal-ui.local.runsettings --filter FB068` and record result in `specs/FB-068-pre-chat-notice/quickstart.md`.
- [X] T051 If compose was started only for FB-068 UI tests, stop it with `docker compose -f Util/docker-compose.yml down`; this task changes no files.
- [X] T052 Verify feature-specific Playwright tests use `Portal.UiTests/UiBrowserLauncher.cs` and contain no direct `playwright.Chromium.LaunchAsync(...)` calls in `Portal.UiTests/FB-068-pre-chat-notice.cs`.
- [X] T053 Verify notice UI against `ChatWebApp/Pages/Index.cshtml`, `UILib/buttons.html` and `docs/Portal-UI-Conventions.md`, confirming no copied demo dependencies or new UI framework in `ChatWebApp/Pages/Link.cshtml` and `ChatWebApp/wwwroot/css/chat.css`.
- [X] T054 Verify no Database project changes, no EF migrations and no schema sync requirement by checking `Database/`, `Database/Database.sqlproj` and `Portal/Data/ApplicationDbContext.cs`; this task changes no files.
- [X] T055 After successful checks, update exactly `FB-068` from `[ ]` to `[x]` in `docs/Feature-Backlog.md`.
- [X] T056 Verify no open `FB-068` checklist line remains in `docs/Feature-Backlog.md`; if blocked, keep item open and document blocker in `specs/FB-068-pre-chat-notice/quickstart.md`.

---

## Dependencies and implementation

- **Phase 1 Setup: no dependencies.
- **Phase 2 Foundational**: depends on Phase 1 and blocks all user stories.
- **US1 / Phase 3**: depends on Phase 2; delivers valid-link notice + Enter Chat MVP slice.
- **US2 / Phase 4**: dependent on Phase 2 and should be completed before release because it protects password/unavailable flows;can be developed alongside US1 tests after foundational gate primitives exist.
- **US3 / Phase 5**: depends on US1 gate semantics and Phase 2; can begin after `OnPostEnterAsync` and gate service exist.
- **Final Phase**: after selected story scope; backlog closeout only after all required FB-068 behavior and checks pass.

## Parallel execution examples

- **Setup**: T003, T004, T005, T006 and T007 can run in parallel because they inspect different files.
- **Foundational**: T010, T012, T013 and T014 can run in parallel after T008/T009 interfaces are clear; T011 waits for service class names.
- **US1**: T016, T017 and T018 can start in parallel after Phase 2; T020-T025 are sequential around `Link.cshtml(.cs)` integration.
- **US2**: T027, T028 and T029 can run in parallel while T030-T032 update flow behavior.
- **US3**: T034-T037 can run in parallel; T039-T042 share `Link.cshtml.cs` and should be serialized after T038.
- **Final**: T044, T045, T046, T052, T053 and T054 can run in parallel before build/test execution.

## Implementation strategy

### MVP first

1. Complete Phase 1.
2. Complete Phase 2.
3. Complete US1 valid-link notice + Enter Chat.
4. Check US1 independently through backend/UI tests.
5. Complete US2 before release, because password/unavailable preservation is P1.

### Incremental delivery

1. Foundation's ready.
2. US1 shows notice and allows entry for normal links.
3. US2 proves no regression to password/unavailable states.
4. US3 adds refresh/new-session behavior and direct action side-effect protection.
5. Final phase runs build/tests, checks logs/config/Database non-impact, and closes backlog only after all checks pass.

## Notes

- Do not add EF migrations or Code First schema workflow.
- Do not add `Database` project objects for pre-chat notice; this feature is not a DB-backed legal acceptance ledger.
- Do not use `PortalApi:BaseUrl` for browser-visible legal links.
- Do not add a new UI framework, icon pack or frontend build pipeline.
- Do not change AI orchestration, quotas, attachments storage limits, link generation rules, transcript retention or legal document text.
- For UI changes, use `Portal.UiTests/UiBrowserLauncher.cs` and standard readiness/compose flow.
- A `FB-068` backlog feature is considered complete only after updating the corresponding line in `docs/Feature-Backlog.md` on `[x]` and including this change in the final commit.
