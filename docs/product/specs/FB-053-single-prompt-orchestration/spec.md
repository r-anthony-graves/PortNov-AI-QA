# Feature specification: Single prompt orchestration for AI chat and appointment booking

**Feature Branch**: `FB-053-single-prompt-orchestration`  
**Created.**: 2026-06-22  
**Status**: Draft  
**Input description**: "Secure new runtime direction: one Portal-authored prompt must be behavioralSource of truth for AI chat. The model must respond to the user, support the desired JSON state, and receive available information.Slots as server context and request deterministic server validation/booking actions. Server-generated businessAnswers for appointment flow to be removed; server remains authority for availability, booking rules and eventcreation

## Purpose and boundaries

- **Purpose of the user script**: The end client receives a natural response model, fully consistent with the prompt owner Portal, while server-side calendar and structured state remain deterministic and safe.
- Outside the region**: new Portal UI controls/pages, new prompt builder form, return of advanced field builder/conditionalbranching, external calendar integrations including Google Calendar, payments, reminders, medical diagnosis/advice engine, newfrontend pipeline, new model provider integration, changes to plan quotas or billing.
- **User roles affected**: Authorized owner of Portal, which specifies chat template prompt; end client of ChatWebApp; operator/developer through existing debug traces.
- **BRD compliance**: implements `docs/Product.Name-BRD.md` sections 4 “Solution Review”, 5.2 “Creating and Configuring a Chat”, 5.4 “AI engine”dialog", 5.6 "Chat End Action", 5.9.2 "Chat and Session Metrics", `US-004`, `US-011`, `US-017`, `US-018`,`US-019` and Section 7 Non-functional requirements. MVP update after FB-028: system prompt with `Dialog instructions` and`Extraction rules` remains the supported MVP configuration surface.
- **backlog correspondence**: `docs/Feature-Backlog.md`, item `ZFB-053: Change request - single prompt orchestration for AI chat and appointment booking'.
- **Backlog closeout**: After successful implementation of item `FB-053` in `docs/Feature-Backlog.md` should be updated to `[x]` until final commit; if blocker is expected, item remains open and blocker is fixed.
- **Bug Backlog Compliance**: Not applicable.
- **Git workflow**: The current feature branch of `FB-053-single-prompt-orchestration`, created via Spec Kit git extension to spec/code changes.
- **MVP/US market/out-of-scope check**: The feature strengthens MVP prompt-based AI chat and service appointment booking for the US market. It doesn’t add post-MVP Google Calendar, payments, reminders, or a sophisticated visual script builder.

## Clarifications

### Session 2026-06-23

- Q: What source should be authoritative for server-side validation exact listed services? A: Service whitelistand required booking fields must be duplicated/declared in documented machine-readable prompt sections that server parses andvalidates.
- Q: How should the visible response flow work when the model returns the `requested_server_action`? A: Action-first loop: if modelrequests validation/booking, server executes the action, then calls the model again with `server_validation_result`; only the final grounded modelreply is shown.
- Q: What if the underlying model response fails to parse or violates the envelope contract? A: Retry once with a strictrepair/follow-up prompt; apply no state/action changes until a valid envelope is parsed, then fall back to platform failure ifstill invalid.
- Q: When should the server include `available_slots` in the model context? Provide slots only after the model explicitly requests a `find_slots` server action in a prior envelope.
- Q: How to use `state_update` from an internal envelope that requests server action at the same time? A: Apply onlyvalidated non-terminal `state_update` needed as server action input before the action; persisting booking/completion state only afterserver validation/booking result.

## UI, navigation and coordination

- **Pages affected**: ChatWebApp existing chat screen through changed runtime messages and completed-state behavior; Portal Sessions existing debug/collected-state views may show updated diagnostics/state.
- **Shapes affected**: Nope.
- **Affected tables/lists**: No new tables/lists; existing Sessions views may reflect corrected transcript, status and debug entries.
- **Changes to sidebar/topbar/breadcrumbs/profile/search**: Nope.
- **UI alternatives that require harmonization**: No, because feature changes runtime orchestration and existing chat message behavior, not Portal navigation/layout/forms.
- **Selected and agreed decision**: Don't add a new UI. Existing ChatWebApp messages remain the client-facing surface; all normal business replies must come from the model response, not from server-generated appointment text.
- **UILib reference examples**: Not applicable; there is no new UI/navigation selection and no suitable `UILib/*.html` reference is required.
- **Component style**: `_Layout`, `_Navigation`, `_TopNavbar`, Bootstrap/INSPINIA, Font Awesome and ChatWebApp layout remain unchanged.
- **Portal UI Conventions**: `docs/Portal-UI-Conventions.md` complied with: tabs, confirmation dialogs and notifications do not change; new Portal actions are not introduced.

## User scenarios and verification

### User History 1 – Owner’s Prompt Manages Agent Behavior (Priority: P1)

As a chat template owner, I want my Portal prompt to be the only behavioral source of truth for dialogue.So that the end customer sees the answers in a given role, style, order of questions and business constraints.

**Why is this a priority?**: The current runtime scheme can remove important `Dialog instructions`, cause internal extractors and then bypass the main model with generic server text, breaking owner-authored behavior.

**Independent verification**: create dental appointment prompt with role, service whitelist, one-question-at-a-timerule and office-phone guidance. First client message `Hi` must produce a natural model-authorized dental agentquestion, not a generic server-generated list of missing fields.

**Acceptance scenarios**:

1. **Dano.** chat template contains detailed `Dialog instructions` and `Extraction rules`, ** when** the client sends the first message`Hi`, **then** user-facing assistant message is model-authored and follows the owner prompt's role/style/one-question-at-a-time behavior.
2. *Dano.** appointment draft or structured state has multiple missing fields,** when** user-facing reply is required,The server does not emit a generic business-facing missing-fields response; the model formulates the nextQuestion using the full Portal prompt and runtime context.
3. prompt includes domain-specific constraints such as exact listed dental services and unsupported-servicephone guidance, ** when** the user asks for an unsupported service, **then** the visible response follows the prompt'sclosest-listed-service/call-office guidance rather than a generic calendar validator phrase.

---

### User Story 2 - Model leads JSON state in one runtime contract (Priority: P1)

As an AI chat system, I want to receive a user-facing response, structured state update and requested from the model at the same time.LLM prompts that disagree about fields and behavior.

**Why is this a priority?**: separate appointment/structured worker prompts currently use different field names and omit important behavioral context, which creates mismatched state and unnatural replies.

**Independent verification**: every normal turn produces a parseable model result with `assistant_message`, `state_update` and optional `requested_server_action`; persisted state updates stay aligned with owner-defined field names and appointment draft aliases.

**Acceptance scenarios**:

1. **Dano.** user provides full name and phone after assistant asks for them, ** when ** model response is parsed,State update records owner-defined structured fields and mapped appointment fields without requiring aseparate LLM extractor prompt.
2. **Dano.** owner prompt uses `full_name`, `phone_number` and `preferred_date_time`, ** when** appointment action needs typed fields, **then**the runtime has a deterministic alias/mapping rule to relate those owner fields to appointment `name`, `phone`, `date`and `time`.
3. **Dano.** model returns invalid or incomplete state JSON, ** when** server validates the result, ** then** state-changing action is rejected safely and the user does not receive a false booking/complete message.

---

### User Story 3 - Available slots are transmitted as server context (Priority: P1)

As an end client, I want to choose only the available time, and the model should offer slots that the server supplied and validated.

**Why is this a priority?**: determinism appointment booking should come from server-owned calendar rules and slot IDs, not from code-written conversation text or model-invented availability.

**Independent verification**: when a calendar is assigned, the model can request a `find_slots` server action after collecting enough search constraints. The follow-up model request includes bounded calendar context with slot IDs, display labels, timezone, horizon and validation result. The visible response offers only those slots and a booking is attempted only by referencing a valid server-supplied slot/action.

**Acceptance scenarios**:

1. **Dano.** user has provided enough appointment info except a time, ** when** the model requests `find_slots` and the serverThe follow-up model context includes bounded `available_slots` and the visible assistantresponse offers only those slots.
2. **Dano.** user selects "the second one", ** when** model returns selected slot state/action, **then** server resolves that selection to the corresponding slot ID and revalidates availability before booking.
3. **Dano.** a previously offered slot becomes unavailable before booking, ** when ** server revalidates the bookingno event is created and the next model-authored response uses the server validation result to ask theUser to choose another slot.

---

### User History 4 - The server remains deterministic authority for booking (Priority: P1)

As the owner of Portal, I want the model to talk, but the final appointment validation and event creation remained deterministic and auditable.

**Why is this a priority?**: removing server-generated replies must not weaken booking safety; the server must still own availability, exact-service rules, confirmation, duplicates and event creation.

**Independent verification**: model may request `validate_appointment` or `book_appointment`, but server checks allowed service, date/time, horizon, excluded dates, weekday rules, capacity, confirmation policy and duplicate booking before returning a validation/booking result to the model.

**Acceptance scenarios**:

1. **Dano.** model requests booking for a valid selected slot and all required confirmation rules are satisfied, **when**Exactly one calendar event is created and the next visible response is model-authoredusing the booking result.
2. **Dano.** Model attempts to book an invalid service, out-of-horizon date or unavailable slot, ** when** server actionrun, no event is created and the model receives a server validation result for the next user-facing response.
3. *Dano.** duplicate confirmation/retry occurs after an event already exists for the session,** when** server action runs again,The server returns an idempotent duplicate/already-booked result and the model does not create a second booking claim.

### Border cases

- Client greeting/empty-intent turns in appointment-enabled chats must not trigger server-generated multi-field missing prompts.
- Owner prompt contains important behavior only in `Dialog instructions`: that behavior must remain visible to the model for user-facing replies.
- `Extraction rules` and `Dialog instructions` use different aliases for the same data (`full_name` vs `patient full name`, `phone_number` vs `contact phone number`): runtime must maintain a deterministic mapping or safe unresolved state.
- Model returns an action without enough state for validation: server rejects action and returns a validation result/context for the next model response.
- Model claims booking/availability in text without a server validation result: response must be blocked, corrected, or regenerated before being shown.
- Server-supplied slots are stale between display and selection: booking action revalidates and returns unavailable; updated alternatives are supplied only through a subsequent model-requested `find_slots` action.
- Calendar has no available slots in horizon after `find_slots`: model receives `available_slots=[]` plus reason/context and asks for another preference without inventing times.
- Calendar requires confirmation: model can ask for confirmation using server-provided summary/context; event creation still waits for explicit confirmation and server action.
- Provider/network failure after state update but before assistant response: state/action side effects remain idempotent and the user sees a safe retry/failure message.
- Bot paused: no model response or server booking action should run for the client turn.
- Existing sessions created under previous flow may continue using persisted state; next turns derive unified context from current transcript/state without destructive backfill.

## Requirements

### Functional requirements

- **FR-001: SHOULD treat the Portal-authored chat template prompt as the single behavioral source of truth for user-facing AI responses.
- **FR-002**: User-facing business replies in normal AI chat turns MUST be produced by the model, not by server-generated appointment/coordinator text.
- **FR-003**: Server-generated user-facing text MAY be used only for platform failures or hard runtime states such as quota exhausted, session unavailable, provider unavailable, security block or bot paused acknowledgement.
- FR-004: The model request for a normal turn MUST include the owner prompt, recent transcript, current structuredJSON state, appointment draft/action state, relevant calendar constraints, server validation result if any and a minimalplatform contract.
- **FR-005: The platform contract MUST require the model to return a parseable envelope containing a user-facing assistant message, structured/appointment state update, and optional requested server action.
- **FR-006**: The platform contract MUST ban the model from claiming slot availability, booking, confirmation orcompletion unless the current server context contains the corresponding validation/booking result.
- **FR-007**: Separate LLM prompts for structured field extraction and calendar appointment extraction MUST NOT be required for the happy path of normal chat turns; if any extractor remains, it must not own user-facing behavior and must not drop Portal prompt constraints.
- FR-008: The runtime MUST support a unified state update that can maintain owner-defined business JSON fields and appointment-specific fields in the same turn.
- **FR-009**: The runtime MUST define deterministic ZZXPH0Z behavior between owner-defined prompt fields and typedappointment fields needed for booking, including at least service, full name/name, phone/phone number, date/time/preferred date timeand notes.
- **FR-010**: Server validation MUST reject state/action updates that cannot be safely mapped, parsed or validated, without creating calendar events or marking chat complete.
- **FR-011**: When a calendar is assigned and appointment flow is active, server context MUST include bound calendarconstraints relevant to the turn: timezone, booking horizon, allowed hours/days, excluded dates where relevantconfirmation requirement and capacity rules; concrete `available_slots` MUST NOT be included automatically.
- Available slots MUST be supplied by the server only after the model explicitly requests a `find_slots` server.action and the server validates the search constraints; each slot must include stable turn-scoped identifiersdate/time, display label and enough metadata for the model to present it without inventing availability.
- **FR-013**: The model MUST offer only server-supplied available slots when suggesting concrete times.
- FR-014: User slot selections by ordinal or natural language MUST resolve to server-supplied slot IDs before validation or booking.
- **FR-015: Booking or validation actions requested by the model MUST be revalidated server-side against current calendar settings and availability before any event is created.
- **FR-016: Calendar event creation MUST remain server-owned and idempotent; model output alone cannot create an event.
- **FR-017**: If server validation returns unavailable, out-of-horizon, invalid service, confirmation-required orduplicate/already-booked, the next user-facing response must be model-authored using that server result.
- **FR-018**: The runtime MUST NOT bypass the main model solely because appointment draft fields are missing; missing data should be represented in state/context so the model asks the next prompt-consistent question.
- **FR-019**: The runtime MUST NOT display generic multi-field appointment missing messages such as "Could you please provide Service, Date, Time, Phone, Name..." during normal model-enabled turns.
- FR-020: Completion MUST remain deterministic and composite: the model may suggest readiness, but server-side completion gates decide whether chat is actually complete.
- FR-021: The model response envelope and server action loop MUST be logged/debuggable with sanitized summaries of contextSize, field keys, slot IDs, requested action and validation result, without exposing secrets or excessive PII.
- **FR-022**: Existing ChatWebApp streaming behavior MUST continue showing tokenized assistant replies or an equivalent streamed message from the model-authored response.
- FR-023: The implementation MUST preserve existing operator pause behavior: if bot is paused, the model and booking action loop do not run for client messages.
- FR-024: The implementation MUST preserve existing quota/session/link security boundaries and must not let ChatWebAppclients submit arbitrary calendar IDs, slot IDs outside server context, flow flags or completion states.
- **FR-025**: Implement a server-expected prompt/runtime contract and save it as a project document under`docs/`, with the preferred target `docs/Chat-Runtime-Prompt-Contract.md` unless planning selects a clearer name.
- FR-026: The prompt/runtime contract document MUST explicitly define every prompt/context/envelope part that server processing mayrely on: owner-authored `Dialog instructions`, owner-authored `Extraction rules`, platform contract, model response envelope, `assistant_message``state_update`, structured business JSON shape, appointment draft/action fields, `requested_server_action` including `find_slots`, `calendar_context`, `available_slots`with slot IDs, `server_validation_result`, completion/readiness fields and error/retry fields.
- **FR-027**: The prompt/runtime contract document MUST distinguish behavioral prompt text from machine-readable servercontract fields; backend parsing/validation MUST depend only on documented machine-readable fields, not on incidentalNatural-language phrasing inside owner prompts.
- FR-028: The prompt/runtime contract document MUST include safe examples for at least greeting, missing fieldcollection, available slot suggestion, selected slot validation, confirmation-required booking and unavailable-slotrecovery, without fake PII-heavy values or real secrets.
- Exact service whitelists and required booking fields MUST be declared in documented machine-readableprompt/contract sections; server-side validation MUST use those declarations as authoritative for exact service enforcementand booking readiness, while `Dialog instructions` remain behavioral guidance for model-authored replies.
- **FR-030: If a model response includes `requested_server_action` for slot search, appointment validation or booking, the first modelenvelope MUST be treated as internal orchestration output; the server MUST execute/reject the action first, then performa follow-up model call with `server_validation_result` or `available_slots` context and only that grounded follow-up response may be shown to theclient.
- FR-031: If the main model response cannot be parsed or violates the documented envelope contract, the runtimeRetry exactly once with a strict repair/follow-up prompt; no `state_update`, completion signal or `requested_server_action` from the invalidresponse may be applied, and if repair fails the user may receive only a safe platform failure message.
- **FR-032**: The runtime MUST NOT include concrete `available_slots` in the model context before a successfully executed `find_slots` action for the current session/turn scope; calendar constraints may be provided earlier, but concrete slot IDs/times are action results.
- **FR-033**: When a valid internal model envelope contains both `state_update` and `requested_server_action`, the runtime MAY apply onlyserver-validated non-terminal state needed as action input before executing the action; booking status, ZZXPH2Z stateand any user-visible claim must be persisted only after server validation/booking result confirms them.

### Authorization and security

- **AUTH-001**: No new Portal roles or policies are introduced; runtime uses existing owner-scoped chat template, session, calendar and link/session-token protections.
- **AUTH-002**: ChatWebApp clients cannot set trusted state directly; user messages are untrusted input interpreted by model and then validated by server.
- **AUTH-003**: Calendar IDs, slot IDs, booking action IDs and validation results are generated or resolved server-side and scoped to the current session owner/template/calendar.
- **AUTH-004**: Logs/debug entries must avoid raw phone numbers, emails, names, health details, full transcript dumps, provider credentials and secrets; bounded field keys, slot IDs, counts and reason codes are acceptable.
- **AUTH-005**: State-changing appointment actions remain server-side operations protected by existing session/link and owner scoping, with deterministic validation before persistence.

### Data and models

- **Substances**: existing `ChatTemplate`, prompt sections, `ChatSession`, `ChatMessage`, `ChatSessionStructuredDataState`, `ChatSessionAppointmentDraft`, `ChatTemplateCalendarSetting`, `Calendar`, `CalendarEvent`, `ChatSessionAiRun`, debug log entries, completion/event/summary records.
- **Changes to ApplicationDbContext/EF Core models**: no baseline model/schema change is required by the spec. If durable action/context correlation cannot be represented using existing records, the plan must propose an additive Database project change before implementation.
- **Source of business data**: shared MS SQL database through EF Core runtime data access for Portal and ChatWebApp.
- **Business settings/tariffs/limits**: no new settings, tariffs or limits. Owner prompt and existing calendar configuration remain the business-managed inputs.
- **File configuration**: no new `.env.example` variables, secrets or external connections.

### Database and Database Project

- **Affected Database Project Objects**: Not in baseline scope.
- **Expected schema diff**: Not in baseline scope.
- **Transfer/backfill/cleanup of data**: Existing sessions can derive unified context from current prompt, transcript and persisted state on next turn.
- **Risks of deleting/changing existing data**: no data-loss risk expected. Behavioral risk: some previously server-authored turns now require an extra model roundtrip and may ask more natural prompt-driven questions instead of immediate generic server text.
- **Remote target database for sync**: Unless planning introduces an additive schema change.
- **Checking plan after schema sync**: Not applicable in baseline; verify no EF migrations and no `Database` project changes are added unless spec/plan are updated first.

## Observations and errors

- **Logated events**: safe Serilog/debug events for unified prompt context prepared, model envelope parsed/rejected, state update applied/rejected, server action requested, calendar slots supplied, validation result returned, booking created/blocked/idempotent, provider failure and completion decision.
- **Runtime service debug panel**: no new footer runtime debug panel. Existing FB-049 persisted Chat Session Debug Panel may display sanitized outgoing model context summaries, envelope/action decisions and server validation results for owner/debug-authorized sessions.
- **User errors**: normal recoverable business questions and appointment validation guidance are model-authored; platform failures use existing safe system messages.
- **Developer/operational errors**: invalid model envelope, impossible mapping, unsafe booking claim, stale slot, failed validation and provider errors are logged with safe IDs/reason codes and without raw PII-heavy values.

## Criteria for success

### Measurable results

- **SC-001**: In 100% covered normal chat turns, visible business replies are model-authored and no calendar coordinator generic missing-fields response is shown.
- **SC-002**: In 100% covered owner-prompt behavior scenarios, the assistant response follows role/style/order constraints from `Dialog instructions`.
- **SC-003**: In 100% covered appointment slot scenarios, the assistant suggests only server-supplied available slots and never invents concrete availability.
- **SC-004**: In 100% covered booking scenarios, no calendar event is created unless the server validates the requested action against current calendar rules.
- **SC-005**: In 100% covered invalid/unavailable/out-of-horizon scenarios, no booking is created and the next visible response is model-authored using the server validation result.
- **SC-006**: In 100% covered field alias scenarios, owner-defined JSON fields remain aligned with appointment-required fields without losing prompt-specific labels.
- **SC-007**: In 100% covered provider/model envelope failure scenarios, no false booking/confirmation/completion is shown to the client.
- **SC-008**: End-to-end ChatWebApp tests cover greeting, missing fields, slot suggestions, slot selection, confirmation-required and successful booking without manual database edits.
- **SC-009**: The server-expected prompt/runtime contract is available in `docs/`, names every server-parsed field/context/action, and contains examples covering the primary appointment orchestration turns.

## Verification plan

- **Minimum local inspection**: `dotnet build Portal.sln --no-restore` or documented project-level fallback if local Database tooling blocks solution build.
- **Backend checks**: add/update `Portal.Tests` with filter `FB053|ChatOrchestration|CalendarAppointment|Prompt|StructuredData` covering model-owned replies, no `NeedsMoreInformation` bypass for missing appointment fields, unified envelope parse/reject, alias mapping, internal envelope non-terminal state application, `find_slots` action and slot context generation, action validation, stale slots, confirmation-required flow, booking success, duplicate/idempotent booking and composite completion.
- **Prompt/documentation- checks**: add prompt-focused tests proving the full Portal prompt behavior reaches the main model request; platform contract requires `assistant_message`, `state_update` and optional action; model is instructed not to claim availability/booking without server result. Verify that the implementation creates/updates the `docs/` prompt/runtime contract document and that tests/contract assertions align with the documented server-parsed fields.
- **UI checks**: add `Portal.UiTests/FB-053-single-prompt-orchestration.cs`; verify ChatWebApp transcript for a dental appointment prompt: first `Hi` gets a natural model-authored dental-agent question, generic multi-field server text is absent, server-supplied slots are offered, selecting a slot leads to server-validated booking/confirmation flow, and completed-state appears only after deterministic success. Tests must use `Portal.UiTests/UiBrowserLauncher.cs`.
- **Pre-fix UI Verification for Bugfix**: Not applicable.
- **Post-fix UI Verification for Bugfix**: Not applicable.
- **Git branch/commit for bugfix**: Not applicable.
- **Launching UI tests**: Check `GET http://localhost:64921/Chats`; if the Portal is not running, raise the `docker compose -f Util/docker-compose.yml up --build -d` stack, wait for `/Chats`, run the `dotnet test Portal.UiTests/Portal.UiTests.csproj --settings Portal.UiTests/portal-ui.local.runsettings --filter FB053`, then stop the compose stack if it was raised only for the test.
- **Testing `.env.example`**: The feature does not add external connections, secrets or environment variables.
- **Database checks**: verify no EF migrations and no `Database` project schema changes in baseline implementation.
- **Feature Backlog closeout**: after successful implementation and verification, update only `docs/Feature-Backlog.md` item `FB-053` to `[x]` before final commit. If implementation is blocked, leave `[ ]` and document blocker/residual risk.

## Assumptions

- One main model-owned orchestration call per normal client turn is the target direction; server action results may require a follow-up model pass before the final visible response.
- Temporary removal or bypass of separate structured/calendar LLM extractor prompts is acceptable if the unified model contract maintains equivalent or better state quality and deterministic server validation.
- Server action contracts can be represented in existing runtime/service layers during planning unless durable action correlation proves otherwise.
- Calendar slot suggestions are produced only through an explicit model-requested `find_slots` action and can be bounded to a small turn-scoped set to control prompt size and prevent stale broad availability claims.
- The canonical prompt/runtime contract document belongs in `docs/` so later FB/FIX work has one shared reference for server-expected prompt parts.
- Existing FB-051 composite completion and FB-052 prompt-derived readiness remain server-side gates; the model does not decide final completion by itself.
