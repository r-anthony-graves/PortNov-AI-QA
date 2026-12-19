# Feature specification: AI dialog engine

> **SUPERSED BY FB-028 (2026-05-13)**: This document contains historical information.
> Advanced required fields, validation/retry and conditional branches.
> After FB-028, these advanced scripts are removed from the MVP. New features should
> use simple prompt flow (`Dialog instructions` + `Extraction rules`) and
> `ChatSessionStructuredDataState`, not `ChatSessionFieldValues` or branch
> rules.

**Feature Branch**: `FB-008-ai-dialog-engine`
**Created.**: 2026-05-01
**Status**: Ready for Planning
**Input description**: “FB-008: AI dialogue engine. LiteLLM orchestration, tracking mandatory fields, validation loop, criticality retry behavior, conditional branches, completion detection.

## Clarifications

### Session 2026-05-01

- Q: Does FB-008 include the creation/editing of conditional branch rules in Portal UI, or only runtime execution of already saved rules? -> A: Includes Portal UI to configure conditional branch rules in the chat template editor.
- Q: How should the LiteLLM call be executed architecturally: directly from `ChatWebApp` or via ZZXPH1ZZ/backend boundary? `ChatWebApp` does not call LiteLLM directly. The client application sends messages to the server-side chat/orchestration endpoint of the current Solution; the backend module performs prompt construction, validation, state transitions, reading DB-backed settings and calling LiteLLM. In the MVP, this orchestration endpoint is placed in the `Portal` as a separate module/API boundary, designed so that it can later be removed without changing the public contract of `ChatWebApp`.
- Q: Should the client wait for the full LiteLLM response before displaying the AI response? -> A: No. The AI response should be delivered to `ChatWebApp` streamingly as tokens are generated; the backend orchestration boundary should support streaming token relay from LiteLLM to `ChatWebApp` and finalizing transcript/state after the stream is completed.
- Q: Which LiteLLM target should you use to implement and integrate FB-008? -> A: Use `litellm.corp.ltaresearch.com` and the `llama3` model; the API key is provided by the owner for development / testing, must be transmitted through the local secret/environment mechanism and must not be written to tracked markdown, source code, appsettings or seed data.

## Purpose and boundaries

- **Purpose of the user script**: The end client passes a chat, where AI independently conducts a dialogue on the system prompt, collects mandatory fields, validates answers, requests according to retry/criticality rules, activates conditional branches and ends the session after successful data collection.
- **Outside the region**: Download of documents/photo refers to `FB-009`; Portal dashboard for viewing sessions and transcript refers to `FB-010`; hybrid operator mode refers to `FB-011`; email notifications and webhooks for chat events refer to `FB-012` and ZZXPH4Z; export of dialogs refers to ZZXPH5Z; sending links to customers refers to ZZXPH6Z; campaign refers to ZZXPH7Z; AIZXPH8PHXXXXXX outservice is created by AIZ.
- **User roles affected**: End client without registration; authorized user Portal as owner of chat template and settings affecting AI runtime; administrator only for operational diagnostics without a separate UI.
- **BRD compliance**: `docs/Product.Name-BRD.md` Sections 4 “Resolution Review”, 5.0 “General Architectural Requirements”, 5.2.1 “Basic Parameters” in terms of system prompt, mandatory fields, conditional logic and completion message, 5.2.3 “Validation Rules”, 5.3 “Criticality of Fields and Retry Mechanism”, 5.4 “AI Dialogue Engine”, 6.3 US-011 “Chat Passage”, 11 “Assumptions and Dependencies” in part of LiteLLM.
- **backlog correspondence**: `docs/Feature-Backlog.md`, `ZFB-008: AI dialogue engine'.
- **MVP/US market/out-of-scope check**: The feature is included in the MVP for the US market because without AI runtime chat, only transcript capture remains and does not fulfill the main value of the product - collecting structured data through a single link. Ficha does not add out-of-scope elements of BRD: team accounts, native app, formal SLA, direct billing, AI scoring/ranking or HIPAA-ready workflow.

## UI, navigation and coordination * (required for UI changes) *

- **Pages affected**: The existing public chat page in `ChatWebApp` receives real AI responses, streaming token rendering, states expectations, completion state and recoverable error state. Portal chat template editor gets UI conditional branches settings within the existing template editing context.
- **Shapes affected**: The existing message composer in `ChatWebApp` remains the main input of the client; the Portal editor receives the form / repeatable block branch rules: source field, condition operator, value / pattern of conditions, dependent mandatory field or group of fields, application order, active flag.
- **Affected tables/lists**: The Portal editor adds a list of conditional branch rules for the current template; viewing runtime collected by fields/transcript by the owner refers to `FB-010`.
- **Changes to sidebar/topbar/breadcrumbs/profile/search**: Nope.
- **UI alternatives that require harmonization**: No; the owner chose to enable Portal UI conditional branches settings in FB-008.
- **Selected and agreed decision**: Q1=B - FB-008 adds Portal UI to create/edit conditional branch rules in an existing chat template editor.
- **Component style**: `ChatWebApp` continues to use its own lightweight responsive layout from FB-007; Portal branch rules UI use existing `_Layout`, `_Navigation`, `_TopNavbar`, Bootstrap/INSPINIAZ `ibox`, template tabs and Font Awesome dependencies without new frontends.
- **Portal UI Conventions**: branch rules are hosted as tab/section inside chat template editor according to `docs/Portal-UI-Conventions.md` standard; save/error messages use shared notification stack; deletion/deactivate rule use shared confirmation dialog, not native ZZXPH1ZZ/ZZXPH2ZZ.

## User scripts and check *(required)*

### User Story 1 – AI Conversations and Replies (Priority: P1)

The end client sends a message in a public chat, the AI responds based on the system prompt, transcript history and chat template settings, and the `ChatWebApp` displays the response streamingly as tokens are generated while the system retains replicas and an intermediate data collection state.

**Why is this a priority?**: This is the main MVP transition from static acknowledgement from FB-007 to real AI-led data collection.

**Independent verification**: The tester opens an active link, sends a message, sees an AI reply, and message records and session processing state appear in the database without registering the client.

**Acceptance scenarios**:

1. **Dano.** active chat session with chat template and system prompt, ** when** the client sends a message, **then** the system saves the client message, calls AI orchestration and shows the AI response in transcript.
2. **Dano.** AI provider responds successfully and supports streaming, ** when** backend receives the first response tokens, ** then** `ChatWebApp` starts displaying AI reply before generating a full response.
3. **Dano.** The AI provider is temporarily unavailable, ** when** the client sends a message, ** then** the client sees the recoverable error/try-again state, and the full text of his message is not lost or duplicated.
4. **Dano.** The streaming AI response ended successfully, ** when** backend receives the final termination signal, **then** the full AI message is saved with the correct sender role/order and displayed to the client as a completed replica without refresh.

---

### User Story 2 - Collection and validation of mandatory fields (Priority: P1)

AI monitors the mandatory chat template fields, extracts values from client responses, validates the format and continues the dialogue until the data is collected or the retry/criticality. rules are exhausted.

**Why is this a priority?**: The structured data collection is the core business value of Product.Name.

**Independent verification**: For template with email, phone and numeric fields, the client enters valid and invalid values; the system fixes collected/invalid/skipped states according to the field rules.

**Acceptance scenarios**:

1. **Dano.** mandatory field with validation type `email`, ** when** the client enters an incorrect email, **then** AI again asks to correct the value taking into account failure hint/example.
2. **Dano.** a mandatory field with validation type `US phone`, ** when** the client enters a valid US number, **then** the system stores the value as collected and proceeds to the next required field or branch.
3. **Dano.** several mandatory fields with a given order, ** when** the client responds in free text, ** then** the system can extract one or more values and mark only the confirmed/valid fields as collected.

---

### User Story 3 - Retry Behavior (Priority: P1)

AI distinguishes between value failure and format error by using retry on invalid separately from criticality-level attempts.

**Why is this a priority?**: BRD clearly shares the persistence of field collection and format validation; breaking these rules changes user experience and data completeness.

**Independent verification**: Template contains the Mandatory, High, Medium and Low fields; the client refuses to respond or enters invalid values, and the system meets the expected number of attempts.

**Acceptance scenarios**:

1. **Dano.** The Mandatory field, ** when** the client doesn't give a value, **then** the AI doesn't complete the chat and continues to demand the field without limiting attempts.
2. **Dano.** High field, ** when * the client misses the value four times, ** then * the system marks the field as skipped and continues the dialogue.
3. **Dano.** field with `retry_on_invalid = 2`, ** when ** client twice enters invalid format, ** then ** further behavior is determined by criticality: Mandatory continues to require the correct value, other levels can fix invalid/skipped state and move on.

---

### User Story 4 - Conditional branches and chat termination (Priority: P2)

The authorized user configures the conditional branch rules in the Portal, and the AI runtime activates additional questions based on the values already collected and ends the session when all applicable mandatory fields are processed according to the rules.

**Why is this a priority?**: Conditional branches and completion detection make the dialogue adaptive and allow you not to ask unnecessary questions.

**Independent verification**: The owner creates a branch rule in the chat template editor; for template with branch rule, the tester gives a response that activates the dependent field; then the dialog passes to the completion message and the session completed state.

**Acceptance scenarios**:

1. **Dano.** The owner edits his chat template, ** when** he adds branch rule with the source field, condition and dependent field, **then** the rule is saved and displayed when the editor is reopened.
2. **Dano.** branch rule activates an additional field at a certain value, ** when** the client gives such a value, ** then** AI includes the dependent field in the data collection plan.
3. **Dano.** branch condition is not executed, ** when** the client is dialogged, ** then** dependent fields are not required for completion.
4. **Dano.** All applicable mandatory fields are collected, skipped or invalid according to criticality/retry rules, ** when** AI determines completion, **then** the system marks the session completed and sends a message completion to the client.

### Border cases

- The AI provider timeout, rate limit, invalid response or unavailability of LiteLLM must result in a recoverable client state without loss of transcript.
- A streaming connection break between the backend and `ChatWebApp` should show the recoverable interrupted-response state; the backend should not mark the partial AI response as the final completed response without an explicit completion signal.
- Resending a message during pending AI response should not run parallel competing orchestration runs for one session if it violates the order.
- AI response should not replace server-side validation: all field values should be checked by deterministic system rules.
- Prompt injection by the end customer must not disclose owner id, internal settings, password metadata, secrets or raw orchestration instructions beyond a permissible public response.
- The Mandatory field should not be marked completed if the value is missing or has not passed the required validation.
- Optional branch fields should not block completion if the branch condition is not activated.
- Completion should not be re-started when refreshing or re-delivering the last message.
- Transcript may contain PII; full client messages and extracted values must not be included in structured logs.
- If the chat link is deactivated after the session starts, further messages are blocked according to the FB-007 rule, and AI orchestration does not start.

## Requirements * (required)*

### Functional requirements

- **FR-001**: `ChatWebApp` MUST replace the static acknowledgement from FB-007 with the AI-driven response flow for active sessions where link/session allow further messages.
- **FR-002: The system MUST use LiteLLM-compatible orchestration boundary to send prompt, transcript context, template settings and field collection state to AI runtime.
- **FR-002a**: `ChatWebApp` MUST NOT send LiteLLM requests directly; all AI provider calls server-side via Portal-hosted orchestration API/module of the current Solution.
- **FR-002b**: Portal-hosted orchestration boundary MUST be separated by the DTOs/service layer from Razor/MVC models so that it can be transferred to a separate application in the future without changing the public contract `ChatWebApp`.
- **FR-002c**: Portal-hosted orchestration boundary MUST support streaming token relay from LiteLLM to `ChatWebApp`; endpoint must not wait to generate a full response before sending the first AI tokens to the client.
- **FR-002d**: `ChatWebApp` MUST display AI reply incrementally as streamed tokens are received and explicitly translate the replica to a completed state after the final backend completion event.
- **FR-003**: AI orchestration MUST take into account system prompt, initiator/opening-message context, completion message, required fields, validation settings, criticality and retry on invalid from chat template.
- **FR-004**: The system MUST store every received client message and every AI response in transcript with stable order, sender role, timestamps and session reference.
- **FR-004a**: The system MUST store the AI message as the final transcript record only after the streaming response has been successfully completed or store the partial/interrupted state separately so that the partial response is not considered completed AI reply.
- **FR-005: The system MUST store the collection state of each applicable required field: pending, collected, invalid, skipped, not applicable or equivalent states.
- **FR-006: The system MUST extract candidate field values from client messages and store only server-validated values as collected.
- **FR-007**: The system MUST support validation types from ZZXPH0ZZ/BRD: none/free text, email, US phone, date, number, integer, boolean yes/no and custom regex.
- **FR-008**: The system MUST use ZZXPH0ZZ/example when re-querying a value after the invalid format.
- **FR-009**: The system MUST separate retry on invalid for format error and criticality attempts for unprovided/missed value.
- **FR-010**: System MUST apply criticality levels from BRD: Mandatory - no limit to valid value, High - 4 attempts, Medium - 2 attempts, Low - 1 attempt.
- **FR-011**: The system shall activate conditional branch fields only when the relevant condition is met and take them into account in completion detection.
- **FR-011a**: Portal MUST allow the template owner to create, edit, disable and delete conditional branch rules for their chat templates.
- **FR-011b**: Conditional branch rule MUST specify the original required field, condition operator, value/comparison pattern, dependent required field or group of fields, application order and active state.
- **FR-011c**: Portal MUST validate branch rule server-side: source and dependent fields belong to the same template, the rule does not create an obvious dependency cycle, condition value corresponds to the selected operator and validation type where applicable.
- **FR-012**: The system MUST mark the session completed only after processing all applicable required fields according to validation, retry and criticality rules.
- **FR-013**: After completion, the system MUST send a configured completion message to the client with a secure substitution of the supported variables.
- **FR-014**: The system MUST prevent a repeat completion side effect at refresh, duplicate submit or retry of the last request.
- **FR-015**: The system MUST show the client pending AI state, streaming AI reply, successful finalized AI reply, validation guidance and recoverable error/interrupted-stream state in the existing chat UI.
- **FR-016**: The system MUST leave attachments, operator pause/manual messages, Portal session dashboard, exports/actions, campaigns and scoring/ranking outside FB-008.
- **FR-017**: Business-managed AI provider/model settings, retry limits provider calls, token/message caps and related runtime settings MUST be stored in a shared MS SQL database, not in a YAML/JSON/static configuration.
- **FR-018**: The system MUST have server-side guardrails so that raw secret values, connection strings, password hashes, owner of private data and internal diagnostic details do not fall into AI prompt or public response.
- **FR-019**: For the implementation and integration testing of FB-008, the system MUST support LiteLLM endpoint `litellm.corp.ltaresearch.com` with the `llama3` model.
- **FR-020**: API key for LiteLLM test target MUST come from local secret/environment mechanism; raw key must not be stored in tracked files, database seed/settings, UI output or structured logs.

### Authorization and security

- **AUTH-001**: End client continues to work without ASP.NET Core Identity login and does not access Portal account/session.
- **AUTH-002**: AI message submit/state-changing handlers in `ChatWebApp` require antiforgery or equivalent framework-approved protection for public session context.
- **AUTH-003**: Session ownership is inherited from the chat template owner; the end client cannot select owner/template through message entry.
- **AUTH-004**: Protected/admin behavior should use Identity roles/policies. to configure AI provider settings if it already exists or will be affected.
- **AUTH-005**: Prompt construction and logging shall not disclose secrets, password values/hashes, owner private identifiers, raw provider keys or full PII-heavy transcript/extracted values in structured logs.
- **AUTH-006: AI output is considered untrusted: completion state, collected field state and validation results are supported by server-side logic, not just model text.
- **AUTH-007**: Conditional branch rules can only be managed by an authenticated chat template owner; direct URLs to someone else's templates/rules must not disclose data.
- **AUTH-008**: All POST/state-changing actions for branch rules require antiforgery validation and server-side authorization/validation.

### Data and models

- **Substances**: `ChatSession` receives or uses the AI state processing/completion; `ChatMessage` stores AI/client transcript; `ChatSessionFieldValue` or equivalent entity stores the field state/value/attempt counters/validation required template field result; `ChatSessionAiRun` or equivalent ZZXPH9Z entity stores the provider call, status timings, ZZXPH10Z metadata without secrets; ZZXPH11Z stores the conditions and dependent fields required for template field.
- **Changes to ApplicationDbContext/EF Core models**: Expand FB-007 runtime models for AI state, field collection state, retry counters, completion state and AI run metadata; add conditional branch rules models and links to required fields template.
- **Source of business data**: a common MS SQL database via a consistent runtime data access; `Portal` and `ChatWebApp` use a single database according to BRD.
- **Business settings/tariffs/limits**: AI provider/model settings, provider call retry policy, max AI context/message caps, max session messages and completion/runtime thresholds should be stored in the database; for dev/test target provider base URL - `litellm.corp.ltaresearch.com`, default - ZZXPH1Z; tariff limits apply to messages/sessions where they are already defined by previous features.
- **File configuration**: Only bootstrap/secret/environment configuration is allowed, e.g. LiteLLM API key via user secrets/environmental variables; business rules, provider base URL and model selection are not stored in appsettings as a source of truth.

### Architectural boundary of AI orchestration

- **Client's query path**: `ChatWebApp` accepts the end client input and only addresses the server-side chat/orchestration endpoint of the current Solution; there are no direct browser/server calls from `ChatWebApp` to LiteLLM.
- **Portal-hosted module**: The MVP orchestration endpoint is hosted in `Portal` as a separate backend/API module, similar to the modular link resolution boundary of ZZXPH1ZZ/ZZXPH2ZZ, but without a new application or microservice.
- **Responsibility of the backend module**: download session/template/settings from the general MS SQL database, build a secure prompt/context, call LiteLLM to streaming mode, toss to `ChatWebApp` as it is generated, disassemble the final response, perform server-side validation, update the field state/completion state and return/complete the secure UI-result.
- **Streaming contract**: The contract between `ChatWebApp` and the backend must distinguish between token/chunk events, final completion event, validation/state update events and recoverable error/interrupted events; specific transport is selected on planning, but streaming behavior is mandatory.
- **Dev/test LiteLLM target**: `litellm.corp.ltaresearch.com` with the `llama3` model is used for implementation and integration testing; the access key is transmitted to the backend module only through the local secret/environment mechanism and is deleted after development/testing is completed.
- **Cause of the boundary**: provider secrets, DB-backed model/provider settings, prompt guardrails, validation rules, ownership/session state and structured logging must remain under backend control; `ChatWebApp` is not a trusted boundary for AI provider credentials or state transitions.
- **Future allocation**: The contracts/DTOs/service interfaces must be separated from the Razor Pages/MVC view models so that the AI orchestration can later be placed in a separate backend without changing the public behavior of `ChatWebApp`.

### Database and Database Project

- **Affected Database Project Objects**: tables/columns for session AI state, collected field values, retry counters, completion metadata, AI run audit/status; tables/constraints for conditional branch rules and links with required fields; settings rows/tables for AI runtime settings if not available.
- **Expected schema diff**: add runtime storage field collection/completion and AI run metadata, as well as branch-rule objects for chat templates, without changing the semantics of existing link/template/session/message tables without explicit approval.
- **Transfer/backfill/cleanup of data**: existing FB-007 sessions receive default AI state ZZXPH0ZZ/equivalent; backfill extracted values are not required.
- **Risks of deleting/changing existing data**: low at additive schema diff; the main risk is incorrect change of existing transcript/session completion semantics or loss of order/idempotency with AI retries.
- **Remote target database for sync**: use the same remote target and controlled schema compare/sync workflow as for FB-004..FB-007 when running remote sync.
- **Checking plan after schema sync**: Check for new objects, foreign keys/indexes/constraints, settings rows for AI runtime, default state for existing sessions, insert/update/select smoke for field values, AI run status, branch rule create/update/delete and completion transition; confirm no EF migrations.

## Observations and errors

- **Logated events**: AI orchestration requested/stream_started/stream_completed/stream_interrupted/failed, provider timeout/rate limit, validation success/failure by field id/type without raw value, field collected/skipped/invalid, criticality retry exhausted, activated/skipped, session completed, completion duplicated, prompt guardrail suppressed violation, unexpected state session.
- **User errors**: chat UI shows typing/pending state, streaming AI reply, validation guidance in dialog language, recoverable provider/stream error with retry action, safe unavailable state when blocking link/session; stack traces/provider details are not shown.
- **Developer/operational errors**: LiteLLM/API/streaming failures, invalid provider settings, invalid/missing API key, malformed AI response, database save/concurrency errors, missing template settings and branch-rule inconsistencies are logged through Serilog with correlation/session context but no secrets, provider keys, full transcript body and PII-heavy extracted values.

## Success criteria * (required)*

### Measurable results

- **SC-001**: In 95% of local test dialogs with the available AI provider, the client sees the first streamed tokens AI reply within 3 seconds of sending the message and does not wait for the generation of a full response.
- **SC-002**: 100% supported validation types from FB-005 give the expected pass/fail result at valid and invalid reference values.
- **SC-003**: For Mandatory fields, 100% of test dialogs are not completed until the field has been received and passed the required validation.
- **SC-004**: For High/Medium/Low fields, the system complies with configured criticality attempts from BRD in 100% backend tests.
- **SC-005**: In a test template with a minimum of 3 required fields, the system stores a collected/skipped/invalid state for each applicable field and completion state for the session.
- **SC-006**: The template owner can create a conditional branch rule in Portal editor in less than 2 minutes, and in the test template with activated/deactivated paths completion is determined correctly in both ways.
- **SC-007**: 100% provider failures in test-covered scenarios give a recoverable client state without duplicate transcript messages and without repeated completion side effect.
- **SC-008**: Structured logs for AI flow do not contain provider secrets, password values/hashes or full transcript body.
- **SC-009**: Schema sync adds only FB-008 objects and does not modify existing FB-001 tables without explicit consent.
- **SC-010**: 100% of streaming interruption scripts do not store partial AI response as finalized completed message and show the client the recoverable interrupted-response state.
- **SC-011**: The integration test dialogue with `litellm.corp.ltaresearch.com` and the `llama3` model receives streamed AI tokens and completes the response without saving the API key to tracked files or structured logs.

## Verification plan

- **Minimum local inspection**: `dotnet build ChatWebApp/ChatWebApp.csproj --no-restore`, `dotnet build Portal/Portal.csproj --no-restore`; complete `dotnet build Portal.sln` with SSDT tooling for `Database.sqlproj`.
- **Backend checks**: tests for LiteLLM orchestration boundary, prohibition of direct LiteLLM calls from `ChatWebApp`, streaming token relay, stream completion/interruption handling, integration path to ZZXPH1ZZ/ZZXPH2ZZ if there is a local test API key, prompt/contextZ construction guardrails, AI parsing field, extraction state, validation types, retry on invalid, criticality attempts, branch rule ZZXPH6Z, activation, ZZZPH7ZZ provider failure handling, completion transcript and response no AI.
- **UI checks**: Update/add Playwright UI tests in `Portal.UiTests` for `ChatWebApp`: pending AI state, incremental streaming AI reply before full completion, successful finalized AI reply, validation retry guidance, completion message, provider/stream recoverable error, mobile/desktopZ no-overlap/scroll behavior; for Portal branch rules UI add editor tests tab/form/error/save/deleteZ for ZZXPH2Z states.
- **Launching UI tests**: check the `GET http://localhost:64921/Chats`; if the Portal is not running, raise the `docker compose -f Util/docker-compose.yml up --build -d` stack, wait for the `/Chats`, run the `dotnet test Portal.UiTests/Portal.UiTests.csproj --settings Portal.UiTests/portal-ui.local.runsettings --filter <filter>`, then stop the compose stack if it was raised only for the test.
- **Database checks**: schema text checks for AI state/field value/AI run/branch rule objects, constraints/indexes/settings; schema compare/sync plan for agreed remote database; local smoke insert/update/select for fieldcycle state, retry counters, branch rules, AI life transition and completion; check for the absence of EF migrations.

## Assumptions

- FB-008 relies on completed FB-005, FB-006 and FB-007: chat template settings, required field validation/criticality metadata, public links, password gate, client sessions and transcript already exist.
- LiteLLM is used as provider orchestration boundary; the specific model and provider selection are runtime settings from the database, and the vendor's secrets are transmitted through the agreed secret/environment mechanism.
- LiteLLM calls are performed only by the current Solution backend module; `ChatWebApp` does not store or receive provider credentials or manage AI state transitions directly.
- LiteLLM provider/configuration for FB-008 must support streaming responses; if a particular provider does not temporarily support streaming, this is considered a degraded/error path for a given feature, and not a normal waiting mode for a full response.
- For the current development/integration cycle, the owner provided a temporary LiteLLM API key; it is used only locally through the secret/environment mechanism and must be removed after development and integration testing is completed.
- In MVP, AI helps extract meanings and formulate questions, but server-side validation and state transitions remain the source of truth.
- Completion message is stored in chat template and sent to the client at completion; email/webhook delivery for the `Chat Completed` event does not run to ZZXPH1ZZ/ZZXPH2ZZ, and dialog export refers to FB-036.
- The end client remains anonymous and is only associated with the public session/browser context.
- The AI scoring/ranking responses are not implemented in FB-008, as BRD classifies this as an out-of-scope MVP.
