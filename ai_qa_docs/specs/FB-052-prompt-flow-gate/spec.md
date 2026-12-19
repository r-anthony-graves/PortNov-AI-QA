# Feature Specification: Prompt-derived flow gate for structured data and appointments

**Feature Branch**: `FB-052-prompt-flow-gate`  
**Created.**: 2026-06-21  
**Status**: Draft  
**Input description**: “Plan a generic fix: if prompt implies the need to collect structured fixesfields, runtime sets a structured-flow flag and saves the structure for subsequent filling; if from prompt/templateappointment booking and calendar assignment, runtime sets appointment-flow flag and uses calendarmechanism. In mixed flow, priority is given to collecting the required structured data before final appointment confirmation/booking. Completion.structured-only terminates after data collection, appointment-only after booking, mixed onlyafter both successes. The solution should not depend on specific fields such as age/weight/height..

## Purpose and boundaries

- **Purpose of the user script**: End client does not receive calendar confirmation/booking and completed-state until generic requiredstructured fields are not collected from prompt; the owner of the Portal receives the correct collected fields, appointment booking and`ChatCompleted` only after all actual flow is executed.
- Outside the region**: hardcode specific field names, new required-field builder/advanced mode, conditional branching UI,new Portal pages/controls/settings, changing ChatWebApp layout, synchronizing values between `StructuredDataState` and `AppointmentDraft`, external calendarintegrations, reminders/payments, new frontend pipeline, EF migrations unless implementation discovers an unavoidable blockerand spec is updated before coding.
- **User roles affected**: end client of ChatWebApp; authorized owner of Portal, which configures prompt/template and observes sessions/collected ZZXPH2Z events; operator/developer through existing debug traces.
- **BRD compliance**: implements `docs/Product.Name-BRD.md` sections 4 "Overview solution flow", 5.2.1 "Completion message template",5.2.3 "Data Retrieval Rules", 5.4 "AI Dialogue Engine", 5.6 "Actions to End Chat", 5.9.2 "Metrics of Chats and Metrics".sessions”, `US-004`, `US-011`, `US-017`, `US-018`, `US-019` and section 7 “Non-functional requirements”.
- **backlog correspondence**: `docs/Feature-Backlog.md`, item `ZFB-052: Change request - prompt-derived flow gate for structured data and appointments'.
- **Backlog closeout**: After successful implementation of item `FB-052` in `docs/Feature-Backlog.md` should be updated to `[x]` until final commit; if blocker is expected, item remains open and blocker is fixed.
- **Bug Backlog Compliance**: Not applicable.
- **Git workflow**: The current feature branch of `FB-052-prompt-flow-gate`, created via Spec Kit git extension to spec/code changes.
- **MVP/US market/out-of-scope check**: The feature strengthens MVP simple prompt flow for US service-business chat links: structured datacollection and appointment booking remain prompt/config driven. It does not return an advanced builder and does not add Google.Calendar, payments, reminders or campaign workflows.

## Clarifications

### Session 2026-06-21

- Q: When to turn on appointment flow? A: Enable appointment flow only when an active calendar assignment and either booking intent in prompt/template or an explicit appointment request from the user in transcript.
- Q: Where do you find the required structured fields? A: Required structured fields are derived only from `### Extraction rules ###`; `Dialog instructions` can only suggest style and order of questions.
- Q: How to ask for missing structured fields? A: Strictly one missing required structured field per turn.

## UI, navigation and coordination

- **Pages affected**: ChatWebApp existing chat screen only through existing messages and completed-state behavior; Portal Sessions existing collected-fields/completion status may reflect corrected runtime state.
- **Shapes affected**: Nope.
- **Affected tables/lists**: No new UI tables/lists; existing Sessions list/detail can show already persisted status/collected fields.
- **Changes to sidebar/topbar/breadcrumbs/profile/search**: Nope.
- **UI alternatives that require harmonization**: No, because feature changes runtime flow evaluation and existing chat responses, not layout/navigation/forms/modals/tabs/KPI blocks.
- **Selected and agreed decision**: Don't add a new UI. Existing ChatWebApp messages remain the only client-facing prompt surface; existing completed-state appears only after all enabled flows succeed.
- **UILib reference examples**: Not applicable; there is no new UI/navigation selection and no suitable `UILib/*.html` reference is required.
- **Component style**: `_Layout`, `_Navigation`, `_TopNavbar`, Bootstrap/INSPINIA, Font Awesome and ChatWebApp layout remain unchanged.
- **Portal UI Conventions**: `docs/Portal-UI-Conventions.md` complied with: tabs, confirmation dialog and notifications do not change; new state-changing Portal actions are not introduced.

## User scenarios and verification

### Generic structured collection plan from prompt (Priority: P1)

As a chat template owner, I want runtime to understand not specific field names, but generic prompt-derived required structured fields and keep the structure of their filling for the session.

**Why is this a priority?**: The current failure occurred not because of `age/weight/height` as special fields, but because of the absence of a deterministic required-field contract for arbitrary owner-defined fields.

**Independent verification**: create prompt with arbitrary fields, e.g. `vehicle_make`, `policy_number`, `preferred_language`, marked asrequired/collect-following-fields. After the first client turn state contains business JSON scaffold and missing fields for those keys; no codepath references hardcoded field names.

**Acceptance scenarios**:

1. *Dano.** prompt contains explicit non-empty `### Extraction rules ###` and wording in that section marks arbitrary structured fields asrequired, ** when** session processes a client message, ** then ** structured flow is enabled and missing requiredfields are persisted generically by field key.
2. **Dano.** `### Extraction rules ###` contains an output JSON shape and a separate ZZXPH1ZZ/required list, ** when** runtime derives requiredfields, **then** only fields in the explicit required/collect list block flow; output-shape-only fields are allowed to remainoptional.
3. **Dano.** client provides one or more required fields in any turn, ** when ** structured extraction updates businessonly still-missing required fields remain in missing state and already collected values are not erasedby omitted/null provider output.

---

### Structured data gates appointment confirmation/booking in mixed flow (Priority: P1)

As the end client of mixed structured+appointment chat, I want to first provide the required business data, and only then confirm or receive appointment booking.

**Why is this a priority?**: calendar coordinator can bypass the normal LLM branch with server-authored replies; without a structured-data gate it can confirm/book before the owner-required data is collected.

**Independent verification**: active calendar + prompt-derived required structured fields + valid appointment draft. While required structured fields are missing, coordinator does not ask final confirmation or create a calendar event and instead asks for exactly one missing structured field per turn.

**Acceptance scenarios**:

1. *Dano.** active calendar assignment exists and appointment draft has service/date/time/contact fields, but required structured fieldsare missing, ** when** calendar coordinator would otherwise return `NeedsConfirmation` or `Booked`, **then** booking progressionis blocked and the assistant asks for exactly one missing structured field.
2. **Dano.** user answers the generic missing-fields prompt, ** when** structured state becomes complete, **then** calendar coordinator may continue with confirmation/availability/booking rules.
3. **Dano.** structured extraction fails and required structured fields cannot be verifiedotherwise bookable, **then** mixed-flow booking remains blocked with a recoverable prompt or provider fallback ratherthan silently booking.

---

### User Story 3 - Appointment-only flow remains simple (Priority: P1)

As the owner of an appointment-only chat template or an active-calendar chat, where the user himself asked for an appointment, I want the absence of the required structured data not to interfere with booking and completion.

**Why is this a priority?**: FB-051 already defines appointment-only completion; FB-052 must not regress calendar chats that do not request business structured fields.

**Independent verification**: active calendar assignment with no explicit required structured collection and either prompt/template booking intent or user appointment request. Appointment draft reaches `Booked`; session completes by appointment-only reason.

**Acceptance scenarios**:

1. *Dano.** active calendar assignment exists, prompt/template has booking intent or user explicitly requests appointment, andprompt has no explicit required structured fields, ** when ** appointment is booked, ** then ** session may completeafter booking without waiting for `StructuredDataState`.
2. **Dano.** prompt contains optional notes/context fields but no required structured field wording, ** when** appointment is bookable, ** then ** optional structured fields do not block final confirmation/booking.

---

### User History 4 - Completion remains composite and flow-specific (Priority: P1)

As a Portal owner, I want completion to close chat only after every enabled flow successes: structured-only, appointment-only or mixed.

**Why is this a priority?**: completion drives `This chat is complete`, completion message, summary, `ChatCompleted`, exports/webhooks/email and analytics.

**Independent verification**: cover structured-only, appointment-only, mixed structured-complete/appointment-pending, mixed appointment-booked/structured-missing and mixed all-complete scenarios.

**Acceptance scenarios**:

1. **Dano.** required structured flow complete but appointment flow enabled and not booked, ** when ** turn finishes, ** then ** chat remains open.
2. **Dano.** appointment flow booked but required structured flow incomplete, then chat remains open and asks for missing structured fields.
3. **Dano.** required structured flow complete and appointment flow booked, ** when** composite completion gate runs, ** then** session completes and emits the agreed completion side effects once.

### Border cases

- `### Extraction rules ###` contains no explicit required/collect wording: structured data may still be extracted for owner visibility, but it must not block appointment booking unless required fields can be derived from that section.
- `### Extraction rules ###` contains `Collect following fields` as a list or JSON object with arbitrary names: every listed field is required unless explicitly marked optional.
- `### Extraction rules ###` contains `required`, `mandatory`, `must provide`, `must collect`, `before scheduling/booking`, `do not schedule until`, or equivalent wording around arbitrary field names: those fields are required.
- `Dialog instructions` mention fields but `### Extraction rules ###` does not mark them required: those fields may guide conversational style/order but do not become blocking structured fields.
- `### Extraction rules ###` contains a generic output-shape block such as `Maintain business JSON with this shape`: fields in that shape are not automatically blocking unless also listed as required/collect fields.
- Required structured field labels must be user-safe when asking follow-up questions; if no friendly label exists, use the field key converted to readable words.
- When multiple required structured fields are missing, the assistant asks for exactly one missing field in a turn and waits for the next client answer before asking the next missing field.
- Bot paused: accepted client message persists, but structured extraction, appointment draft update, coordinator and completion gate do not run for that turn.
- Active calendar assignment absent/inactive/archived: appointment flow is not enabled; structured flow behaves independently.
- Active calendar assignment exists but neither prompt/template booking intent nor user appointment request is present: appointment mechanics must not block structured-only collection/completion.
- Client refuses to provide a required structured field: the chat should not falsely complete as successful; refusal handling must remain open or owner-visible as incomplete unless a later prompt explicitly allows refusal as acceptable completion.
- Provider returns `isComplete=true` with missing required fields: deterministic required-field evaluation overrides provider readiness and keeps structured flow incomplete.
- Provider returns `missingFields=[]` but business JSON lacks required keys/values: deterministic required-field evaluation repopulates missing fields.
- Existing sessions created before FB-052 do not need backfill; flow plan can be derived on subsequent turns from current template prompt and persisted state.

## Requirements

### Functional requirements

- **FR-001: System MUST derive per-session flow enablement from server-side prompt/template/calendar/transcript context: structured flow fromexplicit structured collection requirements in ZZXPH0Z; appointment flow only from active calendar assignment pluseither booking intention in prompt/template or explicit appointment request from the user.
- **FR-002**: The system MUST derive the required structured fields generically from explicit wording and structures inside `### Extraction rules ###`, without hardcoded field names.
- **FR-003**: The system MUST treat fields introduced inside `### Extraction rules ###` by `required`, `mandatory`, `must provide`, `must collect`, `collect following fields`, `before scheduling/booking`, `do not schedule until`, and equivalent wording as required structured fields.
- **FR-004**: The system MUST NOT treat every output-shape field as required merely because it appears in a business JSONoutput-shape-only fields are optional unless required wording identifies them.
- **FR-004a**: The system MUST NOT derive blocking required structured fields from `Dialog instructions`; that section may influence conversational style and order only.
- **FR-005: System MUST persist a generic structured collection structure for the session using existing structuredstate where possible: expected business JSON keys/scaffold, current values, missing required field keys, and readiness.
- **FR-006**: The system MUST deterministically recompute missing required structured fields after each successful extraction by comparing the required field set with persistent business data values.
- **FR-007**: Deterministic required-field evaluation MUST override provider `missingFields` and `isComplete` when they conflict with the prompt-derived required field set.
- **FR-008**: Missing required field values MUST NOT be satisfied by placeholders, examples, empty strings, nulls, whitespace-only values, or unrelated transcript text.
- **FR-009: Mixed structured+appointment flow MUST prioritize required structured data collection before final appointment confirmation or event creation.
- **FR-010**: Calendar coordinator MUST block final confirmation/booking when appointment flow is enabled and prompt-derivedThe required structured fields are missing; it must return a recoverable user-safe request for those missing fields.
- **FR-011**: Calendar coordinator MAY still ask for appointment-specific required fields before structured fields when appointment draft cannot identify service/date/time/contact enough to continue; however it MUST NOT confirm/book while structured required fields remain missing.
- **FR-011a**: When required structured fields are missing, user-facing follow-up prompts MUST ask for exactly one missing required structured field per turn.
- **FR-012**: Appointment-only flow MUST remain supported: if appointment flow is enabled by active calendar assignmentplus prompt/template booking intent or user appointment request and no prompt-derived required structured fields are active,Successful appointment booking may complete the session by appointment-only reason.
- **FR-013**: Structured-only flow MUST remain supported: if required structured fields are active and no appointmentFlow is active, completion occurs after all required structured fields are collected.
- **FR-014**: Mixed-flow completion MUST require both required structured flow success and appointment `Booked` success.
- **FR-015**: If appointment is booked before structured required fields are complete because of a pre-FB-052 or recovery edge case, session MUST remain open and ask for missing structured fields rather than emitting completed-state.
- FR-016: Flow state and completion side effects MUST remain idempotent across retries, duplicate booking detection and repeated client confirmations.
- **FR-017**: `StructuredDataState` and `AppointmentDraft` MUST remain independent projections; FB-052 must not copy values between them or make structured business JSON the source of truth for event creation.
- **FR-018**: Runtime debug trace MUST record sanitized flow enablement flags, required-field keys/counts, missing-field keys/counts, and block/completion reasons without raw PII-heavy values.
- **FR-019**: Existing ZZXPH0Z behavior from FB-050 MUST continue when structured data changes during server-authored calendar turns.
- **FR-020**: Existing `This chat is complete`, completion message, summary and `ChatCompleted` behavior from FB-051 MUST remain the final completion surface after composite success.
- **FR-021: Implement a prompt contract for this algorithm: dialog prompt, structuredextraction prompt and any calendar/coordinator-facing prompt guidance must instruct the model to collect missing required structuredfields before final appointment confirmation/booking, preserve generic field names, avoid premature `isComplete=true` and ask only onerecoverable user-safe missing-field follow-up question per turn
- **FR-022**: Prompt contract MUST be field-agnostic and testable with arbitrary required fields; tests must provethe prompt does not rely on specific examples such as `age`, `weight` or `height`.

### Authorization and security

- **AUTH-001**: No new roles, policies or owner permissions are introduced; runtime flow evaluation uses owner-scoped chat template, session and calendar assignment data.
- **AUTH-002**: ChatWebApp clients cannot set flow flags, required field sets, completion reason or calendar assignment; those values are derived server-side.
- **AUTH-003**: No new Portal POST/state-changing actions are introduced; existing Identity/session/link protections remain unchanged.
- **AUTH-004**: Logs and debug entries must avoid raw phone, email, names, health data, full transcript, secrets and provider credentials; field keys/counts/reason codes are acceptable.

### Data and models

- **Substances**: existing `ChatTemplate`, prompt sections, `ChatSession`, `ChatSessionStructuredDataState`, `ChatSessionAppointmentDraft`, `ChatTemplateCalendarSetting`, `Calendar`, `CalendarEvent`, `ChatMessage`, `ChatSessionAiRun`, completion/event/summary records.
- **Changes to ApplicationDbContext/EF Core models**: No planned model changes. Existing `BusinessDataJson`, `MissingFieldsJson` and `IsComplete` are the preferred persistence surface for the structured collection scaffold and readiness. If implementation proves durable prompt-derived metadata cannot be represented safely, spec/plan must be updated before adding a Database project diff.
- **Source of business data**: shared MS SQL database through EF Core runtime data access for Portal and ChatWebApp.
- **Business settings/tariffs/limits**: no new toggles or plan settings; owner-authored prompt sections and existing calendar assignment remain the business configuration.
- **File configuration**: no new `.env.example` variables, secrets or external connections.

### Database and Database Project

- **Affected Database Project Objects**: Not in baseline scope.
- **Expected schema diff**: Not in baseline scope.
- **Transfer/backfill/cleanup of data**: Existing sessions can derive flow state on next turn.
- **Risks of deleting/changing existing data**: no data-loss risk expected. Behavioral risk: some mixed chats stay open longer because previously ignored required structured fields now block booking/completion.
- **Remote target database for sync**: No unless scope changes are required to add schema.
- **Checking plan after schema sync**: Not applicable in baseline; verify no EF migrations and no `Database` project changes are added.

## Observations and errors

- **Logated events**: safe Serilog/debug events for prompt-derived flow plan/evaluation, required field derivation, structured extraction merge, deterministic missing-field override, calendar booking blocked by missing structured fields, composite completion result and idempotency skip.
- **Runtime service debug panel**: no new footer runtime debug panel. Existing FB-049 persisted Chat Session Debug Panel may display sanitized flow-gate decisions for owner/debug-authorized sessions.
- **User errors**: the client receives concise follow-up prompts for missing required structured fields or existing appointment missing/unavailable/confirmation prompts. Internal field names should be converted to readable labels.
- **Developer/operational errors**: ambiguous prompt parse, extraction JSON failure, impossible flow-state combinations and coordinator block decisions are logged with IDs and reason codes, without raw sensitive values.

## Criteria for success

### Measurable results

- **SC-001**: In 100% covered arbitrary-field prompts, required structured fields are detected and tracked without field-name-specific code.
- **SC-002**: In 100% covered provider-conflict cases, deterministic missing-field evaluation overrides incorrect provider `missingFields=[]` or `isComplete=true`.
- **SC-003**: In 100% covered mixed-flow cases with missing required structured fields, no final appointment confirmation, calendar event creation or completed-state occurs.
- **SC-003a**: In 100% covered cases with multiple missing required structured fields, visible assistant prompts request exactly one missing structured field per turn.
- **SC-004**: In 100% covered mixed-flow cases after required structured fields are collected, calendar confirmation/booking proceeds according to existing appointment rules.
- **SC-005**: In 100% covered appointment-only cases, booking can complete the session without required structured data.
- **SC-006**: In 100% covered structured-only cases, completion occurs after required structured data is collected and no calendar booking is required.
- **SC-007**: In 100% covered server-authored calendar turns, debug trace shows whether booking was blocked by missing structured fields or completed by composite success.
- **SC-008**: End-to-end ChatWebApp scenarios cover structured-only, appointment-only and mixed flows with arbitrary required fields, and each scenario reaches the expected visible final state without manual database edits.

## Verification plan

- **Minimum local inspection**: `dotnet build Portal.sln --no-restore` or documented project-level fallback if local Database tooling blocks solution build.
- **Backend checks**: add/update `Portal.Tests` with filter `FB052|StructuredData|CalendarAppointment|CompletionDetection|ChatOrchestration` covering arbitrary required fields, output-shape optional fields, provider readiness conflicts, missing-field override, mixed-flow block before confirmation/booking, appointment-only success, structured-only success, mixed combined completion, paused-bot skip and idempotency.
- **Prompt checks**: add/update prompt-focused tests for dialog, structured extraction and calendar guidance so the generated prompts explicitly encode the algorithm: derive generic required fields, ask for missing structured data before final booking, keep appointment validation server-owned, and avoid field-specific hardcode.
- **UI checks**: add/update `Portal.UiTests` with filter `FB052` to verify ChatWebApp asks for missing arbitrary structured fields before final appointment confirmation/booking and does not show `This chat is complete` until composite success. Tests must use `Portal.UiTests/UiBrowserLauncher.cs`.
- **End-to-end checks**: add `Portal.UiTests` e2e coverage using the real ChatWebApp flow against a running Portal test URL for at least three scenarios: structured-only arbitrary required fields complete; appointment-only booking completes; mixed arbitrary required fields block booking until collected one field per turn and then complete after calendar booking. The tests must assert visible transcript messages, absence/presence of completed-state, and created calendar event where applicable.
- **Pre-fix UI Verification for Bugfix**: Not applicable.
- **Post-fix UI Verification for Bugfix**: Not applicable.
- **Git branch/commit for bugfix**: Not applicable.
- **Launching UI tests**: Check `GET http://localhost:64921/Chats`; if the Portal is not running, raise the `docker compose -f Util/docker-compose.yml up --build -d` stack, wait for `/Chats`, run the `dotnet test Portal.UiTests/Portal.UiTests.csproj --settings Portal.UiTests/portal-ui.local.runsettings --filter FB052`, then stop the compose stack if it was raised only for the test.
- **Testing `.env.example`**: The feature does not add external connections, secrets or environment variables.
- **Database checks**: verify no EF migrations and no `Database` project schema changes in baseline implementation.
- **Feature Backlog closeout**: after successful implementation and verification, update only `docs/Feature-Backlog.md` item `FB-052` to `[x]` before final commit. If implementation is blocked, leave `[ ]` and document blocker/residual risk.

## Assumptions

- Explicit wording inside `### Extraction rules ###` is enough to derive required structured fields for MVP; no new visual field builder is introduced.
- Field keys from JSON/list prompt structures are stable enough for runtime missing-field tracking; display labels can be derived from key names when no label is provided.
- Fields explicitly marked optional, notes/context-only, or present only in generic output shape do not block appointment booking.
- Existing FB-050 sequencing remains: structured data update is available before coordinator makes server-authored booking decisions.
- Existing FB-051 composite completion remains the final session completion gate and is extended by deterministic structured required-field readiness.
