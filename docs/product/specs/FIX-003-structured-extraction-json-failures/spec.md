# Fix specification: Simple structured extraction falls on JSON lax from LLM

**Feature Branch**: `FIX-003-structured-extraction-json-failures`  
**Created.**: 2026-05-11  
**Status**: Draft  
**Input description**: In simple-mode chat, the assistant successfully conducts a dialogue and confirms the collected data in transcript,Portal Sessions only shows a portion of the fields collected. Logs show JsonReaderException in structuredextraction after the first successful field.

## Purpose and boundaries

- **Purpose of the user script**: The owner of the Portal must see the current business JSON in `Collected fields`.Simple-mode extraction collects after each client message, even if the LLM returns the JSON envelope with a valid one.noise around the object.
- **Outside the region**: Do not change the visible UX template settings, do not add a separate extraction textarea, do not change the schema `ChatSessionStructuredDataStates`, do not add provider-specific integration beyond stable parsing and prompt hardening.
- **User roles affected**: Authorized owner of Portal, client of a public chat link.
- **BRD compliance**: `docs/Product.Name-BRD.md`, the value of Product.Name as an AI-collection of structured data via link.
- **backlog correspondence**: `docs/Feature-Backlog.md` is related to FB-027: Incremental Structured Data Collection.
- **Bug Backlog Compliance**: `docs/Bug-Backlog.md`, item `FIX-003`, draft status, report source - live simple-mode chat `Fields test`.
- **MVP/US market/out-of-scope check**: The fix is included in the MVP because without a reliable persisted structured state, the owner does not get the main result of AI intake. The fix does not add out-of-scope BRD elements.

## Clarifications

### Session 2026-05-11

- Q: Where can I log a response-shape preview for parse failure? A: In all environments, bounded redacted response-shape preview is logged; full raw response is not logged.

## Current defect * (required for bugfix/FIX-XXX) *

- **Observable behavior**: In transcript, the assistant asks questions, confirms values and shows the final JSON in a normal message, but the `Collected fields` block in Portal detail displays only the first field.
- **Expected behaviour**: After each client message, simple-mode extraction updates `ChatSessionStructuredDataState.BusinessDataJson`; `Collected fields` displays all non-null values from persistent business JSON.
- **Reproducibility**: Played in live simple-mode chat with multi-step collection of short answers. Diagnosed example: session `441faa67-fe2e-4719-960b-d278276d66b0`.
- **Influence on the user/business**: The owner sees incomplete collected fields, although the client has already provided data; downstream export/webhook/email scenarios will rely on incomplete current business JSON.
- **Probable area of failure**: `Portal/Services/ChatAi/SimplePromptStructuredDataCollector.cs`, `StructuredDataCollectionPromptBuilder.cs`, parsing LLM extraction response, observability for parse failures.
- **Pre-fix UI evidence**: Add `Portal.UiTests/FIX-003-structured-extraction-json-failures.cs`, which runs through ChatWebApp public simple link with multi-stepshort answers and expectantly fixes that `Collected fields` does not contain all the values or state gets `JsonReaderException`. Launch.via `dotnet test Portal.UiTests/Portal.UiTests.csproj --settings Portal.UiTests/portal-ui.local.runsettings --filter FullyQualifiedName~FIX003`.

### Diagnosis 2026-05-11

Portal logs by `SessionId=441faa67-fe2e-4719-960b-d278276d66b0`:

- `23:05:17` after `hi`: `structured_collection_completed FieldCount=0 MissingCount=0`.
- `23:05:40` after the first short value: `structured_collection_completed FieldCount=1 MissingCount=0`.
- `23:06:02`, `23:06:21`, `23:06:40`, `23:07:05`: `structured_collection_failed ErrorCode=JsonReaderException`.

Actual DB after dialogue:

```json
{
  "firstName": "Artem",
  "lastName": null,
  "phone": null,
  "email": null
}
```

This diagnostic value applies only to observed production-like trace. New system prompt examples should notuse this specific data and MUST NOT record a particular business scheme as universal.

## UI, navigation and coordination * (required for UI changes) *

- **Pages affected**: `ChatWebApp` public chat flow; `Portal/Views/ChatSessions/Details.cshtml` only as verification target, with no expected UI changes.
- **Shapes affected**: ChatWebApp message composer for UI-test reproduction only.
- **Affected tables/lists**: Portal Sessions detail `Collected fields`; progress list may change naturally if persisted `MissingFieldsJson` becomes more correct.
- **Changes to sidebar/topbar/breadcrumbs/profile/search**: Nope.
- **UI alternatives that require harmonization**: Nope.
- **Selected and agreed decision**: Fix backend extraction/prompt/parsing, do not parse assistant transcript in UI, and do not add manual UI workaround.
- **Component style**: The existing INSPINIA/Bootstrap/Font Awesome is unchanged.
- **Portal UI Conventions**: Not applicable to new visual patterns; UI tests must use a common `UiBrowserLauncher`.

## User scripts and check *(required)*

### User Story 1 - Sustainable preservation of simple structured data (Priority: P1)

The client passes simple-mode chat with short answers. The Owner opens Portal Sessions detail and sees all collected non-null business fields that match the extraction rules of the current template.

**Why is this a priority?**: This is the main user result of FB-027.

**Independent verification**: The UI test creates a simple template with generic extraction schema, passes the ChatWebApp public link, then checks the Portal detail `Collected fields`.

**Acceptance scenarios**:

1. **Dano.** simple template with `Extraction rules` containing generic JSON shape without real personal data, ** when** clientresponds with short messages to sequential questions, **then** `BusinessDataJson` stores all the values provided.
2. **Dano.** extraction LLM returns JSON object with whitespace, markdown fence or short explanatory prefix/suffix,When an object contains a valid envelope, then the system retrieves the balanced JSON object and updates the state.
3. **Dano.** extraction LLM returns invalid JSON without retrievable object, ** when** parsing fails, **then** the previous successful `BusinessDataJson` is saved and failure is diagnosed by PII-safe log.

---

### User Story 2 - Prompt hardening without anchor business values (Priority: P1)

The system instructs the extraction worker to return a strict envelope without prose, but does not slip the model specific names, phones, email, or fixed business scheme as a universal example.

**Why is this a priority?**: Specific examples can become anchor values and contaminate extraction.

**Independent verification**: Backend tests verify that internal prompt contains generic envelope guidance, but notContains user-specific values and non-hardcode or schema like name/phone/email as a must for all templates.

**Acceptance scenarios**:

1. **Dano.** any simple template, ** when ** is built internal extraction prompt, ** then ** prompt requires the return of one JSON object without markdown/prose.
2. **Dano.** prompt contains envelope example, ** when** example is needed for format, ** then** it uses genericplaceholders such as ZZXPH0ZZ/ZZXPH1ZZ or explicitly labeled as non-data example, and real business field names are only taken fromuser `Extraction rules`.

---

### User Story 3 - Diagnosis of parse failures without excess PII (Priority: P2)

The developer can understand why extraction didn’t update the state without revealing secrets or full custom PIIs in the logs.

**Why is this a priority?**: Currently, the `JsonReaderException` does not show the model's response form, which slows down the diagnosis.

**Independent verification**: Backend tests or log assertion check for error code and bound redacted response-shape preview for parse failure in all environments.

**Acceptance scenarios**:

1. **Dano.** extraction response does not parse, ** when** the system logs failure, ** then** the log contains session id,client message id, error code and bound redacted response-shape preview without full raw response.
2. **Dano.** The response contains email/phone-like tokens, ** when ** is formed diagnostic preview, ** then ** such values are masked in all environments.

### Border cases

- LLM returns a valid JSON inside the markdown code fence.
- LLM returns text before or after a valid JSON object.
- The LLM returns multiple JSON objects; the system must select the first balanced top-level object only if it is valid as an envelope.
- LLM returns a JSON array or object without `businessData`; failure must not remove a previous successful state.
- The short client reply should be interpreted as immediately preceding the assistant question if the answer corresponds to the expected field format.
- The `missingFields` should not become empty simply because of the lack of an explicit model response if the schema allows the identification of unknown fields.

## Requirements * (required)*

### Functional requirements

- **FR-001**: Simple extraction worker MUST attempt to extract the first balanced JSON object from the LLM response before `ParseEnvelope` if the raw response is not pure JSON object.
- **FR-002**: JSON cleanup MUST be syntactic: trim, removal markdown fences, balanced object extraction; it MUST NOT invent business values or correct the meaning.
- **FR-003**: Internal extraction prompt MUST require one JSON object without markdown, code fences, comments, explanations, confirmations or prose.
- **FR-004**: Internal prompt examples MUST NOT contain real personal data or record specificBusiness field names as universal schema. If you need an example envelope, use generic placeholders or explicitlyMark it as a non-data format example.
- **FR-005**: Extraction prompt MUST instruct the model to use full transcript and immediately preceding assistant question to interpret short client responses.
- **FR-006**: In case of parse failure, the system MUST save the previous successful `BusinessDataJson` and write the failure status/error code without deleting the collected values.
- **FR-007**: Diagnosis of parse failure MUST be PII-safe: full raw LLM response is not logged; boundedresponse-shape preview is logged in all environments and must mask email/phone-like tokens; together with preview loggederror code, session id/client message id and technical context.
- **FR-008**: UI `Collected fields` MUST continue to read persisted `BusinessDataJson` and not parse assistant transcript.

### Authorization and security

- **AUTH-001**: Portal Sessions detail remains owner-scoped; public ChatWebApp flow remains ZZXPH0Z
- **AUTH-002**: New test scenarios should not bypass existing auth/link/session checks.
- **AUTH-003**: Logs and diagnostics should not disclose secrets, provider API keys, full raw prompts, or redundant PIIs.

### Data and models

- **Substances**: `ChatSession`, `ChatMessage`, `ChatSessionStructuredDataState`.
- **Changes to ApplicationDbContext/EF Core models**: Not expected.
- **Source of business data**: MS SQL via EF Core.
- **Business settings/tariffs/limits**: They don't.
- **File configuration**: No new environment variables are expected.

### Database and Database Project

- **Affected Database Project Objects**: Nope.
- **Expected schema diff**: Nope.
- **Transfer/backfill/cleanup of data**: No need.
- **Risks of deleting/changing existing data**: The fix must not delete the existing state; the failure path retains the previous successful JSON.
- **Remote target database for sync**: Not applicable.
- **Checking plan after schema sync**: Not applicable.

## Observations and errors

- **Logated events**: Existing ZZXPH0Z; extend failure diagnostics bound response-shape preview in all environmentswith email/phone-like tokens masking and no full raw LLM response. Also write error code, session id/client message id andtechnical context.
- **User errors**: The UI does not show internal extraction failures to the client; the dialogue continues with safe failure behavior.
- **Developer/operational errors**: `JsonReaderException`, envelope validation failure, missing businessData, non-object response are diagnosed without full raw PII.

## Success criteria * (required)*

### Measurable results

- **SC-001**: Pre-fix UI trace reproduces the problem: after multi-turn simple intake, `Collected fields` remains incomplete or the state receives parse failure.
- **SC-002**: Post-fix UI trace passes: all values provided by the client and corresponding template extraction rules appear in `Collected fields`.
- **SC-003**: Backend tests confirm parsing markdown/prose-wrapped JSON envelope, previous-state preservation on invalid JSON and PII-safe diagnostics.
- **SC-004**: Internal prompt tests confirm the absence of anchor examples with specific user values and the absence of universal hardcoded business schema in the prompt guidance system.

## Verification plan

- **Minimum local inspection**: `dotnet build Portal.UiTests/Portal.UiTests.csproj`; when implemented also `dotnet build Portal.Tests/Portal.Tests.csproj`.
- **Backend checks**: Add/update tests in `Portal.Tests/ChatAi/StructuredDataCollectionServiceTests.cs` for tolerant JSON parsing, invalid JSON preservation, prompt hardening and short-answer context guidance.
- **UI checks**: Add `Portal.UiTests/FIX-003-structured-extraction-json-failures.cs` with public ChatWebApp flow and Portal detail verification.
- **Pre-fix UI Verification for Bugfix**: Start `dotnet test Portal.UiTests/Portal.UiTests.csproj --settings Portal.UiTests/portal-ui.local.runsettings --filter FullyQualifiedName~FIX003`; fix the expected fail/diagnostic result in `quickstart.md`.
- **Post-fix UI Verification for Bugfix**: The same filter must pass after the correction; write the result next to the pre-fix evidence.
- **Launching UI tests**: Check `GET http://localhost:64921/Chats`; if the Portal is not running, raise the `docker compose -f Util/docker-compose.yml up --build -d` stack, wait for `/Chats`, run the UI-test command, then stop the compose stack if it was raised only for the test.
- **Testing `.env.example`**: Not applicable.
- **Database checks**: Schema compare/sync is not required; only data preservation behavior is checked.

## Assumptions

- An LLM provider can sometimes return a markdown/prose around the JSON even under strict instructions.
- Assistant transcript and persisted structured data remain distinct contours; UI must not extract fields from assistant message.
- Specific business fields are set by the user in `Extraction rules`; the internal system prompt must be schema-agnostic.
