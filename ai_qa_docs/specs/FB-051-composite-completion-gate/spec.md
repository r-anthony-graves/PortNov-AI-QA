# Composite completion gate for structured data and appointments

**Feature Branch**: `FB-051-composite-completion-gate`  
**Created.**: 2026-06-20  
**Status**: Draft  
**Input description**: ``FB-051: Change request - composite completion gate for structured data and appointments'':The completion of the chat session should take into account all included flow: prompt-based `StructuredData` and calendar appointment booking.Structured-only chat ends after complete structured state; appointment-only chat after successful booking; mixedChat only after both conditions are met. Server-authored calendar replies should use the same gate.send completion message/summary/ChatCompleted to composite success and distinguish completion reason.

## Purpose and boundaries

- **Purpose of the user script**: The end client sees `This chat is complete` and receives the completion message only after the end user has completed the process.Real business flows are completed; Portal owner receives `ChatCompleted`, summary, export/webhook/email triggers and analyticsOnly for truly completed sessions.
- **Outside the region**: new Portal pages, new navigation elements, new controls/settings/toggles UI, visual layout changeChatWebApp/Portal, change of appointment draft schema, change of structured data schema, new Database objects, EF migrations,External calendar integrations, payments/reminders, change of booking validation rules from ZZXPH0ZZ/ZZXPH1ZZ.
- **User roles affected**: End client of ChatWebApp; authorized owner of Portal that tracks sessioncompletion, collected fields, exports/webhooks/email events and analytics; operator/developer through existing diagnostics/debug traces.
- **BRD compliance**: implements `docs/Product.Name-BRD.md` sections 4 "Overview solution flow", 5.2.1 "Completion message template",5.2.3 "Data Retrieval Rules", 5.4 "AI Dialogue Engine", 5.6 "Actions to End Chat", 5.9.2 "Metrics of Chats and Metrics".Sessions”, 6.3 `US-011`, 6.5 ZZXPH2ZZ/ZZXPH3ZZ/ZZXPH4ZZ, 7 “Non-functional requirements”.
- **backlog correspondence**: `docs/Feature-Backlog.md`, item `ZFB-051: Change request - composite completion gate for structured data and appointments'.
- **Backlog closeout**: After successful implementation of item `FB-051` in `docs/Feature-Backlog.md` should be updated to `[x]` until final commit; if blocker is expected, item remains open and blocker is fixed.
- **Bug Backlog Compliance**: Not applicable.
- **Git workflow**: The current feature branch of `FB-051-composite-completion-gate` created through the Spec Kit git extension to changes to the spec/plan/production- code.
- **MVP/US market/out-of-scope check**: Ficha refines MVP runtime completion for prompt-based data intake and service appointmentBooking important to US service businesses. It does not add post-MVP Google Calendar, reminders, payments, teamworkflows or advanced branching.

## UI, navigation and coordination

- **Pages affected**: ChatWebApp existing chat screen only through existing completed-state behavior and completion message visibility; Portal pages are affected only by existing completed session data/analytics/event notifications.
- **Shapes affected**: Nope.
- **Affected tables/lists**: No new UI tables/lists; existing Sessions list/detail may show completed status through already implemented fields.
- **Changes to sidebar/topbar/breadcrumbs/profile/search**: Nope.
- **UI alternatives that require harmonization**: Not because feature changes backend completion decision and existing ChatWebApp completion state, not layout, tabs, modal/drawer/page choices, forms, metrics widgets or navigation.
- **Selected and agreed decision**: Don't add a new UI. Existing ChatWebApp completed state remains the only client-facing completion surface; tests verify it is not shown early and appears after composite success.
- **UILib reference examples**: Not applicable; there is no suitable new UI/navigation option, so `UILib/*.html` examples are not used as design input for this feature.
- **Component style**: existing ChatWebApp message list/status and Portal MVC/Razor session surfaces remain unchanged; `_Layout`, `_Navigation`, `_TopNavbar`, Bootstrap/INSPINIA and Font Awesome are not modified.
- **Portal UI Conventions**: `docs/Portal-UI-Conventions.md` Complied with: tabs, confirmation dialog and notifications are not changed; state-changing Portal POST actions are not added.

## User scenarios and verification

### User History 1 - Structured-only completion remains compatible (Priority: P1)

As the owner of a regular prompt-based chat without a calendar, I want the chat to end after successfully collecting all structured fields, as before.

**Why is this a priority?**: FB-051 must not break the core MVP value from FB-027: complete a simple structured data chat after a full clean business JSON.

**Independent verification**: create a chat template with an explicit `### Extraction rules ###`, without an active calendar; after a client messageprovider returns `StructuredDataState.Status = Completed` and ZZXPH2Z; session becomes completed, completion message appears, summary and `ChatCompleted`dispatch are requested.

**Acceptance scenarios**:

1. **Dano.** chat template contains a valid `### Extraction rules ###` marker with non-empty rules and does not have an active calendar assignment,When the structured state becomes `Completed` and `IsComplete = true`, then the composite gate ends the session withstructured-only completion reason.
2. **Dano.** structured flow enabled, ** when** structured state absent, `Pending`, `Failed`, `Completed` with `IsComplete = false` orextraction rules marker invalid/empty, then ** session remains active and ChatWebApp does not show `This chat is complete`.

---

### User Story 2 - Appointment-only completion after successful recording (Priority: P1)

As the end client of a calendar chat without business extraction rules, I want the chat to end after server-owned successful booking, rather than depending on the structured data state.

**Why is this a priority?**: After ZZXPH1ZZ/ZZXPH2ZZ calendar booking is a self-supported flow; the absence of `Extraction rules` should not prevent the completion of the appointment-only script.

**Independent verification**: chat template has active calendar assignment and no explicit extraction rules; coordinator books appointment or detects duplicate that moves draft to `Booked`; composite gate completes session with appointment-only reason.

**Acceptance scenarios**:

1. **Dano.** active calendar assignment exists and structured flow is not enabled, ** when** `ChatSessionAppointmentDraft.Status == Booked`, **then** session completes with appointment-only completion reason.
2. **Dano.** calendar requires confirmation, ** when** coordinator returns `NeedsConfirmation` or draft status is `AwaitingConfirmation`, **then** session remains active until client confirmation leads to `Booked`.
3. **Dano.** coordinator returns `NeedsMoreInformation`, `NeedsConfirmation`, `Unavailable`, `OutsideBookingHorizon` or `InvalidCalendar`, ** when** a server-authored reply is persisted, **then** session remains active and client may continue.

---

### User Story 3 - Mixed chat ends only after both flow (Priority: P1)

As a calendar chat owner with `Extraction rules`, I want the chat not to close after one successful flow while the second flow still requires data or confirmation.

**Why is this a priority?**: premature completion loses data, skips booking, or fires `ChatCompleted` before export/webhook/email payload is business-ready.

**Independent verification**: active calendar + explicit extraction rules; run scenarios where only structured flow succeeds, only appointment flow succeeds, and both succeed. Only the combined success scenario completes.

**Acceptance scenarios**:

1. **Dano.** structured state complete but appointment draft is `Collecting`, `ReadyForValidation`, `AwaitingConfirmation`, `Blocked` or `Failed`, ** when** turn finishes, **then** session remains active.
2. **Dano.** appointment draft is `Booked` but structured state is absent, pending, failed or incomplete, ** when ** turnThe session remains active and chat can continue collecting missing structured fields.
3. **Dano.** structured flow is complete and appointment draft is `Booked`, ** when** the same composite gate runs innormal provider or server-authored calendar branch, **then** session completes with combined structured+appointmentreason.

---

### Server-authored calendar branch uses the same completion side effects (Priority: P1)

As the owner of Portal, I want the appointment booking performed by the deterministic coordinator to run the same booking.completion side effects: completion message, summary, `ChatCompleted`, status and analytics.

**Why is this a priority?**: current server-authored branch is the path where calendar booking often finishes, so hardcoded `IsSessionCompleted = false` causes missed completion actions.

**Independent verification**: coordinator returns `Booked`/`DuplicateBooking` and composite gate sees all enabled flows complete; server-authored stream returns completion state, generated completion message is persisted if configured, summary generation and event dispatch are requested once.

**Acceptance scenarios**:

1. **Dano.** calendar server-authored reply books an appointment and all enabled flows are complete,** when** reply isThe same completion decision marks session completed, persists configured completion message whenquota allows, requests summary generation and dispatches `ChatCompleted`.
2. **Dano.** completion was already applied for the session, ** when** retry/repeated client message or duplicate booking pathcompletion side effects remain idempotent and are not dispatched twice.

### Border cases

- No supported flow enabled: no explicit extraction rules and no active calendar assignment means composite gate must not auto-complete the session.
- Explicit structured flow marker: only a valid, non-empty `### Extraction rules ###` section enables structured flow; fallback parsing of the whole prompt without the marker must not accidentally enable completion gating.
- Active appointment flow: only active calendar assignment for the session owner/template enables appointment flow; appointment intent or stale draft without active calendar must not block structured-only completion.
- Inactive, archived or missing calendar: appointment flow is not successful; if assignment is not active, it does not block structured-only completion.
- Duplicate booking: `AppointmentBookingStatus.DuplicateBooking` is success only when coordinator leaves or moves `ChatSessionAppointmentDraft.Status` to `Booked` and links/identifies an active existing event for this session.
- Confirmation-required calendars: `NeedsConfirmation` and `AwaitingConfirmation` are intermediate states and must not complete the chat.
- Appointment blocked/failed states: `Collecting`, `ReadyForValidation`, `AwaitingConfirmation`, `Blocked` and `Failed` must not complete the chat.
- Structured extraction failure after appointment booked: mixed chat remains open; appointment-only chat may complete if structured flow is not enabled.
- Completion message quota failure: session may still complete as in current structured-only behavior; skipped completion message is logged safely and summary/event dispatch still follows the completed session state.
- Bot paused: no extraction/coordinator/completion gate should run for that paused turn beyond existing operator-attention behavior.

## Requirements

### Functional requirements

- **FR-001: System MUST replace simple structured-only completion decision with composite completion gate for chat sessions.
- **FR-002**: Composite gate MUST be considered structured flow enabled only when chat template contains a valid, explicit and non-empty `### Extraction rules ###` section.
- **FR-003**: Structured flow MUST be considered successful only when `ChatSessionStructuredDataState.Status == Completed` and `ChatSessionStructuredDataState.IsComplete == true`.
- **FR-004**: Composite gate MUST be considered appointment flow enabled only when the chat template has an active calendar assignment for the same owner/template.
- FR-005: Appointment flow MUST be considered successful only when `ChatSessionAppointmentDraft.Status == Booked`.
- **FR-006**: `AppointmentBookingStatus.DuplicateBooking` MUST be treated as appointment success only through the existing coordinator invariant that sets the draft to `Booked` for an existing active session event.
- **FR-007: Composite gate MUST complete a session only if at least one supported flow is enabled and every enabled flow is successful.
- **FR-008: Structured-only sessions MUST be complete after structured success without requiring appointment intent, draft or calendar state.
- **FR-009**: Appointment-only sessions MUST be complete after booked appointment without requiring `StructuredDataState`.
- **FR-010**: Mixed structured+appointment sessions MUST remain active until both structured success and appointment success are true.
- **FR-011**: Composite gate MUST NOT complete sessions for appointment draft states `Collecting`, `ReadyForValidation`, `AwaitingConfirmation`, `Blocked` or `Failed`.
- **FR-012**: Composite gate MUST NOT complete sessions for coordinator outcomes `NeedsMoreInformation`, `NeedsConfirmation`, `Unavailable`, `OutsideBookingHorizon`, `InvalidCalendar` or `NoAction`.
- FR-013: Normal provider response branch and server-authorized calendar branch MUST call the same completiondecision and produce consistent session state, completion reason, summary generation and `ChatCompleted` dispatch behavior.
- **FR-014**: Server-authored calendar replies MUST NOT hardcode `IsSessionCompleted = false`; after ZZXPH1ZZ/valid duplicate booking they MUST apply composite gate and return the actual completion state.
- **FR-015**: When composite gate completes a session, system MUST set `ChatSession.AiState = Completed`, `ChatSession.Status = CompletedPlaceholder`, `CompletedUtc`, `UpdatedUtc` and a reason that distinguishes structured-only, appointment-only and combined completion.
- **FR-016**: When composite gate completes a session, system MUST preserve current completion side effects: persistconfigured completion message when allowed, generate summary, and dispatch `ChatCompleted` once.
- **FR-017**: Completion decision MUST be idempotent: repeating the same message, duplicate booking or retry must not duplicate summary generation, completion persistence or event dispatch message.
- **FR-018**: Completion gate MUST NOT use `StructuredDataState.IsComplete` to allow or block calendar booking; it only evaluates final session completion after booking/structured updates.
- **FR-019**: Completion gate MUST NOT copy/sync fields between `AppointmentDraft` and `StructuredDataState`.
- **FR-020**: For paused bot turns, system MUST keep existing behavior: persist client message, skip extraction/coordinator/completion gate and avoid auto-completing the session.
- **FR-021**: ChatWebApp MUST show `This chat is complete` only after the persisted session is completed by the composite gate.

### Authorization and security

- **AUTH-001**: No new roles, policies or owner permissions are introduced; completion evaluation uses existing session/template/calendar ownership boundaries.
- **AUTH-002**: ChatWebApp clients cannot choose flow enablement, calendar id, completion reason or summary dispatch; these are derived server-side from template settings, active calendar assignment and persisted runtime states.
- **AUTH-003**: No new Portal POST/state-changing actions are introduced; existing CSRF/Identity behavior remains unchanged.
- **AUTH-004**: Completion logs/debug entries must use safe IDs, reason codes and state names without raw phone, email, name, notes, full transcript, secrets or provider credentials.

### Data and models

- **Substances**: existing `ChatSession`, `ChatMessage`, `ChatSessionStructuredDataState`, `ChatSessionAppointmentDraft`, `ChatTemplate`, `ChatTemplateCalendarSetting`, `Calendar`, `CalendarEvent`, `ChatSessionSummary`, `ChatSessionAiRun`, event notification records.
- **Changes to ApplicationDbContext/EF Core models**: No expected changes; feature uses existing session, structured state, appointment draft and calendar assignment models.
- **Source of business data**: shared MS SQL database through EF Core runtime data access for Portal and ChatWebApp.
- **Business settings/tariffs/limits**: no new business setting/toggle. Existing template `Extraction rules`, calendar assignment and calendar confirmation setting remain authoritative.
- **File configuration**: no new `.env.example` variables, secrets, bootstrap parameters or external connections.

### Database and Database Project

- **Affected Database Project Objects**: Nope.
- **Expected schema diff**: No; existing `ChatSessions.CompletionReason`, `ChatSessionStructuredDataStates`, `ChatSessionAppointmentDrafts`, `ChatTemplateCalendarSettings` and calendar tables are sufficient.
- **Transfer/backfill/cleanup of data**: No need.
- **Risks of deleting/changing existing data**: Behavioral risk is delayed completion for mixed chats until both flows complete.
- **Remote target database for sync**: No need, because no schema diff is planned.
- **Checking plan after schema sync**: Verify no Database project diff, no EF migrations and no ApplicationDbContext mapping changes unless implementation discovers a blocker and updates spec first.

## Observations and errors

- **Logated events**: safe Serilog/debug entries for composite gate evaluation and result: enabled flow flags, structured status/isComplete, appointment draft status, coordinator outcome category when available, completion reason, and idempotency skip reason.
- **Runtime service debug panel**: not extended. Existing FB-049 persisted Chat Session Debug Panel may recordsanitized deterministic decision entries; footer runtime-only debug panel is not required.
- **User errors**: incomplete flow states keep existing recoverable chat behavior: missing-info prompts, confirmation prompts, unavailable/horizon messages, or normal provider follow-up. The user sees completed state only after composite success.
- **Developer/operational errors**: unexpected missing states or impossible combinations are logged with session/template/calendar IDs and reason codes; raw PII-heavy payloads are not logged.

## Criteria for success

### Measurable results

- **SC-001**: In 100% covered structured-only scenarios, session completion remains compatible with current behavior when structured state is `Completed` and `IsComplete = true`.
- **SC-002**: In 100% covered appointment-only scenarios, a booked appointment completes the session without requiring structured state.
- **SC-003**: In 100% covered mixed scenarios, session remains active when only one of structured data or appointment flow is complete.
- **SC-004**: In 100% covered mixed success scenarios, session completes only after both structured data and appointment flow are successful.
- **SC-005**: In 100% covered confirmation/unavailable/blocked calendar scenarios, ChatWebApp does not show `This chat is complete`.
- **SC-006**: In 100% covered server-authored booking scenarios, `Booked`/valid duplicate booking applies the same summary/event/completion-message behavior as the normal provider branch.
- **SC-007**: Completion reason is populated with one of the agreed structured-only, appointment-only or combined categories in all covered completed sessions.

## Verification plan

- **Minimum local inspection**: `dotnet build Portal.sln --no-restore` or documented project-level fallback if local Database tooling blocks solution build.
- **Backend checks**: add/update `Portal.Tests` with filter `FB051|CompletionDetection|CalendarAppointment|ChatOrchestration` covering structured-only compatibility, appointment-only completion, no-flow no-completion, no-calendar structured completion, mixed incomplete permutations, mixed combined success, confirmation/unavailable/invalid calendar non-completion, duplicate booking success through draft `Booked`, server-authored completion side effects and idempotency.
- **UI checks**: add/update `Portal.UiTests/FB-051-composite-completion-gate.cs` to verify ChatWebApp does not show `This chat is complete` before both mixed flows complete and shows completed state only after composite success. Browser launch must use `Portal.UiTests/UiBrowserLauncher.cs`; no new UI layout/UILib pattern is introduced.
- **Pre-fix UI Verification for Bugfix**: Not applicable.
- **Post-fix UI Verification for Bugfix**: Not applicable.
- **Git branch/commit for bugfix**: Not applicable.
- **Launching UI tests**: Check `GET http://localhost:64921/Chats`; if the Portal is not running, raise the `docker compose -f Util/docker-compose.yml up --build -d` stack, wait for `/Chats`, run the `dotnet test Portal.UiTests/Portal.UiTests.csproj --settings Portal.UiTests/portal-ui.local.runsettings --filter FB051`, then stop the compose stack if it was raised only for the test.
- **Testing `.env.example`**: The feature does not add external connections, secrets or environment variables.
- **Database checks**: Verify no EF migrations and no `Database` project schema changes are added.
- **Feature Backlog closeout**: after successful implementation and verification, update only `docs/Feature-Backlog.md` item `FB-051` to `[x]` before final commit. If implementation is blocked, leave `[ ]` and document blocker/residual risk.

## Assumptions

- `FB-050` orchestration order is available: appointment draft update and structured data update happen before calendar coordinator validation on active calendar turns.
- `ChatSessionAppointmentDraft.Status == Booked` is the canonical appointment success signal; `AppointmentBookingStatus.DuplicateBooking` must be reflected through that draft status.
- Active calendar assignment means owner/template assignment points to an active calendar; archived/inactive/missing calendars are not successful appointment flow.
- Explicit extraction rules are identified by the project prompt section marker `### Extraction rules ###`; fallback parser behavior for missing marker is not sufficient to enable structured completion gate.
- Existing completion message, summary and event dispatch behavior from structured-only completion is the baseline to reuse for appointment and combined completions.
