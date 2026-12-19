# Feature specification: Incremental collection of structured data

> **SUPERSEDED BY FB-028 (2026-05-13)**: simple LLM-assisted business JSON
> collection remains relevant, but advanced required fields and
> `ChatSessionFieldValues` removed from MVP. New features should be based only on
> Simple prompt flow and `ChatSessionStructuredDataState`.

**Feature Branch**: `FB-027-incremental-structured-data`  
**Created.**: 2026-05-11  
**Status**: Draft  
**Input description**: “ZFB-027: Incremental collection of structured data. Use detailed inputDescription and analysis from `specs/FB-027-incremental-structured-data/FB-027-incremental-structured-data-specify-input.md`: update structured data after each client message, separate runtime collectionSupport simple LLM-assisted extraction and advanced required fields through a singlecollection entrypoint, do not contaminate user business JSON with service fields.

## Purpose and boundaries

- **Purpose of the user script**: the owner of the chat template must receive the relevant structured data collected in theAI must use the current collection state for the next response and notAsk for data already collected.
- **Outside the region**: new external API/export/webhook for structured data, sidebar/topbar/navigation change, separate visible extractionprompt textarea, replace advanced required fields with prompt-only logic, change the rules of completion actions,Automatic termination of the session on the internal `isComplete` only, storage of raw transcript or PII-heavy extracted dataLog, EF migrations.
- **User roles affected**: Authorized Portal user as chat template owner and future user of collected dataData; end client of ChatWebApp as the source of messages; administrator/developer only for secure diagnosis.
- **BRD compliance**: `docs/Product.Name-BRD.md`, Sections 1 Brief Summary, 2 Description of the Problem, 3.1 Main User, 4 Review5.0 General architectural requirements, 5.2.1 Basic parameters, 5.2.3 Validation rules, 5.3 Criticalityfields", 5.4 "AI dialogue engine", 5.6 "Action upon completion", 6.2 US-003/US-004/US-005, 6.3 US-011 and 6.5 US-018/US-019.
- **backlog correspondence**: `docs/Feature-Backlog.md`, item `ZFB-027: Incremental Structured Data Collection'; input analysis and requirements: `specs/FB-027-incremental-structured-data/FB-027-incremental-structured-data-specify-input.md`.
- **Bug Backlog Compliance**: It doesn't apply.
- **MVP/US market/out-of-scope check**: the feature is included in the MVP for the US market, as it enhances the core value of the Product.Name - AI-collectionstructured data through a link. Default prompt and examples must remain business-facing Englishphone/date/USD examples. Ficha does not add out-of-scope BRD elements: team accounts, native mobile app, direct billing,formal SLA, Google Calendar integration, AI scoring or HIPAA workflow.

## Clarifications

### Session 2026-05-11

- Q: What is a simple-mode current state other than pure business JSON? A: Persist clean `businessData` plus minimal metadata: `missingFields`, `isComplete`, status/error/timestamps; `nextQuestion` does not persist.
- Q: How to store simple-mode current structured state? A: In a separate table with one current entry per session.
- Q: How to count progress for simple-mode `Collected fields` if schema can be best-effort? A: Showing Simple ProgressExplicit JSON shape or persisted `missingFields`; otherwise show unknown/empty progress.
- Q: What to do in FB-027 if LLM puts service fields inside `businessData`? A: Nothing special about FB-027; if the problem is real, make a separate follow-up/fix.

## UI, navigation and coordination * (required for UI changes) *

- **Pages affected**: existing ChatWebApp runtime pages and Portal session/template flows are affected only through runtime behavior; no new Portal pages are added.
- **Shapes affected**: The chat template form does not receive a new visible extraction textarea; the existing system prompt with sections `### Dialog instructions ###` and `### Extraction rules ###` is stored as a user source of simple-mode rules.
- **Affected tables/lists**: New visible tables/lists are not added to FB-027. Existing `Collected fields` block in PortalSessions now only read strict `ChatSessionFieldValues`; after FB-027, it should show advanced `ChatSessionFieldValues` for advancedSessions and current simple business JSON for simple sessions, without mixing these mechanisms in a single line or showinginternal metadata.
- **Changes to sidebar/topbar/breadcrumbs/profile/search**: Nope.
- **UI alternatives that require harmonization**: No; the input explicitly excludes the new visible extraction prompt textarea and navigation changes.
- **Selected and agreed decision**: UI remains in existing surface areas; FB-027 changes runtime collectionbehavior, default simple prompt guidance and backend/session data state. `Collected fields` becomes mode-dependent read-onlypresentation: advanced sessions display validated required field values from `ChatSessionFieldValues`, simple sessions displayCurrent business JSON from the new simple structured state. New tabs, drawers, modals, menu entries and navigationChanges are not added.
- **Component style**: if existing views need to be adjusted to display current structured data, save`_Layout`, `_Navigation`, `_TopNavbar`, Bootstrap/INSPINIA `ibox`, existing tabs and Font Awesome, without new frontend frameworks.
- **Portal UI Conventions**: `docs/Portal-UI-Conventions.md` is complied with; tabs, confirmation dialog and notifications are unchanged. If runtime/saveError becomes visible in Portal, use standard notification stack, not native ZZXPH1ZZ/ZZXPH2ZZ.

## User scripts and check *(required)*

### User Story 1 - Simple mode saves business JSON after each message (Priority: P1)

The chat template owner sets the `Extraction rules` JSON shape for a simple chat. The end customer sends a message with the right ones.facts. The system updates the current business JSON until the next AI response, even if the entire dialog has not yet been completed.

**Why is this a priority?**: This is the main defect of current behavior: simple mode receives JSON only through a post-completion summary, and the current collection state is unavailable and unreliable.

**Independent verification**: create a simple template with JSON shape `{ "firstName": null, "lastName": null }`, send a client message "My name is"John Smith, verify that current structured business data contains `firstName = John` and `lastName = Smith` before completion and before callfinal summary.

**Acceptance scenarios**:

1. **Dano.** simple template with `Extraction rules` setting `firstName` and `lastName`, ** when** client writes "My name is John Smith,"**The system then stores the current business JSON with `firstName = "John"` and `lastName = "Smith"` until the next assistant response.
2. **Dano.** The client writes "I am John" and the surname is not yet known, ** when** the collection is completed successfully, ** then** business JSON saves `firstName = "John"` and `lastName = null`, and the missing state remains internal metadata.
3. **Dano.** previously saved by `firstName = "John"`, ** when** the next client message does not contain new data or the provider returned**Then the previously found value is not erased without an explicit correction in transcript.

---

### User Story 2 - Advanced mode updates strict required fields (Priority: P1)

The owner includes advanced mode and configures the required fields. During the dialog, the system updates `ChatSessionFieldValues` through strictfield definitions and backend validation, and prompt instructions cannot replace required fields as the source of truth.

**Why is this a priority?**: Advanced mode is needed for deterministic collection and validation loop; FB-027 should improve it without blurring strict semantics.

**Independent verification**: create advanced template with required fields `first_name` and `last_name`, send "John Smith",Check that valid values are stored in `ChatSessionFieldValues`, and candidates from LLM or heuristic are server-sidevalidation before persistence.

**Acceptance scenarios**:

1. **Dano.** advanced mode is enabled and required fields are specified, ** when** client message contains the values of these fields, ** then** the system updates the corresponding `ChatSessionFieldValues` after backend validation.
2. **Dano.** prompt asks to collect another JSON shape, and the required fields are specified by `first_name` and `last_name`, **when** advanced mode is enabled, **then** strict required fields have priority for collection state.
3. **Dano.** candidate value does not pass validation field rule, ** when** collection processes the message, **then**The value is not stored as accepted field value and the validation/missing state remains available for the next prompt.

---

### User Story 3 - Business JSON is not contaminated with runtime metadata (Priority: P1)

A custom structured JSON must contain only the extraction rules business field. Runtime metadata, like,Missing fields, next question and readiness signal used by orchestration internallyJSON.

**Why is this a priority?**: A pure JSON is required for future email/webhook notification scripts, dialog exports, and user trust in collected data.

**Independent verification**: simulate extraction result with `businessData`, `missingFields`, `nextQuestion`, `isComplete` and verify that persisted/displayed user business JSON contains only requested business fields.

**Acceptance scenarios**:

1. **Dano.** simple extraction returns the internal envelope, ** when** state is saved, ** then** `missingFields`, `nextQuestion`, `isComplete`, diagnostics and confidence scores do not appear inside the user business JSON.
2. **Dano.** provider mistakenly added service fields to `businessData`, ** when** it appears in a real-world scenario,**Then ** this is considered a known deferred risk and is issued by a separate follow-up/fix outside the mandatory scope of FB-027.
3. **Dano.** internal `isComplete = true`, ** when** session has not yet passed the agreed completion flow, ** then** session status is not automatically translated to completed only because of this readiness signal.

---

### User Story 4 - Current state affects the next assistant response (Priority: P2)

After the structured state update, the system transmits assistant prompt current business data, missing metadata, and completion readiness so that the AI can ask the following exact question.

**Why is this a priority?**: without this collection state is maintained, but does not improve the dialogue; the client may still receive repeated questions.

**Independent verification**: Start a simple chat, collect only `firstName`, check the prompt of the next assistant response and the model’s response: AI should know that the name has already been collected, and focus on the last names.

**Acceptance scenarios**:

1. **Dano.** current state contains `firstName = "John"` and missing `lastName`, ** when the next assistant prompt is built, **then**prompt includes current structured state and missing metadata without full raw business JSON in logs.
2. **Dano.** The current state already contains the field value, ** when ** the assistant forms a follow-up, **then ** it should not ask the same value again unless the transcript contradicts the saved state.

---

### User Story 5 - Safe Failure does not break dialogue or delete state (Priority: P2)

If the LLM extraction returned malformed JSON, the provider is not available or the response does not match the internal envelope.The client dialogue should continue, the transcript should remain the source of truth, and the previous successful structuredThe state must not be erased.

**Why is this a priority?**: AI output provider is untrusted; an extraction failure should not turn into data loss or dialogue stoppage.

**Independent verification**: return malformed JSON from the fake provider after the saved state, check for safe failure, save the previous business JSON and continue orchestration.

**Acceptance scenarios**:

1. **Dano.** previous business JSON is already saved, ** when** provider returns invalid JSON, **then** the system savesprevious state, logs safe failure without PII and continues to build an assistant response on the available transcript/state.
2. **Dano.** provider unavailable or timeout, ** when** collection step ends in error, **then** client messageThe error does not lose transcript, and the error does not reveal the provider details to the end client.

### Border cases

- `Extraction rules` does not contain explicit JSON shape: simple mode performs best-effort extraction, but the result is considered less stable; default prompt should show the recommended clean business JSON shape.
- For simple sessions without explicit JSON shape and without persistent reliable `missingFields` Portal list should not output accurate collected/required progress, even if `businessData` contains non-null keys.
- `Extraction rules` contain JSON shape with scalar `null` values and arrays: unknown scalar values must remain `null`, arrays must contain only confirmed short elements.
- Client message corrects previously collected value: the current state should only be updated with explicit evidence in transcript.
- Provider returns markdown, non-JSON text or envelope without `businessData`: the result is validated and should notIt remains a successful current state. Service fields inside `businessData` do not receive a separate strip/reject policy.FB-027 and remain deferred risk until actual playback.
- Advanced mode is enabled, but required fields are empty: collection does not create fake fields and does not fall.
- Advanced required field validation rejects candidate: value is not stored as accepted, missing/invalid metadata remains the internal prompt context.
- The collection step is executed after saving the client message and before building the assistant prompt; if the order is broken, the AI can repeat the questions already collected.
- Concurrent/retried client message handling must not duplicate field values, erase current state or violate transcript ordering.
- Structured logs must not contain raw transcript, full business JSON, contact details, secrets, provider keys, password values or PII-heavy extracted data.

## Requirements * (required)*

### Functional requirements

- **FR-001: The system MUST have a separate runtime structured data collection mechanism other than the final `GenerateSummaryAsync` and use it for the current collection state.
- **FR-002**: Collection MUST start after each client message is saved and the next assistant prompt is built.
- **FR-003**: Collection MUST have a single orchestration entrypoint for simple and advanced modes, selecting a strategy based on the chat template state.
- **FR-004**: Simple mode MUST use LLM-assisted extraction based on transcript, `Extraction rules` and previous successful business JSON.
- **FR-005**: Simple mode MUST return and save user-facing business JSON separately from internal metadata.
- **FR-006**: Simple mode MUST merge a new extraction state from a previous business JSON and retain previously known values unless the transcript explicitly corrects them.
- **FR-007: Simple mode MUST validate the provider response as JSON and check the expected top-level internal envelope structure before saving the result.
- **FR-008**: User business JSON MUST NOT intentionally enrich `missingFields`, `nextQuestion`, `isComplete`, diagnostics, confidencescores or other runtime/service fields; separate strip/reject policy for service-field contamination within `businessData` does notIt is included in the mandatory scope FB-027.
- **FR-009**: If the provider response is invalid, malformed, unavailable or unsafe, the system MUST retain the previous successful structured state and continue the dialogue without deleting transcript.
- **FR-010**: Advanced mode MUST use `ChatTemplateRequiredFields` as a collection state target structure.
- **FR-011**: Advanced mode MUST retain accepted field values in `ChatSessionFieldValues` only after backend validation.
- **FR-012**: Advanced mode CAN use LLM-assisted extraction as candidate generation, but candidate values are not persistent truth without server-side validation.
- **FR-013**: Strict required fields MUST take precedence over prompt data collection instructions when advanced mode is enabled.
- **FR-014**: Current structured state, missing state, next suggested question and completion readiness MUST be available as an internal runtime context.
- **FR-015**: Internal `isComplete` is a readiness signal and MUST NOT automatically transfer the session to the final completed status without an agreed completion flow.
- **FR-016**: `GenerateSummaryAsync` MAY remain the final business summary mechanism, but MUST NOT be the only way to get structured data from an ongoing dialog.
- **FR-017**: Default simple-mode system prompt for new/empty templates MUST show recommended `Extraction rules` with clean business JSON shape without internal runtime fields.
- **FR-018**: If the user has not specified JSON shape in `Extraction rules`, the system MUST perform best-effort extraction and not promise deterministic schema stability.
- **FR-019**: Collection results MUST be scoped to session and owner through existing chat/session ownership boundaries.
- **FR-020**: Feature MUST NOT add a new external integration/API export for current structured data under FB-027.
- **FR-021**: Portal Sessions `Collected fields` UI MUST read both session mode mechanisms: `ChatSessionFieldValues` for advanced mode andcurrent simple business JSON for simple mode; UI MUST NOT read final `ChatSessionSummaries.SummaryJson` as the source of current collected fields.
- **FR-022**: Portal Sessions list field progress MUST remain meaningful for both modes: advanced mode considerscollected/required fields by strictly required fields; simple mode shows progress only when there is an explicit JSON shape orpersisted `missingFields`; at best-effort schema without reliable missing state UI shows safe unknown/empty progress instead ofinferred accuracy.
- **FR-023**: Simple-mode current state MUST persist clean `businessData` separately from minimum metadata: `missingFields`,`isComplete`, status/error category and timestamps; `nextQuestion` MUST NOT persist and can be computed only-in-memory for prompt/orchestration.

### Authorization and security

- **AUTH-001**: Portal template/session data is only available through existing Identity ownership checks.The end client of ChatWebApp does not receive Portal owner data, extraction diagnostics or internal metadata.
- **AUTH-002**: State-changing Portal actions, if affected by default prompt/template settings, require antiforgery validation and server-side ownership validation.
- **AUTH-003**: Operations with users/roles are not added; ASP.NET Core Identity is only used for existing authenticated Portal boundaries.
- **AUTH-004**: Provider output considered untrusted: JSON parsing, top-level envelope validation and advanced fieldvalidation required until persistence; dedicated stripping/rejection for service fields inside `businessData` deferred to separatefollow-up/fix when the problem is real.
- **AUTH-005**: Prompt construction, errors and structured logs must not expose raw transcript, full extracted JSON, contact details, secrets, provider keys, password values/hashes or private owner identifiers beyond safe correlation identifiers.

### Data and models

- **Substances**: `ChatSession`, `ChatMessage`, `ChatTemplate`, `ChatTemplateRequiredField`, `ChatSessionFieldValue`, current structured collection state for simple mode, minimal internal collection metadata/result, final session summary.
- **Changes to ApplicationDbContext/EF Core models**: add/reflect a separate entity/table for the current simple structured business JSON andminimum metadata (`missingFields`, `isComplete`, status/error category, timestamps) with one current state row per session; `nextQuestion`do not persist; save `ChatSessionFieldValues` for advanced mode; do not mix current state with final summary without explicit state/typesemantics.
- **Source of business data**: common MS SQL database via EF Core runtime data access for Portal/ChatWebApp/AI orchestration; transcript remains the source of truth.
- **Business settings/tariffs/limits**: No new tariffs or limits are added; existing AI provider/settings from the database continues to be used.
- **File configuration**: No new connections/secrets are expected; if the implementation adds a new provider/bootstrap key, `.env.example` should be updated with a safe placeholder without real secrets.

### Database and Database Project

- **Affected Database Project Objects**: Add a separate table for the simple current structured state associated with`ChatSessions`, with one current state row per session, clean business JSON, `missingFields`, `isComplete`, status/timestamps/error category; `nextQuestion` does notstored. Existing `ChatSessionFieldValues` is used for advanced mode. The exact name of the table/column is determined at the plan stage andThis is the `Database` project.
- **Expected schema diff**: additive schema diff without removing existing sessions, messages, field values, summariesor template settings; the table must have FK to `ChatSessions` and unique constraint/index for one current state row per session, plusindexes/constraints for owner/session scoped reads where needed.
- **Transfer/backfill/cleanup of data**: Backfill is not required for older sessions; existing sessions may have missing current structured state and must be opened/handled safe empty. Controlled cleanup is not included in FB-027.
- **Risks of deleting/changing existing data**: Destructive changes are not allowed; `ChatSessionSummaries.SummaryJson` is not used for the current structured state, so that the final summary and current business JSON do not become indistinguishable.
- **Remote target database for sync**: development/test MS SQL target current Portal/compose environment or coordinated remote target project when executing schema compare/sync.
- **Checking plan after schema sync**: check additive objects/columns/indexes, one current state per session, save/updateSimple business JSON, no EF migrations, no destructive diff, and session compatibility without current state.

## Observations and errors

- **Logated events**: structured collection requested, collection mode selected, collection completed, collection failed safely, invalid JSON from provider, top-level envelope validation failed, fields updated count, missing fields count, prompt context prepared with current state.
- *User errors: happy path does not require new visible messages; temporary collection failure client chat continueswith safe generic behavior, and Portal can show existing unavailable/pending state where collected data is already visible.
- **Developer/operational errors**: Serilog fixes session/template identifiers, mode, result category, updated field count, missing count,provider/validation error category and correlation id without raw transcript, full JSON, contact details, secrets or provider keys.

## Success criteria * (required)*

### Measurable results

- **SC-001**: In 100% verified happy-path simple mode dialogs, new customer data becomes available as current business JSON until the next AI response, without waiting for the entire chat to be completed.
- **SC-002**: In 100% verified partial-data scenarios, unknown scalar fields remain `null`, and previously found values are retained unless explicitly corrected by the client.
- **SC-003**: In 100% of the verified results, the user business JSON is not enriched with a top-level/internal metadata system like `missingFields`.`nextQuestion` or `isComplete`; separate strip/reject policy for service-field contamination inside provider-returned `businessData`The deferred risk remains outside the mandatory scope of FB-027.
- **SC-004**: In 100% proven failure scenarios, the extraction failure does not delete previously successfully collected data or interrupt customer dialogue.
- **SC-005**: In 100% verified advanced-mode scenarios, only values corresponding to the required fields and validation rules are accepted; inappropriate values are not accepted.
- **SC-006**: In 100% verified scenarios, the next AI response takes into account the data already collected and does not repeat the field question that the client has already reported.
- **SC-007**: In 95% of local AI-backed happy-path checks, the name and surname of a single client message become available as the current structured state within one assistant turn.
- **SC-008**: In 100% of the verified diagnostic records there are no raw transcript body, full business JSON, contact details, provider secrets, password values/hashes or PII-heavy extracted data.
- **SC-009**: In a 100% database review, data change scenarios for FB-027 are additive and do not require destructive operations or migration of existing sessions.
- **SC-010**: In 100% verified simple sessions without reliable schema/missing state Portal list does not show misleading collected/required counts, but uses safe unknown/empty progress state.

## Verification plan

- **Minimum local inspection**: `dotnet build Portal.sln`; if full solution build is blocked by SSDT/Database tooling, fix the cause and build relevant.NET projects.
- **Backend checks**: add/update `Portal.Tests` for simple per-message JSON update, partial null handling, top-levelmetadata separation, invalid JSON safe failure, previous state preservation, advanced `ChatSessionFieldValues` update/validation, prompt-builderinclusion of current state, no dependency on `GenerateSummaryAsync` for per-step collection, dashboard mapping of `Collected fields` fromAdvanced field values and simple current business.
- **UI checks**: Update feature-specific Playwright UI tests in `Portal.UiTests` for existing Portal Sessions `Collected fields`Advanced session displays `ChatSessionFieldValues`, simple session displays current business JSON fields, simple listprogress is shown only with explicit schema or persisted `missingFields`, best-effort simple session without reliablemissing state shows unknown/empty progress, final summary JSON is not used as current collected fieldsMetadata not visible, desktop/mobile layout without overlap. All tests must run the browser via `Portal.UiTests/UiBrowserLauncher.cs`.
- **Launching UI tests**: If UI tests are needed, check `GET http://localhost:64921/Chats`; if Portal is not running, raise the `docker compose -f Util/docker-compose.yml up --build -d` stack, wait for `/Chats`, run `dotnet test Portal.UiTests/Portal.UiTests.csproj --settings Portal.UiTests/portal-ui.local.runsettings --filter FB027`, then stop the compose stack if it was raised only for the test.
- **Testing `.env.example`**: If the implementation adds a new internal endpoint/config key, update `.env.example` secure placeholder without real secrets.
- **Database checks**: schema compare/sync plan for new additive table current state storage; check no EFmigrations, no destructive diff, FK to `ChatSessions`, unique constraint/index for one row per session, insert/update/read currentSimple business JSON and minimal metadata, no persisted `nextQuestion`, safe empty behavior for sessions without currentstate and preservation of existing `ChatSessionFieldValues`.

## Assumptions

- FB-027 relies on completed FB-005, FB-007, FB-008 and FB-024: chat templates, transcript, AIorchestration, simple prompt sections, advanced toggle, required fields and branch/validation mechanics already exist.
- `### Extraction rules ###` remains a custom business contract for simple mode; no separate visible extraction prompt field is added.
- For US market, default prompt examples and business-facing copy remain English with US phone/date/USD examples.
- Transcript remains the source of truth; structured state is derived, provider-assisted and recoverable.
- Current structured state and final completion summary are different concepts; simple current structured state is stored in a separate table, and existing summary storage remains for final summary.
- LLM-assisted extraction improves simple mode but does not create guaranteed schema stability without explicit JSON shape in `Extraction rules`.
- Internal collection metadata persists only as minimal state (`missingFields`, `isComplete`, status/error category, timestamps); `nextQuestion` remains transient and must stay separate from user business JSON.
- Dedicated remediation for service-field contamination inside `businessData` is intentionally deferred; if observed in practice, it should be handled through a separate follow-up/fix.
