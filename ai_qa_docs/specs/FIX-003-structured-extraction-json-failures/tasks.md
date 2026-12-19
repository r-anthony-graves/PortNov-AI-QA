# Tasks: Simple structured extraction falls on the loose JSON from LLM

**Input**: design documents from `/specs/FIX-003-structured-extraction-json-failures/`
**Prerequisites**: plan.md, spec.md, research.md, data-model.md, contracts/

**Tests**: FIX-003 affects backend parsing, prompt behavior, persistence failure path and UI-visible Portal SessionsThe result is therefore mandatory backend tests in `Portal.Tests/ChatAi/StructuredDataCollectionServiceTests.cs` and pre/post Playwright trace in `Portal.UiTests/FIX-003-structured-extraction-json-failures.cs`.

**Observability**: FIX-003 changes diagnostics for parse failures; tasks include checking bounded redacted response-shape preview, error code, technical ids and no full raw LLM response/secrets/excess PII.

**Organization: tasks are grouped by user story so that parsing/state preservation, prompt hardening and diagnostics can be implemented and verified independently after foundation.

## Format: `[ID] [P?] [Story] Description`

- **[P]**: can be executed in parallel if the files are different and there is no dependency
- **[Story]**: user story to which the task relates (`US1`, `US2`, `US3`).
- The description indicates the exact path to the file or document.

## Path Conventions

- **Production ChatAi**: `Portal/Services/ChatAi/`
- **Backend tests**: `Portal.Tests/ChatAi/StructuredDataCollectionServiceTests.cs`
- **UI tests**: `Portal.UiTests/FIX-003-structured-extraction-json-failures.cs`
- **UI browser helper**: `Portal.UiTests/UiBrowserLauncher.cs`
- **Verification record**: `specs/FIX-003-structured-extraction-json-failures/quickstart.md`
- **Bug backlog**: `docs/Bug-Backlog.md`

## Phase 1: Setup (Shared Infrastructure)

**Purpose**: confirm the FIX-003 context and prepare a feature-specific trace without changing production behavior.

- [X] T001 Verify that `specs/FIX-003-structured-extraction-json-failures/spec.md` contains a consistent UI/navigation solution: backend fix without UI workaround and without new navigation/UI patterns.
- [X] T002 Check Constitution Check and source code scope in `specs/FIX-003-structured-extraction-json-failures/plan.md`.
- [X] T003 [P] Check `FIX-003` entry in `docs/Bug-Backlog.md`, communication with `FB-027`, draft status and pre/post UI trace requirement.
- [X] T004 [P] Check that `specs/FIX-003-structured-extraction-json-failures/quickstart.md` contains pre-fix and post-fix UI run commands with filter `FullyQualifiedName~FIX003`.
- [X] T005 [P] Verify that `specs/FIX-003-structured-extraction-json-failures/contracts/simple-extraction-envelope-contract.md` and `contracts/fix003-ui-trace-contract.md` coincide with plan.md solutions.

---

## Phase 2: Foundational (Blocking Prerequisites)

**Purpose**: a mandatory bugfix basis before changing the production code.

**CRITICAL**: `Portal/Services/ChatAi/*.cs` cannot be changed until T006-T010 is complete.

- [X] T006 Add feature-specific Playwright test skeleton/class with `FIX003` in `Portal.UiTests/FIX-003-structured-extraction-json-failures.cs`.
- [X] T007 Implement pre-fix UI diagnostic scenario in `Portal.UiTests/FIX-003-structured-extraction-json-failures.cs`: simple-mode template, public ChatWebApp link, multi-turn short replies, Portal Sessions detail verification.
- [X] T008 Check in `Portal.UiTests/FIX-003-structured-extraction-json-failures.cs` that the browser only runs through `Portal.UiTests/UiBrowserLauncher.cs` and does not run directly `playwright.Chromium.LaunchAsync(...)`.
- [X] T009 Perform readiness check `http://localhost:64921/Chats` and, if necessary, run compose stack on `Util/docker-compose.yml` before pre-fix UI run.
- [X] T010 Run pre-fix UI run `dotnet test Portal.UiTests/Portal.UiTests.csproj --settings Portal.UiTests/portal-ui.local.runsettings --filter FullyQualifiedName~FIX003` and record date, command, expected fail/diagnostic result and artifact path in `specs/FIX-003-structured-extraction-json-failures/quickstart.md`.
- [X] T011 Add failing/backend coverage for markdown/prose-wrapped envelope and balanced object extraction in `Portal.Tests/ChatAi/StructuredDataCollectionServiceTests.cs`.
- [X] T012 Add failing/backend coverage for invalid JSON preservation of previous `BusinessDataJson` and state failure fields in `Portal.Tests/ChatAi/StructuredDataCollectionServiceTests.cs`.
- [X] T013 Add failing/backend coverage for prompt hardening and short-answer context guidance in `Portal.Tests/ChatAi/StructuredDataCollectionServiceTests.cs`.
- [X] T014 Add failing/backend or log assertion coverage for bounded redacted diagnostics without full raw response in `Portal.Tests/ChatAi/StructuredDataCollectionServiceTests.cs`.

**Checkpoint: pre-fix evidence saved, backend tests describe expected FIX-003 behavior, production-code changes can be started.

---

## Phase 3: User Story 1 - Sustainable preservation of simple structured data (Priority: P1)

**Goal**: simple-mode extraction accepts JSON envelope with whitespace/markdown/prose wrapping, updates persisted `BusinessDataJson` and saves previous successful state for failures.

**Independent Test**: `dotnet test Portal.Tests/Portal.Tests.csproj --filter "FullyQualifiedName~StructuredDataCollectionServiceTests"` covers parsing cleanup, balanced object extraction, invalid envelope rejection and previous-state preservation.

### Tests / Verification for User Story 1

- [X] T015 [US1] Update backend tests for accepted provider outputs from `specs/FIX-003-structured-extraction-json-failures/contracts/simple-extraction-envelope-contract.md` to `Portal.Tests/ChatAi/StructuredDataCollectionServiceTests.cs`.
- [X] T016 [ZUS1] Backend tests for rejected provider outputs: top-level array, object without `businessData`, non-object`businessData`, malformed JSON and multiple objects where first object is invalid in `Portal.Tests/ChatAi/StructuredDataCollectionServiceTests.cs`.

### Implementation for User Story 1

- [X] T017 [US1] Implement syntactic response cleanup helper in `Portal/Services/ChatAi/SimplePromptStructuredDataCollector.cs`: trim, markdown fence removal, first balanced top-level JSON object extraction.
- [X] T018 Integrate cleanup before `ParseEnvelope` in `Portal/Services/ChatAi/SimplePromptStructuredDataCollector.cs` without changing business values.
- [X] T019 Save failure behavior in `Portal/Services/ChatAi/SimplePromptStructuredDataCollector.cs`: failed status/error fields update, previous `BusinessDataJson` changed, no raw response persisted.
- [X] T020 [US1] Merge behavior in `Portal/Services/ChatAi/SimplePromptStructuredDataCollector.cs`: non-null values update previous object, null values do not erase existing non-null values.
- [X] T021 [US1] Run targeted backend tests for US1 with `dotnet test Portal.Tests/Portal.Tests.csproj --filter "FullyQualifiedName~StructuredDataCollectionServiceTests"` and record result in `specs/FIX-003-structured-extraction-json-failures/quickstart.md`.

**Checkpoint**: US1 functional path independently passes backend tests.

---

## Phase 4: User Story 2 - Prompt hardening without anchor business values (Priority: P1)

**Goal**: extraction worker receives strict schema-agnostic instructions to return one JSON object, use transcript/context for short answers, and avoid anchor personal examples or universal business schema.

**Independent Test**: backend tests inspect `StructuredDataCollectionPromptBuilder.Build(...)` output for strict JSON-only guidance, transcript/preceding-question guidance, no fixed firstName/phone/email universal schema outside user `Extraction rules`.

### Tests / Verification for User Story 2

- [X] T022 [US2] Add/adjust prompt builder assertions in `Portal.Tests/ChatAi/StructuredDataCollectionServiceTests.cs` for one JSON object only, no markdown/prose/comments/confirmations guidance.
- [X] T023 [US2] Add/adjust prompt builder assertions in `Portal.Tests/ChatAi/StructuredDataCollectionServiceTests.cs` that format examples are schema-agnostic and contain no personal anchor values.
- [X] T024 [US2] Add/adjust prompt builder assertions in `Portal.Tests/ChatAi/StructuredDataCollectionServiceTests.cs` that short-answer guidance references full transcript and immediately preceding assistant question.

### Implementation for User Story 2

- [X] T025 [US2] Update `Portal/Services/ChatAi/StructuredDataCollectionPromptBuilder.cs` to demand one JSON object without markdown, code fences, comments, explanations, confirmations or prose.
- [X] T026 [US2] Update `Portal/Services/ChatAi/StructuredDataCollectionPromptBuilder.cs` to include transcript and immediately preceding assistant question guidance for short client replies.
- [X] T027 [US2] Verify `Portal/Services/ChatAi/StructuredDataCollectionPromptBuilder.cs` does not introduce hardcoded universal business fields or real personal examples outside user-provided `Extraction rules`.
- [X] T028 [US2] Run targeted backend tests for US2 with `dotnet test Portal.Tests/Portal.Tests.csproj --filter "FullyQualifiedName~StructuredDataCollectionServiceTests"` and record result in `specs/FIX-003-structured-extraction-json-failures/quickstart.md`.

**Checkpoint**: US2 prompt behavior independently passes backend tests.

---

## Phase 5: User Story 3 - Diagnostics parse failures without excess PII (Priority: P2)

**Goal**: parse failures are diagnosable through error code, technical ids and bounded redacted response-shape preview in all environments, without full raw response, secrets or excess PII.

**Independent Test**: backend tests or log assertions verify failure log shape, redaction of email/phone-like tokens and absence of full raw provider response.

### Tests / Verification for User Story 3

- [X] T029 [US3] Add/adjust log assertion test for `chat_ai.structured_collection_failed`, `SessionId`, `ClientMessageId`, `ErrorCode` and bounded preview in `Portal.Tests/ChatAi/StructuredDataCollectionServiceTests.cs`.
- [X] T030 [US3] Add/adjust redaction test for email-like and phone-like tokens in diagnostic preview in `Portal.Tests/ChatAi/StructuredDataCollectionServiceTests.cs`.
- [X] T031 [US3] Add/adjust negative assertion that full raw LLM response, provider API key, full prompt and full transcript are not logged in `Portal.Tests/ChatAi/StructuredDataCollectionServiceTests.cs`.

### Implementation for User Story 3

- [X] T032 [US3] Implement bounded redacted response-shape preview helper in `Portal/Services/ChatAi/SimplePromptStructuredDataCollector.cs`.
- [X] T033 [US3] Extend structured failure logging in `Portal/Services/ChatAi/SimplePromptStructuredDataCollector.cs` to include bounded redacted preview plus technical context without full raw response.
- [X] T034 [US3] Add or confirm event naming/constants for structured failure diagnostics in `Portal/Services/ChatAi/ChatAiLogEvents.cs`.
- [X] T035 [US3] Run targeted backend tests for US3 with `dotnet test Portal.Tests/Portal.Tests.csproj --filter "FullyQualifiedName~StructuredDataCollectionServiceTests"` and record result in `specs/FIX-003-structured-extraction-json-failures/quickstart.md`.

**Checkpoint**: US3 diagnostics independently pass backend/log tests.

---

## Final Phase: Polish & Cross-Cutting Concerns

**Purpose**: Final check of bugfix gate, documentation and no side changes.

- [X] T036 Check the absence of schema/EF changes in `Database/`, `Portal/Data/ApplicationDbContext.cs`, and `Portal/Models/ChatSessions/ChatSessionModels.cs`; if changes occur, return them to plan/spec or explicitly issue a Database sync impact.
- [X] T037 Check `.env.example` and confirm to `specs/FIX-003-structured-extraction-json-failures/quickstart.md` that no new env variables have been added.
- [X] T038 Check for secrets, connection strings, provider API keys, full prompts, full transcripts and full raw LLM responses in `Portal/Services/ChatAi/SimplePromptStructuredDataCollector.cs` and `Portal.Tests/ChatAi/StructuredDataCollectionServiceTests.cs`.
- [X] T039 Run `dotnet build Portal.Tests/Portal.Tests.csproj` and record result in `specs/FIX-003-structured-extraction-json-failures/quickstart.md`.
- [X] T040 Run `dotnet build Portal.UiTests/Portal.UiTests.csproj` and record result in `specs/FIX-003-structured-extraction-json-failures/quickstart.md`.
- [X] T041 Perform `dotnet build Portal.sln` if local SSDT/Database tooling supports it; otherwise record the blocker and fallback project builds in `specs/FIX-003-structured-extraction-json-failures/quickstart.md`.
- [X] T042 Check readiness `http://localhost:64921/Chats`; if Portal is not running, raise stack through `Util/docker-compose.yml` before post-fix UI run.
- [X] T043 Perform post-fix UI regression `dotnet test Portal.UiTests/Portal.UiTests.csproj --settings Portal.UiTests/portal-ui.local.runsettings --filter FullyQualifiedName~FIX003` and record pass/diagnostics in `specs/FIX-003-structured-extraction-json-failures/quickstart.md`.
- [X] T044 If the compose stack was run only for UI tests, stop it using `docker compose -f Util/docker-compose.yml down` and record cleanup in `specs/FIX-003-structured-extraction-json-failures/quickstart.md`.
- [X] T045 Check `Portal.UiTests/FIX-003-structured-extraction-json-failures.cs` for no direct `playwright.Chromium.LaunchAsync(...)` and no local override of `PORTAL_UI_HEADLESS` or `PORTAL_UI_BROWSER_CHANNEL`.
- [X] T046 Portal UI conventions impact in `docs/Portal-UI-Conventions.md` and confirm no new tabs, confirmation dialogs, notifications, layout/sidebar/topbar changes were introduced.
- [X] T047 Update `docs/Bug-Backlog.md` status for `FIX-003` only after saved pre/post UI trace, backend tests, observability/security checks and build/schema checks are complete; otherwise leave status with explicit blocker.
- [X] T048 `specs/FIX-003-structured-extraction-json-failures/spec.md`, `plan.md`, `quickstart.md` and `tasks.md` for consistency of filter `FullyQualifiedName~FIX003`, diagnostics policy and no-schema-change statement.

---

## Dependencies & Execution Order

- **Setup (Phase 1)**: no dependencies.
- **Foundational (Phase 2)**: depends on Setup; blocks all production-code work because FIX-003 requires pre-fix UI evidence first.
- **US1 (Phase 3)**: depends on Foundational; provides core parsing and state preservation.
- **US2 (Phase 4)**: depends on Foundational; can run after or alongside US1 implementation if `StructuredDataCollectionPromptBuilder.cs` edits are coordinated.
- **US3 (Phase 5)**: depends on Foundational; should integrate with US1 failure path before final backend test run.
- **Final Phase**: after US1, US2, US3 are complete.

## Parallel Execution Examples

```text
After T006-T010:
- T011, T012, T013, T014 can be drafted in parallel in Portal.Tests/ChatAi/StructuredDataCollectionServiceTests.cs only if edits are coordinated carefully.
- T022-T024 can be prepared while T017-T020 are implemented because prompt builder changes are in Portal/Services/ChatAi/StructuredDataCollectionPromptBuilder.cs.
- T029-T031 can be prepared while T025-T027 are implemented because diagnostics assertions target failure logging.
```

```text
Final verification:
- T039 and T040 can run independently if build agents/terminals are available.
- T036, T037, T038, T045, T046, T048 are independent review tasks over different files/docs.
```

## Implementation Strategy

### MVP First

1. Complete Phase 1.
2. Complete Phase 2 and save pre-fix UI evidence.
3. Complete Phase 3 / US1.
4. Run backend tests for `StructuredDataCollectionServiceTests`.
5. Continue with US2 and US3 before post-fix UI regression.

### Incremental Delivery

1. Establish pre-fix trace.
2. Add backend tests for each story before production code.
3. Implement parsing/state preservation.
4. Harden prompt.
5. Add diagnostics.
6. Run targeted backend tests and post-fix UI trace.

## Notes

- Do not add EF migrations or Code First schema workflow.
- Do not change `Database/` without returning to spec/plan.
- Do not add a new UI framework, icon pack, frontend build pipeline, queue, worker, microservice or provider-specific integration.
- Assistant transcript in Portal UI; `Collected fields` must continue reading persisted `BusinessDataJson`.
- Do not log full raw LLM response, provider secrets, full prompt or full transcript.
- The bug cannot be closed in `docs/Bug-Backlog.md` without stored pre/post UI trace and relevant backend/build/observability checks.
