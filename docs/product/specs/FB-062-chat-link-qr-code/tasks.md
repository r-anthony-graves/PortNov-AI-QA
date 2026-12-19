# Tasks: FB-062 QR code for chat

**Input data**: Design documents from `specs/FB-062-chat-link-qr-code/`
**Preconditions**: `plan.md`, `spec.md`, `research.md`, `data-model.md`, `contracts/`, `quickstart.md`

**Tests**: The feature adds UI, owner-scope authorization, read-only data access, disabled states and QR payload generation.

**Observability**: The tasks include Serilog/error-handling checks and checking the absence of public URL/password/PII in the logs.

## Format: '[ID] [P?] [Story] Description'

- **[P]**: can be executed in parallel if the files are different and there is no dependency
- **[Story]**: user story to which the task relates (`US1`, `US2`)
- The description specifies the exact path to the file or explicitly states that the task does not change files.

## Phase 1: Setup (Common Infrastructure)

**Appointment**: Prepare implementation without changing user behavior.

- [X] T001 Verify that `specs/FB-062-chat-link-qr-code/spec.md` does not contain `NEEDS CLARIFICATION` and fixes the modal preview as an agreed UI/navigation solution; no file changes
- [X] T002 Check constitution gates and no agreed violations in `specs/FB-062-chat-link-qr-code/plan.md`; no file changes
- [X] T003 Check UI references `UILib/buttons.html`, `UILib/table_basic.html`, `UILib/tabs.html`, `UILib/modal_window.html`, `UILib/notifications.html`, `UILib/toast_notifications.html` against the current `Portal/Views/Chats/_LinksTab.cshtml` and `Portal/Views/Chats/_SendLinkModal.cshtml`; no file changes
- [X] T004 Add QR generation dependency `QRCoder` to `Portal/Portal.csproj`

---

## Phase 2: Foundational (Blocking Preconditions)

**Appointment**: add shared contracts and wiring, on which both user stories depend.

**Critical: You cannot start a user story work until this phase is complete.

- [X] T005 [P] Create transient QR view models `ChatLinkQrCodeModalViewModel` and `ChatLinkQrCodePayload` in `Portal/Models/ChatLinks/ChatLinkQrCodeViewModels.cs`
- [X] T006 [P] Create a `IChatLinkQrCodeService` interface with methods for modal model and image payload in `Portal/Services/ChatLinks/IChatLinkQrCodeService.cs`
- [X] T007 Create a basic implementation of `ChatLinkQrCodeService` with shared owned-link lookup, `PublicUrl` construction helper and sanitized filename helper in `Portal/Services/ChatLinks/ChatLinkQrCodeService.cs`
- [X] T008 Register `IChatLinkQrCodeService` / `ChatLinkQrCodeService` with dependency injection in `Portal/Program.cs`
- [X] T009 Add a common modal host for QR next to the existing send-link host in `Portal/Views/Chats/_LinksTab.cshtml`
- [X] T010 Create feature JavaScript module skeleton for modal loading/copy/download in `Portal/wwwroot/js/chat-link-qr-code.js`
- [X] T011 Connect `Portal/wwwroot/js/chat-link-qr-code.js` from `Portal/Views/Chats/_EditorScripts.cshtml`
- [X] T012 Prepare backend test file and local seed helpers for QR service/controller scenarios
- [X] T013 Prepare Playwright UI test file using `UiBrowserLauncher` and seed helpers in `Portal.UiTests/FB-062-chat-link-qr-code.cs`

**Checkpoint: Foundation is ready, user stories can be implemented.

---

## Phase 3: User Story 1 - Get a QR code for chat link (Priority: P1)

**Purpose**: The user sees the QR action for the active chat link, opens the modal preview and receives a QR code for the same `PublicUrl`.

**Independent verification**: open `Chat Templates -> Edit -> Links`, press QR action at the active link, make sure the modal URL is equal to the string URL, image endpoint returns PNG QR for that URL, copy/download actions are available.

### Tests / Verification for User History 1

- [X] T014 [P] [US1] Add backend tests for active owned link: modal model contains exact `PublicUrl`, image payload returns `image/png`, download filename sanitized, link state does not change in `Portal.Tests/ChatLinks/FB062_ChatLinkQrCodeTests.cs`
- [X] T015 [P] [US1] Add Playwright test for active link QR action, modal preview, read-only URL, copy notification, download URL and desktop/mobile no-overflow in `Portal.UiTests/FB-062-chat-link-qr-code.cs`
- [X] T016 [US1] Check in the UI-test code that `Portal.UiTests/FB-062-chat-link-qr-code.cs` launches the browser only through `Portal.UiTests/UiBrowserLauncher.cs`

### Implementation of user history 1

- [X] T017 [ZUS1] Implement `BuildModalAsync` and `BuildImagePayloadAsync` for active owned links with exact URL payload and QRCoder PNG generation in `Portal/Services/ChatLinks/ChatLinkQrCodeService.cs`
- [X] T018 [US1] Add read-only GET actions `QrCode` and `QrCodeImage` from route `/Chats/{id:guid}/Links/{linkId:guid}/QrCode` and `/Image` to `Portal/Controllers/ChatsController.cs`Z
- [X] T019 [US1] Implement modal partial with QR preview, read-only URL input, Copy link, Download PNG and Close controls in `Portal/Views/Chats/_ChatLinkQrCodeModal.cshtml`
- [X] T020 [US1] Add a QR action button with Font Awesome icon, aria-label/title and data QR modal URL for active links in `Portal/Views/Chats/_LinksTab.cshtml`
- [X] T021 Implement AJAX modal loading, Portal notification on open/copy errors, clipboard copy fallback and modal display in `Portal/wwwroot/js/chat-link-qr-code.js`
- [X] T022 [US1] Download PNG link behavior through authorized image endpoint in `Portal/Views/Chats/_ChatLinkQrCodeModal.cshtml`
- [X] T023 [US1] Sanitized Serilog logging for QR generation failures without full public URL/password/PII

**Checkpoint: User history 1 is functional and verifiable independently.

---

## Phase 4: User History 2 - Securely work with unavailable links (Priority: P2)

**Purpose**: QR action does not allow distribution of inactive, deleted, non-owned or limit-reached links, and password-protected links do not disclose passwords.

**Independent verification**: Open Links tab with links Active/Inactive/Limit reached/Password protected and check that QR is only available for suitable links; direct route calls do not bypass server-side checks.

### Tests / Verification for User History 2

- [X] T024 [P] [US2] Add backend tests for inactive, limit-reached, deleted and non-owned links returning safe unavailable/not-found results in `Portal.Tests/ChatLinks/FB062_ChatLinkQrCodeTests.cs`
- [X] T025 [P] [US2] Add backend test that password-protected link QR payload contains only `PublicUrl` and not password/password hash in `Portal.Tests/ChatLinks/FB062_ChatLinkQrCodeTests.cs`
- [X] T026 [P] [US2] Add Playwright assertions for disabled/omitted QR actions on inactive and limit-reached rows and password-protected modal payload in `Portal.UiTests/FB-062-chat-link-qr-code.cs`

### Implementation of user history 2

- [X] T027 [US2] Strengthening owned-link lookup and availability checks for deleted, inactive, limited-reached and non-owned links in ZZXPH0Z
- [X] T028 [US2] Return safe `404` for missing/non-owned/deleted and safe unavailable response for inactive/limit-reached direct route calls to `Portal/Controllers/ChatsController.cs`
- [X] T029 [US2] Render disabled QR action or omit clickable modal URL for inactive and limit-reached links in `Portal/Views/Chats/_LinksTab.cshtml`
- [X] T030 [US2] Add inline modal/image error handling for failed image preview and unavailable responses in `Portal/Views/Chats/_ChatLinkQrCodeModal.cshtml`
- [X] T031 [US2] JS error paths to keep modal usable and show Portal notification stack without native alert/confirm in `Portal/wwwroot/js/chat-link-qr-code.js`
- [X] T032 [US2] Add/check sanitized warning logs for denied/missing/unavailable QR requests without full public URL/password/PII in `Portal/Services/ChatLinks/ChatLinkQrCodeService.cs`

Checkpoint: User Stories 1 and 2 work independently.

---

## Final Phase: Polish and Cross-cutting Concerns

**Appointment**: Final check, documentation and closeout.

- [X] T033 [P] Update `specs/FB-062-chat-link-qr-code/quickstart.md` with actual verification commands and any known blockers based on implementation results
- [X] T034 Verify that `Portal/wwwroot/js/chat-link-qr-code.js` does not use native ZZXPH1ZZ/ZZXPH2ZZ and uses Portal notification stack patterns from `docs/Portal-UI-Conventions.md`
- [X] T035 UI references and no copied UILib demo dependencies in `Portal/Views/Chats/_LinksTab.cshtml`, `Portal/Views/Chats/_ChatLinkQrCodeModal.cshtml`, and `Portal/wwwroot/js/chat-link-qr-code.js`
- [X] T036 Check no new `.env.example` requirements, external QR service calls, secrets, tokens, full public URL logging, password logging, or excessive PII in `Portal/Portal.csproj`, `Portal/Services/ChatLinks/ChatLinkQrCodeService.cs`, and `Portal/Controllers/ChatsController.cs`
- [X] T037 Run restore for new QR dependency: `dotnet restore Portal/Portal.csproj`; no file changes expected except package assets outside source control if applicable
- [X] T038 Run app-only build `dotnet build Portal/Portal.csproj --no-restore`; `dotnet build Portal.sln` is not a full-solution test of this repo because of `Database.sqlproj`, and the Database project is not part of the scope
- [X] T039 Run focused backend tests `dotnet test Portal.Tests/Portal.Tests.csproj --filter FullyQualifiedName~FB062`; no file changes expected
- [X] T040 Check no changes to the Database project by ZZXPH0Z; no file changes expected
- [X] T041 Check UI readiness `GET http://localhost:64921/Chats`; if Portal is not running, raise `docker compose -f Util/docker-compose.yml up --build -d`; no file changes expected
- [X] T042 Run focused UI tests `dotnet test Portal.UiTests/Portal.UiTests.csproj --settings Portal.UiTests/portal-ui.local.runsettings --filter FullyQualifiedName~FB_062_chat_link_qr_code`; if compose is raised for tests only, stop `docker compose -f Util/docker-compose.yml down`; no file changes expected
- [X] T043 Run manual UI verification desktop 1440x1000 and mobile 390x844 for Links tab, QR modal, empty state, unavailable state, keyboard reachability, and no overlap/horizontal overflow; no file changes expected
- [X] T044 Check absence of direct browser launches with `rg "Chromium\\.LaunchAsync" Portal.UiTests/FB-062-chat-link-qr-code.cs`; no file changes expected
- [X] T045 After successful checks, update only item `FB-062` with `[ ]` on `[x]` in `docs/Feature-Backlog.md`

---

## Dependencies and implementation

- **Phase 1 Setup: no dependencies.
- **Phase 2 Foundational**: depends on Phase 1 and blocks user stories.
- **US1 / Phase 3**: depends on Phase 2; is an MVP scope and can be tested separately.
- **US2 / Phase 4**: Depends on Phase 2 and can be performed after US1 or in parallel partially on tests, but the final integration must take into account US1 modal/service routes.
- **Final Phase**: after completion of the selected story scope; backlog closeout only after successful checks.

## Parallel opportunities

- T005 and T006 can run in parallel after T004.
- T012 and T013 can run in parallel after T005/T006 skeletons are clear.
- US1 tests T014 and T015 can be written in parallel before implementation.
- US2 tests T024, T025 and T026 can be written in parallel after foundational test fixtures.
- Final documentation/check tasks T033, T034, T035 and T036 can be split across agents before executing build/test commands.

## Implementation strategy

### MVP first

1. Complete Phase 1.
2. Complete Phase 2.
3. Complete Phase 3 / US1.
4. Check US1 independently: backend tests for active owned link, Playwright modal preview, copy/download, responsive layout.

### Incremental delivery

1. Foundation's ready.
2. P1 QR preview for active links.
3. Set P2 unavailable/password-protected safety.
4. Perform final checks, make sure the Database project has not changed, then close `FB-062` in Feature Backlog.

## Independent verification criteria

- **US1**: active owned link exposes QR action; modal opens; modal URL equals row `PublicUrl`; QR image endpoint returns PNG; copy/download actions are available; no link state mutates.
- **US2**: inactive, deleted, non-owned and limit-reached links cannot generate QR through UI or direct routes; password-protected link QR payload contains only public URL; errors are recoverable and sanitized.

## Notes

- Do not add EF migrations, Code First schema workflow or Database project changes.
- Do not add external QR service, frontend framework, icon pack or frontend build pipeline.
- Do not log full public URL, passwords, password hashes, recipient/contact PII or QR image bytes.
- UI must preserve existing Chat Template tabs and `Links` tab behavior.
- Playwright tests must use `Portal.UiTests/UiBrowserLauncher.cs`.
