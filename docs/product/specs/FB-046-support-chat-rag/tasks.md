# Tasks: RAG-bot technical support

**Input data**: Design documents from `specs/FB-046-support-chat-rag/`  
**Preconditions**: `plan.md`, `spec.md`, `research.md`, `data-model.md`, `contracts/`, `quickstart.md`

**Tests**: feature changes authenticated backend flow, LiteLLM integration boundary, streaming UI behavior, configurationbinding, current page sanitization and error handling. Therefore, tasks include backend tests in `Portal.Tests/SupportChat/FB046_SupportChatRagTests.cs`, updateexisting FB-045 tests where contracts change, Playwright UI tests in `Portal.UiTests/FB-046-support-chat-rag.cs` via `UiBrowserLauncher` plus optional gatedReal endpoint smoke.

**Observability**: Serilog-safe metadata, absence of raw user message/current_page/provider payload/API key in logs, recoverable UI errors, and no runtime service debug panel use.

## Format: '[ID] [P?] [Story] Description'

- **[P]**: can be executed in parallel if the files are different and there is no dependency
- **[Story]**: user story to which the task relates (`US1`, `US2`, `US3`).
- The description specifies the exact path to the file or explicitly states that the task does not change files.

---

## Phase 1: Setup (Common Infrastructure)

**Appointment**: confirm the feature context and existing boundaries of ZZXPH0ZZ/ZZXPH1ZZ before changing behavior.

- [X] T001 Check that `.specify/feature.json` points to `specs/FB-046-support-chat-rag`, the current branch is called `FB-046-support-chat-rag`, and `docs/Feature-Backlog.md` contains open item `FB-046`; the task does not change files
- [X] T002 Check that `specs/FB-046-support-chat-rag/spec.md` and `specs/FB-046-support-chat-rag/plan.md` fix token streaming, `Bot__BaseUrl`, `Bot__Model=support`, `pgvector-local`, sanitized `current_page` and no Database persistence; task does not change files
- [X] T003 Check existing support-chat implementation and FB-045 tests in `Portal/Controllers/SupportChatController.cs`, `Portal/Views/Shared/_SupportChatWidget.cshtml`, `Portal/wwwroot/js/script.js`, `Portal.Tests/SupportChat/FB045_SupportChatControllerTests.cs`, `Portal.UiTests/FB-045-support-chat-widget.cs`; task does not change files
- [X] T004 UI conformance reference `UILib/chat_view.html` small-chat and `docs/Portal-UI-Conventions.md` for reused lower-left widget behavior

---

## Phase 2: Foundational (Blocking Preconditions)

**Appointment**: Add runtime-only DTOs, configuration boundary, service contracts, DI and env docs that all stories depend on.

**Critical: You cannot start a user story work until this phase is complete.

- [X] T005 [P] Create `SupportChatStreamRequestViewModel`, `SupportChatHistoryItemViewModel` and `SupportChatStreamEventViewModel` in `Portal/Models/SupportChat/SupportChatStreamRequestViewModel.cs`, `Portal/Models/SupportChat/SupportChatHistoryItemViewModel.cs`, `Portal/Models/SupportChat/SupportChatStreamEventViewModel.cs`
- [X] T006 [P] Create support-chat service contracts `ISupportChatStreamingService`, `ISupportBotStreamingClient`, `ISupportChatCurrentPageSanitizer`, `ISupportChatPromptBuilder` in `Portal/Services/SupportChat/ISupportChatStreamingService.cs`, `Portal/Services/SupportChat/ISupportBotStreamingClient.cs`, `Portal/Services/SupportChat/ISupportChatCurrentPageSanitizer.cs`, `Portal/Services/SupportChat/ISupportChatPromptBuilder.cs`Z
- [X] T007 Create `SupportChatLogEvents` constants for accepted/context/stream/error/interrupted outcomes in `Portal/Services/SupportChat/SupportChatLogEvents.cs`
- [X] T008 Create `BotOptions` and `BotOptionsResolver` with `Bot__BaseUrl` -> `LiteLlm__BaseUrl` fallback, `Bot__Model=support` default, and `LiteLlm__ApiKey` secret boundary in `Portal/Services/SupportChat/BotOptions.cs`Z and `Portal/Services/SupportChat/BotOptionsResolver.cs`
- [X] T009 Update DI and named/typed HttpClient registration for support bot services in ZZXPH0Z
- [X] T010 Update `.env` examples with non-secret `Bot__BaseUrl=http://192.168.0.234:4000` and `Bot__Model=support` in `Portal/.env.example` and `Util/.env.portal.example`
- [X] T011 Update configuration tests to assert `Bot__BaseUrl`, `Bot__Model`, `LiteLlm__ApiKey`, and no real secrets in `Portal.Tests/Configuration/EnvConfigurationTests.cs`
- [X] T012 Check that `Database/` and `Portal/Data/ApplicationDbContext.cs` are not planned for FB-046 schema/model changes.

**Checkpoint: Foundation is ready, user stories can be implemented.

---

## Phase 3: User Story 1 - Support bot response with RAG (Priority: P1)

**Purpose**: The authorized user sends the message to the existing support widget and receives incremental streaming answer from the LiteLLM model `support` with the RAG tool `pgvector-local`.

**Independent verification**: fake backend/provider stream returns chunks; widget displays a user message, one support message that grows incrementally, and final `received` state; captured upstream request contains `model`, `stream`, `messages`, `tools`, `current_page`.

### Tests / Verification for User History 1

- [X] T013 [P] [US1] Add backend contract tests for support bot request shape, SSE event sequence, `Bot__Model=support`, `stream=true`, `tools.file_search.vector_store_ids=["pgvector-local"]` in `Portal.Tests/SupportChat/FB046_SupportChatRagTests.cs`
- [X] T014 Add Playwright test for incremental streaming render, final completion status, and no browser direct request to `Bot__BaseUrl` in `Portal.UiTests/FB-046-support-chat-rag.cs`
- [X] T015 [US1] Update existing backend FB-045 tests to keep auth/validation/logging coverage while removing stub JSON success expectation in `Portal.Tests/SupportChat/FB045_SupportChatControllerTests.cs`
- [X] T016 [US1] Update existing FB-045 UI regression so layout/validation/history checks remain valid under streaming response behavior in `Portal.UiTests/FB-045-support-chat-widget.cs`

### Implementation of user history 1

- [X] T017 [P] [US1] Implement `SupportChatPromptBuilder` with system prompt for Product.Name technical support bot in `Portal/Services/SupportChat/SupportChatPromptBuilder.cs`
- [X] T018 [P] [US1] Implement provider request DTO/building logic for model, stream flag, messages, tools and current page inside existing `Portal/Services/SupportChat/SupportChatStreamingService.cs`; do not create a separate request-builder file
- [X] T019 [ZUS1] Implement `SupportBotStreamingClient` that POSTs to `{Bot__BaseUrl}/v1/chat/completions`, adds Bearer `LiteLlm__ApiKey`, parses OpenAI-compatible ZZXPH3Z streaming chunks and `[DONE]` in `Portal/Services/SupportChat/SupportBotStreamingClient.cs`
- [X] T020 [US1] `SupportChatStreamingService` that validates form input, builds prompt/history/current_page context, maps provider chunks to ZZXPH1ZZ/ZZXPH2ZZ/ZZXPH3ZZ events, and logs safe metadata in `Portal/Services/SupportChat/SupportChatStreamingService.cs`
- [X] T021 [US1] Update to stream `text/event-stream` events from `ISupportChatStreamingService` while preserving `[Authorize]` and `[ValidateAntiForgeryToken]` in `Portal/Controllers/SupportChatController.cs`
- [X] T022 [US1] Support-chat submit logic from jQuery AJAX JSON to ZZXPH0ZZ/ReadableStream SSE parsing with incremental support message updates in `Portal/wwwroot/js/script.js`
- [X] T023 [US1] Update support message data attributes/statuses for `streaming`, `received`, `interrupted`, and stable FB-046 selectors in `Portal/wwwroot/js/script.js`
- [X] T024 [US1] Update widget markup only if needed for streaming state/test selectors without changing lower-left placement or navigation in `Portal/Views/Shared/_SupportChatWidget.cshtml`
- [X] T025 [US1] Add minimal CSS for streaming/interrupted status and preserve FB-045 lower-left layout in `Portal/wwwroot/css/style.css`

**Checkpoint: US1 is functional and verifiable independently with fake provider stream.

---

## Phase 4: User History 2 - Current Page Context (Priority: P1)

**Purpose**: support bot receives sanitized HTML snapshot of current Portal page and bounded page-session support-chat history without secrets/tokens.

**Independent verification**: backend fake provider captures `current_page` and history; tests verify antiforgery tokens, hidden/password values, scripts, styles and secret-like data are stripped or masked.

### Tests / Verification for User History 2

- [X] T026 [P] [US2] Add backend tests for server-side current page sanitization, truncation to max 65,536 characters,Degraded empty snapshot, history bounding and invalid `HistoryJson` -> HTTP 400 with no LiteLLM call in `Portal.Tests/SupportChat/FB046_SupportChatRagTests.cs`
- [X] T027 [P] [US2] Add Playwright assertions that client-generated `CurrentPage` excludes hidden/password values, antiforgery token, script/style content and includes visible page context in `Portal.UiTests/FB-046-support-chat-rag.cs`

### Implementation of user history 2

- [X] T028 Implement `SupportChatCurrentPageSanitizer` with explicit max length 65,536 characters, hidden/password/token/script/style filtering and safe truncation metadata in `Portal/Services/SupportChat/SupportChatCurrentPageSanitizer.cs`
- [X] T029 [US2] Add client-side `buildCurrentPageSnapshot` that clones DOM, removes script/style/hidden/password/token-like content and bounds output to 65,536 characters before POST in `Portal/wwwroot/js/script.js`
- [X] T030 [US2] Add bounded current page-session history serialization into `HistoryJson` from existing support-chat messages in `Portal/wwwroot/js/script.js`
- [X] T031 [US2] Integrate server-side sanitized `current_page` and bounded history into provider request `current_page` field and `messages` array in existing `Portal/Services/SupportChat/SupportChatStreamingService.cs`
- [X] T032 [US2] Ensure sanitized current_page metadata logging includes only lengths/truncation/degraded flags in `Portal/Services/SupportChat/SupportChatStreamingService.cs`

**Checkpoint**: US1 and US2 work together; support bot request contains sanitized page context without secrets.

---

## Phase 5: User Story 3 - Secure Integration Failure (Priority: P2)

**Purpose**: user sees recoverable inline error when configuration/provider/stream fails, while logs stay sanitized.

**Independent verification**: fake provider/config failures produce `error` or `interrupted` events; widget shows retryable error; logs exclude raw message, full current_page, raw provider payload and API key.

### Tests / Verification for User History 3

- [X] T033 [P] [US3] Add backend tests for missing `LiteLlm__ApiKey`, invalid `Bot__BaseUrl`, upstream non-2xx, malformed stream, timeout and interrupted stream in `Portal.Tests/SupportChat/FB046_SupportChatRagTests.cs`
- [X] T034 [P] [US3] Add UI tests for provider unavailable and interrupted streaming states with recoverable inline error in `Portal.UiTests/FB-046-support-chat-rag.cs`
- [X] T035 [P] [US3] Add optional real endpoint smoke test gated by `RUN_SUPPORT_BOT_INTEGRATION=true` using `Bot__BaseUrl=http://192.168.0.234:4000` in `Portal.Tests/SupportChat/SupportBotIntegrationTests.cs`

### Implementation of user history 3

- [X] T036 [US3] Map missing/invalid configuration to safe `error` stream event and sanitized logs in `Portal/Services/SupportChat/BotOptionsResolver.cs` and `Portal/Services/SupportChat/SupportChatStreamingService.cs`
- [X] T037 [US3] Map upstream HTTP/network/malformed stream failures to safe `error` events before useful content and sanitized logs in `Portal/Services/SupportChat/SupportBotStreamingClient.cs`
- [X] T038 [US3] Map provider exception after emitted chunks to `interrupted` event without marking partial text as final success in `Portal/Services/SupportChat/SupportChatStreamingService.cs`
- [X] T039 [US3] Update widget error handling to show inline recoverable messages for `error` and `interrupted` events, re-enable input/send, and preserve retry behavior in `Portal/wwwroot/js/script.js`
- [X] T040 [US3] Verify no support-chat message/current_page/provider payload is written to localStorage/sessionStorage or files by support-chat code in `Portal/wwwroot/js/script.js` and `Portal/Services/SupportChat/`

**Checkpoint**: all user stories work independently and together.

---

## Final Phase: Polish and Cross-cutting Concerns

**Appointment**: Final check, diagnosis and closeout backlog features.

- [X] T041 [P] `Portal.UiTests/FB-046-support-chat-rag.cs` and updated support-chat UI tests use `Portal.UiTests/UiBrowserLauncher.cs` and contain no direct `playwright.Chromium.LaunchAsync(...)`
- [X] T042 no-schema/no-persistence impact: `Database/` and `Portal/Data/ApplicationDbContext.cs` have not changed for FB-046; the task does not change files
- [X] T043 Check no forbidden architecture: no browser-to-LiteLLM direct calls, no queues, no new backend service project,no new frontend pipeline and no support-chat DB/file/browser persistence in `Portal/wwwroot/js/script.js`, `Portal/Services/SupportChat/`, `Portal/Controllers/SupportChatController.cs`
- [X] T044 Check `.env.example` coverage and absence of real secrets for `Bot__BaseUrl`, `Bot__Model`, `LiteLlm__ApiKey` in `Portal/.env.example`, `Util/.env.portal.example`, `Portal.Tests/Configuration/EnvConfigurationTests.cs`
- [X] T045 Perform targeted backend tests `dotnet test Portal.Tests/Portal.Tests.csproj --filter "FullyQualifiedName~FB046"|FullyQualifiedName~SupportChat|FullyQualifiedName~SupportBotIntegration"` from repository root and record result in `specs/FB-046-support-chat-rag/quickstart.md`
- [X] T046 Perform optional real endpoint smoke only when `RUN_SUPPORT_BOT_INTEGRATION=true` and required local secrets/network are available; record skipped/pass/fail result in `specs/FB-046-support-chat-rag/quickstart.md`
- [X] T047 `dotnet build Portal.sln` from repository root or record SSDT/dotnet CLI blocker and Visual Studio MSBuild result in `specs/FB-046-support-chat-rag/quickstart.md`
- [X] T048 Check availability of `http://localhost:64921/Chats`; if Portal is not running, raise `docker compose -f Util/docker-compose.yml up --build -d` and record readiness result in `specs/FB-046-support-chat-rag/quickstart.md`
- [X] T049 UI tests `dotnet test Portal.UiTests/Portal.UiTests.csproj --settings Portal.UiTests/portal-ui.local.runsettings --filter "FullyQualifiedName~FB_046_support_chat_rag"` and record result in `specs/FB-046-support-chat-rag/quickstart.md`
- [X] T050 If compose stack is raised only for FB-046 UI tests, stop it with `docker compose -f Util/docker-compose.yml down` and record cleanup in `specs/FB-046-support-chat-rag/quickstart.md`
- [X] T051 Check observability/security: logs contain accepted/context/stream/error/interrupted metadata only and never raw user message, full current page, raw provider payload, API key, tokens, cookies or full request bodies in `Portal/Services/SupportChat/` and ZZXPH1Z
- [X] T052 Check UI manually or via Playwright diagnostics: desktop/mobile lower-left layout, streaming state, completed state,interrupted/error state, keyboard submit, absence of overlap and UILib conformance; record result in `specs/FB-046-support-chat-rag/quickstart.md`
- [X] T053 Update `specs/FB-046-support-chat-rag/quickstart.md` with final executed commands, pass/fail/skipped results, blockers, no-Database/no-env-secret confirmation and optional integration smoke status
- [X] T054 After successful checks, update exactly item `FB-046` in `docs/Feature-Backlog.md` from `[ ]` to `[x]`; if any required verification is blocked, leave `[ ]` and document blocker in `specs/FB-046-support-chat-rag/quickstart.md`

---

## Dependencies and implementation

- **Setup (Phase 1)**: no dependencies
- **Foundational (Phase 2)**: Depends on Setup and blocks user stories
- **US1 Streaming RAG answer (Phase 3)**: dependent on Foundational; delivers core value and is the MVP slice
- **US2 Current page context (Phase 4)**: depends on US1 request/streaming service and enriches the provider request
- **US3 Safe failure handling (Phase 5)**: depends on US1 service/controller/UI stream path and can run partly in parallel with US2 tests
- **Final Phase**: after selected user stories; FB-046 closeout only after required checks

## Parallel execution examples

### Phase 2

- T005, T006, T007 can run in parallel because they create different model/interface/log files.
- T010 and T011 can run after T008 design is clear; they touch env docs/tests and not support service code.

### US1

- T013 and T014 can run in parallel because backend and UI test files differ.
- T017 and T018 can run in parallel after T006 because prompt builder and streaming service request-shaping edits are separate files; T020 then completes service orchestration in the same `SupportChatStreamingService.cs` boundary.
- T022 and T025 can run in parallel after controller/service contract is clear, but T023 depends on T022.

### US2

- T026 and T027 can run in parallel because backend sanitizer tests and Playwright assertions are in different test files.
- T028 and T029 can run in parallel after tests because server/client sanitizers are independent, then T031 integrates both.

### US3

- T033, T034 and T035 can run in parallel because they target backend failure tests, UI failure tests and optional integration tests.
- T036 and T037 can run in parallel after foundational config/client boundaries, then T038 integrates interrupted stream behavior.

## Implementation strategy

### MVP first

1. Complete Phase 1 and Phase 2.
2. Implement US1 as the minimal working value: Portal-only request, support bot `stream=true`, RAG tool payload and incremental widget rendering.
3. Run focused backend/UI checks for US1 before adding `current_page` depth and failure polish.

### Incremental delivery

1. Add US2 sanitized `current_page` and bounded history after the streaming path is stable.
2. Add US3 failure/interrupted handling and optional real endpoint smoke.
3. Finish with env docs, no-DB/no-secret checks, build, backend/UI tests and FB-046 backlog closeout.

## Notes

- Do not add EF migrations or Code First schema workflow.
- Do not add a new UI framework, icon pack, frontend build pipeline, microservice, queue or workflow engine.
- Browser must call Portal only; `Bot__BaseUrl`, `192.168.0.234:4000`, `localhost:4000` and LiteLLM domains must not be called directly from frontend.
- `Bot__BaseUrl` and `Bot__Model` are non-secret bootstrap settings; `LiteLlm__ApiKey` remains server-side secret.
- `current_page` must be sanitized and bounded on both client and server.
- Support-chat messages, `current_page` snapshots and provider payloads are runtime-only and must not be persisted.
- The `FB-046` backlog feature is considered complete only after successful checks, updating the `FB-046` string to `docs/Feature-Backlog.md` on `[x]` and including this change in the final commit.
