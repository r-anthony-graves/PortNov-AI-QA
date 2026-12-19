# Typed appointment draft and LLM-first extraction

**Feature Branch**: `FB-048-typed-appointment-draft`  
**Created.**: 2026-06-18  
**Status**: Draft  
**Input description**: “FB-048: Change request - typed appointment draft and LLM-first extraction”

## Purpose and boundaries

- **Purpose of the user script**: the end client makes an appointment via AI chat without loss of service, date, timeand contact data between replicas; the system creates an event only after typed extraction and deterministic verificationcalendar rules.
- **Outside the region**: new pages or Portal UI settings, new mandatory field builder, Google Calendar andExternal calendars, reminders, payments, manual moderation of applications, mandatory migration or retention of existing onescalendar/appointment runtime data, the right of the LLM to declare the slot free or create an event.
- **User roles affected**: End client of ChatWebApp; authorized owner of Portal, configured calendar-enabled chat template; administrator only through existing operational checks without a new admin UI.
- **BRD compliance**: implements `docs/Product.Name-BRD.md` Sections 5.2.3 "Data Retrieval Rules", 5.4 "AI Dialogue Engine", 6. 2.`US-004`, 6.3 `US-011`, 7 "Non-functional requirements"; continues calendar booking scope from `FB-047` and prompt-basedstructured data scope from `FB-027`.
- **backlog correspondence**: `docs/Feature-Backlog.md`, item `ZFB-048: Change request - typed appointment draft and LLM-first extraction'.
- **Backlog closeout**: After successful implementation of `FB-048` in `docs/Feature-Backlog.md` should be updated from `[ ]` on `[x]` to final commit; if blocker is expected, item remains open and blocker is fixed.
- **Bug Backlog Compliance**: Not applicable.
- **Git workflow**: current feature branch `FB-048-typed-appointment-draft` created mandatory pre-hook `speckit.git.feature`.
- **MVP/US market/out-of-scope check**: The feature improves the reliability of MVP script recording services for US-oriented scheduling formatsand B2C service businesses; does not add post-MVP external calendar integration or return remote FB-028Advanced builder.

## Clarifications

### Session 2026-06-18

- Q: What cleanup boundary is acceptable for existing calendar data when switching to typed draft? A: Full calendarcleanup allowed: implementation may clear existing calendars, calendar settings, calendar events, appointment state andrelated runtime/test records if it simplifies migration.
- Q: What life cycle should an appointment draft have? A: Booking-aware lifecycle: `Collecting`, `ReadyForValidation`, `AwaitingConfirmation``Booked`, `Blocked`, `Failed`; coordinator explicitly updates draft status during validation and booking.
- Q: How to determine mandatory appointment fields from prompt? Evaluate the whole system prompt, including `Dialog instructions`and `Extraction rules`, but require explicit required/mandatory/must provide/before scheduling wording and only map supported draft fields `service`,`date`, `time`, `phone`, `name`, `email`.

## UI, navigation and coordination

- **Pages affected**: ChatWebApp transcript behavior only; Portal UI layout, `Calendars`, `Chat Templates`, `Sessions` and navigation do not change.
- **Shapes affected**: Nope.
- **Affected tables/lists**: There are no new tables/lists UIs; the existing Portal Sessions collected data view continues to show clean business JSON without internal appointment draft/provenance metadata.
- **Changes to sidebar/topbar/breadcrumbs/profile/search**: Nope.
- **UI alternatives that require harmonization**: No, because scope changes runtime extraction/booking orchestration, not layout, navigation, forms, tabs, modal/drawer choices or metrics/KPI blocks.
- **Selected and agreed decision**: No visible UI components; client-facing changes are limited to text responses in the existing ChatWebApp chat flow.
- **UILib reference examples**: Not applicable, a suitable UI/layout solution is not required; no new controls/pages UI is available.
- **Component style**: Existing ChatWebApp message list/input and Portal MVC/Razor views remain unchanged.
- **Portal UI Conventions**: Not applicable; tabs, confirmation dialogs and notifications are unchanged.

## User scenarios and verification

### User History 1 - Draft is updated via LLM extraction (Priority: P1)

As an end customer, I want to respond with natural short lines like "oil change," "July 3 at 1pm," "my phone."is 555..." and expect the chat to retain the meaning of these responses in the correct recording fields.

**Why is this a priority?**: Without typed draft, calendar flow continues to depend on generic string scan and loses the connection between service, date/time and required contact fields.

**Independent verification**: Calendar chat template triggers dialogue, client takes turns reporting service, date/timeand contacts; after each message typed appointment draft contains expected fields, missing fields and per-fiel d dProvenance without leaking metadata into clean business.

**Acceptance scenarios**:

1. **Dano.** chat template has active calendar and appointment extraction rules, ** when ** the customer reports the service in response**Then** draft field `service` is updated with this value, and `localDate` and `localStartTime` remainempty.
2. **Dano.** draft already has `service`, ** when** the client sends `July 3 at 1pm`, **then** draft updates only `localDate` and `localStartTime`, preserves `service`, and records the latest turn/provenance for changed fields.
3. **Dano.** prompt requires phone, name or email before scheduling, ** when ** the customer reports the relevant data,draft stores `contactPhone`, `clientName` or `email` and removes resolved fields from `missingFields`.
4. LLM extraction returns malformed JSON or values that do not match the appointment schema.Previous valid draft is kept and the chat continues with a safe clarification or provider pathwithout creating an event.

---

### User History 2 - Coordinator checks draft before creating an event (Priority: P1)

As a calendar chat template owner, I want a record to be created only after a server-side service check, mandatory fields, and calendar rules, even if the LLM has already understood the client’s intent.

**Why is this a priority?**: final booking must remain deterministic-only; otherwise calendar may store unsupported services, missing contact data or invalid slots.

**Independent verification**: backend tests feed complete and incomplete appointment drafts to coordinator and verify event creation or deterministic rejection for each rule category.

**Acceptance scenarios**:

1. **Dano.** draft has supported `service`, `localDate`, `localStartTime` and all prompt-required fields, ** when** slot is inside booking horizon and available, **then** coordinator exactly creates one `CalendarEvent`.
2. **Dano.** draft has unsupported `service`, ** when** client later supplies valid date/time, **then** event is not created and client receives unsupported-service guidance from deterministic coordinator.
3. **Dano.** draft lacks prompt-required `contactPhone`, `clientName` or `email`, ** when** service/date/time are otherwise valid, **then** event is not created client and receives a request for the missing field.
4. *Dano.** draft is complete but violates booking horizon, allowed weekdays, excluded dates, allowed hours, capacity orduplicate booking rules, **when ** coordinator evaluates it, **then ** event is not created and the existingdeterministic unavailable/horizon/duplicate behavior is used.
5. **Dano.** calendar requires confirmation before add, ** when** draft is complete and slot is available, ** then** coordinator asks for confirmation and creates the event only after explicit client confirmation.
6. **Dano.** coordinator evaluates a draft, ** when** fields are incomplete, ready, waiting confirmation, booked, blockedby rules or failed by extraction, **then** draft status reflects `Collecting`, `ReadyForValidation`, `AwaitingConfirmation`, `Booked`, `Blocked` or`Failed` respectively.

---

### User Story 3 - Corrections and suggested slot selection remain safe (Priority: P1)

As an end customer, I want to choose the offered slot or fix the previously said service so that the chat does not confuse the date with the service and does not get stuck in stale deterministic refusals.

**Why is this a priority?**: owner-reported failures came from stale values and generic scan behavior, including wrong responses like `we don't offer 07/01`.

**Independent verification**: regression tests cover suggested slot selection, stale unsupported service correction and invalid draft recovery.

**Acceptance scenarios**:

1. **Dano.** assistant offered `07/01 13:00`, `07/02 14:00`, `07/03 15:00`, ** when** client replies `the second one`, **then** draft updates only date/time to the second suggested slot and preserves service/contact fields.
2. **Dano.** draft has unsupported service from an earlier turn, ** when ** latest client message explicitly names anThe allowed service replaces the stale value before booking validation.
3. **Dano.** draft contains stale or invalid date/time, ** when** transcript contains a later clear valid date/time,merge rules restore/update from the latest valid source; if no clear value exists, coordinator asks a clarificationinstead of treating the stale value as a service or unsupported field.

### Border cases

- Calendar template has only `Dialog instructions` and no explicit `Extraction rules`; appointment draft extraction still uses calendar-specific schema while clean business JSON remains prompt-driven.
- Required appointment field detection works across the whole system prompt but only for active supported intake fields and explicit required/mandatory/must provide/before scheduling wording; incidental mentions of phone/name/email/service/date/time do not make a field required, and `notes` is not a booking-required field by default.
- Latest message is only a time, date, ordinal slot choice or confirmation; merge rules update the intended field from context and do not overwrite service/name/email/phone.
- LLM returns null for a previously valid field; null does not erase a valid field unless the latest client message is an explicit correction/removal.
- Client changes service after a date/time was chosen; coordinator revalidates allowed service and keeps date/time only if still applicable.
- Phone and email are PII; they can be stored in owner-scoped draft/event data but must not appear in Serilog messages, debug diagnostics or test artifact names.
- Existing `businessData` can still be exported and displayed as clean business JSON; appointment draft metadata must not leak into Portal collected fields.
- Existing calendars, calendar settings, calendar events, appointment state and related runtime/test records may be cleared during the transition if this simplifies migration to typed draft; chat transcripts and unrelated user/account data remain outside the cleanup scope.

## Requirements

### Functional requirements

- **FR-001**: For chat template with selected active calendar, the system MUST maintain a typed appointment draft separate from generic `businessData`.
- **FR-002**: Draft MUST contain typed core fields `service`, `localDate`, `localStartTime`, `contactPhone`, `clientName`, `email`, Z`notes`, extensible `extraFields`, ZZXPH8Z, and per-field ZZXPH9Z metadata.
- **FR-002A**: Draft MUST have an explicit booking-aware status with values `Collecting`, `ReadyForValidation`, `AwaitingConfirmation`, `Booked`, `Blocked` and `Failed`.
- **FR-003**: Appointment draft extraction MUST run through LLM-assisted extraction using full transcript, latestclient message, previous draft and prompt sections before deterministic booking is attempted for the latest turn.
- **FR-004**: LLM extraction response MUST be validated against an appointment draft schema and active supported fieldcatalog; invalid JSON, invalid date/time formats, unsupported `extraFields` keys, unknown top-level fields or type mismatchesMust not overwrite the last valid draft.
- **FR-005**: Merge rules MUST preserve previously valid non-null fields when the latest extraction returns null or ambiguous values, unless the latest client turns explicitly corrects that field.
- **FR-006**: Date/time or suggested-slot selection MUST update only `localDate` and `localStartTime` and MUST NOT overwrite `service`, `contactPhone`, `clientName`, `email`, ZZXPH6Z or unrelated ZZZZZ`extraFields`.
- **FR-007**: Draft values MUST NOT be derived by generic scan of arbitrary string values inside clean business JSON; coordinator must use typed draft fields for appointment booking.
- **FR-008**: The clean `businessData` JSON used by Portal Sessions, export and event notifications MUST remain a businessresult without internal fields such as draft provenance, coordinator diagnostics, `missingFields` service metadata orconfidence scores.
- **FR-009: Coordinator MUST validate prompt-derived allowed services before event creation and reject unsupported service with user-safe guidance.
- **FR-010**: Coordinator MUST validate required appointment fields derived from the whole system prompt and activesupported intake field catalog, including contact phone, client name and email when explicitly required by `Dialog instructions` or`Extraction rules`, before event creation.
- **FR-010A**: Required field detection MUST map only active supported intake fields. Initial built-in supported fieldsare `service`, `date`, `time`, `phone`, `name`Z and `email`; `notes` remain optional event-summary content andMUST NOT block booking unless a future explicit field-definition change makes an equivalent field active.
- **FR-010B**: Supported intake fields MUST be centrally extensible through Database-backed field definitions insteadof a permanently hard-coded parser list; future active fields may be collected into `extraFields` and participate inZZXPH1ZZ/required-field validation without changing clean `businessData`.
- **FR-011**: Coordinator MUST validate booking horizon, allowed weekdays, excluded dates, allowed time window, capacity, duplicate booking and confirmation-before-add before creating a `CalendarEvent`.
- **FR-011A**: Coordinator MUST update draft status as it validates and books: incomplete draft remains `Collecting`,complete draft becomes `ReadyForValidation`, confirmation-required draft becomes `AwaitingConfirmation`, successful event creation becomes complete`Booked`, deterministic rule rejection becomes `Blocked`, and schema/extraction failure becomes `Failed`.
- **FR-012**: If stale or invalid draft values cannot be restored from the latest valid draft/transcript, system MUST ask aclarification question or allow LLM conversation to continue, not create an event and not produce deterministicrefusals based on misclassified values.
- **FR-013**: LLM MUST NOT claim a slot is available, unavailable, checked or booked unless coordinator supplied that deterministic result.
- FR-014**: Final event creation MUST remain deterministic-only through existing calendar booking boundaries; LLM may update draft but cannot create `CalendarEvent`.
- **FR-015**: Existing calendar flows from `FB-047` and regressions from `FIX-038` through `FIX-042` MUST remain supported after switching coordinator input to typed draft.
- **FR-016**: Implementation MAY clear existing calendars, calendar settings, calendar events, appointment state and related runtime/test records during transition, but MUST NOT require preserving or migrating previous calendar/appointment runtime data.

### Authorization and security

- **AUTH-001**: No new user roles or policies; appointment draft access follows existing owner-scoped `ChatSession`, `ChatTemplateCalendarSetting` and ChatWebApp session/link authorization.
- **AUTH-002**: ChatWebApp runtime can update a draft only for the resolved session and selected calendar context; client input cannot choose arbitrary calendar, owner or draft identifiers.
- **AUTH-003**: Portal owner can view resulting session/event data only through existing owner-scoped session/calendar views; no new cross-owner data surface is introduced.
- **AUTH-004**: No new Portal POST forms are introduced; existing ChatWebApp message submission and server-side validation boundaries remain.
- **AUTH-005**: Phone, email, name, transcript excerpts and notes are treated as PII; logs and diagnostics must use safe identifiers and reason codes without raw contact values.
- **AUTH-006**: ASP.NET Core Identity password handling, roles and policies remain unchanged.

### Data and models

- **Substances**: `ChatSessionAppointmentDraft` for typed draft state; `AppointmentDraftFieldDefinition` for supported intake field catalog; existing `ChatSession`, `ChatMessage`, `ChatSessionStructuredDataState`, `ChatTemplateCalendarSetting`, `Calendar`, `CalendarEvent`.
- **Changes to ApplicationDbContext/EF Core models**: add owner/session-scoped appointment draft model linked one-to-one to `ChatSession`;explicit status enum ZZXPH1ZZ/ZZXPH2ZZ/ZZXPH3ZZ/coordinator/extraction/read/write/ZZXPH6ZZ; add Database-backed supported intake field definition model; update coordinator/extraction DTOs toread/write typed draft instead of parsing appointment fields from generic business JSON.
- **Source of business data**: Common MS SQL database via EF Core runtime data access; Portal and ChatWebApp continue using the same database.
- **Business settings/tariffs/limits**: no new tariff/quota settings added; allowed services remain prompt-managed ownerinstructions, while supported required-field candidates come from Database-backed active field definitions and becomerequired only when explicit requirement wording is present in the whole system prompt. Calendar rules remain in placeexisting calendar tables.
- **File configuration**: No new external connections, secrets or `.env.example` variables are required.

### Database and Database Project

- **Affected Database Project Objects**: add table such as `dbo.ChatSessionAppointmentDrafts` with `ChatSessionId` unique FK, required by `Status`constrained to `Collecting`, `ReadyForValidation`, `AwaitingConfirmation`, `Booked`, `Blocked` or `Failed`, typed nullable columns for `Service`,`LocalDate`, `LocalStartTime`, `ContactPhone`, `ClientName`, `Email`, `Notes`, `ExtraFieldsJson`, `MissingFieldsJson`, `FieldProvenanceJson`, ZZXPH19Z,`UpdatedByAiRunId`, optional `BookedEventId`, error fields and timestamps; add `dbo.AppointmentDraftFieldDefinitions` with active built-in definitions for`service`, `date`, `time`, `phone`, `name` and `email`; add indexes for session lookup, ZZXPH29Zdiagnostics and field-key lookup.
- **Expected schema diff**: additive Database project change for the appointment draft table, supported field definition table, constraints/defaults, FK to `dbo.ChatSessions` with cascade behavior aligned to session cleanup, optional `BookedEventId` FK/soft link without cascade cycles, built-in field-definition seed data and SQL project includes; no EF migrations or Code First schema management.
- **Transfer/backfill/cleanup of data**: migration/backfill of previous calendar/appointment runtime data is not required. Existing calendars, calendar settings, calendar events, appointment state and related runtime/test records may be cleared during transition if needed; cleanup must be documented in quickstart/plan before remote execution.
- **Risks of deleting/changing existing data**: high for environments with real calendar data because the feature permits clearing existing calendars, calendar settings, calendar events and appointment/runtime state; unrelated chats, transcripts, users, tariffs and non-calendar data must not be deleted. Remote cleanup requires explicit operator/owner approval and backup or rollback note before execution.
- **Remote target database for sync**: existing remote MS SQL target used by the Portal/ChatWebApp Database project schema compare/sync process; connection details remain environment-specific and are not stored in spec.
- **Checking plan after schema sync**: schema compare shows only expected appointment draft objects plus intentional cleanup scripts if approved; smoke query creates a session draft, updates typed fields and `extraFields`, validates FK/cascade, confirms built-in field definitions are active, confirms clean `ChatSessionStructuredDataStates.BusinessDataJson` remains separate, and confirms calendar event creation reads typed draft and records `BookedEventId` when configured.

## Observations and errors

- **Logated events**: appointment draft extraction requested/completed/failed, draft merge skipped due to invalid schema, coordinator rejected unsupported service/missing required field/rule violation, booking created and duplicate ignored; logs include safe IDs and reason codes only.
- Runtime service debug panel**: not used by default; if later used for this flow, messages must be sanitized, runtime-only, bound and without DB persistence.
- **User errors**: ChatWebApp uses existing message flow to ask for missing service/date/time/phone/name/email, explain unsupported services, show deterministic unavailable/horizon messages and request confirmation when required.
- **Developer/operational errors**: invalid extraction responses log redacted preview or category only; schema validation and merge failures are diagnosable by session/draft IDs without raw transcript, phone, email or notes.

## Criteria for success

### Measurable results

- **SC-001**: In regression scenarios, 100% of selected date/time replies preserve the previously collected supported service and contact fields instead of overwriting them.
- **SC-002**: In regression scenarios, 100% of unsupported-service, missing-phone, missing-name, missing-email, out-of-horizon, excluded-date, capacity and duplicate cases create zero calendar events and return a user-safe response.
- **SC-003**: A valid appointment with supported service, required contact fields and available slot can be completed from natural client messages in under 6 client turns.
- **SC-004**: Suggested slot selection by ordinal or repeated slot text creates the selected event in 100% of covered tests and never changes service to a date/time value.
- **SC-005**: Portal Sessions and exports continue to show clean business JSON without draft provenance or internal coordinator fields in 100% of covered display/export checks.
- **SC-006**: No LLM-authored response claims availability or booking unless the server has supplied a deterministic booking result in the same turn.
- **SC-007**: In covered lifecycle tests, draft status matches the latest coordinator outcome in 100% of collecting, ready, confirmation, booked, blocked and failed cases.
- **SC-008**: In prompt parsing tests, explicit required wording for supported fields blocks booking when missing, while incidental mentions of the same fields do not block booking in 100% of covered cases.

## Verification plan

- **Minimum local inspection**: `dotnet build Portal.sln --no-restore` or documented project-level fallback if Database tooling blocks solution build.
- **Backend checks**: add/update `Portal.Tests` with filter `FB048|FB047|FIX042|FIX041|FIX040|FIX039|FIX038|StructuredDataCollection` covering typed draft schema validation, field-definition catalog, merge rules, suggested-slot selection, stale correction, required fields, no invented availability/booking prompt guard, calendar rule failures and final deterministic booking.
- **UI checks**: add/update ChatWebApp Playwright regression in `Portal.UiTests/FB-048-typed-appointment-draft.cs`; verify allowed-service chat completes in under 6 client turns, suggested slot selection, phone/name/email required fields, unsupported-service message, calendar-rule failure, no LLM-authored availability/booking claim without deterministic server result and absence of raw diagnostics. No layout/UILib visual changes are expected; browser launch must use `Portal.UiTests/UiBrowserLauncher.cs`.
- **Launching UI tests**: check the `GET http://localhost:64921/Chats`; if the Portal is not running, raise the `docker compose -f Util/docker-compose.yml up --build -d` stack, wait for the `/Chats`, run the `dotnet test Portal.UiTests/Portal.UiTests.csproj --settings Portal.UiTests/portal-ui.local.runsettings --filter FB048`, then stop the compose stack if it was raised only for the test.
- **Testing `.env.example`**: Not applicable, the feature does not add external connections/integration.
- **Database checks**: build Database project, run schema compare/sync review, verify expected draft table/constraints/indexes only, verify no EF migrations are added, and run post-sync smoke checks for draft persistence and clean business JSON separation.
- **Feature Backlog closeout**: After successful checks, update `docs/Feature-Backlog.md` item `FB-048` to `[x]` and enable itchange to final commit; if item remains `[ ]`, specify blocker and do not call feature completed.

## Assumptions

- `FB-048` intentionally supersedes the ad hoc appointment parsing fixes from `FIX-038` through `FIX-042` by making typed draft the coordinator input, while preserving their user-visible behaviors as regressions.
- Calendar appointment draft is an internal runtime state and is not a replacement for owner-defined clean business JSON.
- Prompt-derived required fields are initially limited to active built-in appointment intake fields relevant to booking in this feature: service, date, time, contact phone, client name and email; `notes` is not a required-field candidate by default.
- A prompt field is required for booking only when the whole system prompt contains explicit requirement wording for an active supported field definition; casual mentions stay advisory/conversational.
- The supported intake field catalog is Database-backed so future fields can be activated and stored in `extraFields` without leaking into clean business JSON.
- US-style natural scheduling phrases remain the priority because the product currently targets US market service businesses.
- Clearing existing calendars, calendar settings, calendar events, appointment state and related runtime/test records is acceptable as a transition aid and must be documented before execution.
