# Feature specification: Parallel StructuredData collection in calendar chats

**Feature Branch**: `FB-050-parallel-structureddata-calendar`
**Created.**: 2026-06-20
**Status**: Draft
**Input description**: "Change request - parallel StructuredData collection in calendar chats. For chat templates withactivate both extraction flow on each client message to calendar coordinatorvalidation: `AppointmentDraft` update and `StructuredData` update. For chat templates without an active appointment draft flow calendarSuch chats continue to use only the usual `StructuredData` collection path. The `AppointmentDraft` remainsThe only source of truth for deterministic booking. `StructuredDataState` is used separately as a business showcase for Portal`Collected fields`, export/webhooks/visibility and does not affect booking. With server-authored coordinator, the LLM response bypass is saved.When the structured data changes, realtime `collectedFieldsChanged` must be sent.

## Purpose and boundaries

- **Purpose of the user script**: the owner of calendar-enabled chat template receives simultaneously reliable deterministicbooking projection (`AppointmentDraft`) and updated business showcase `Collected fields` (`StructuredDataState.BusinessDataJson`) in one client turn, including turns wherecalendar coordinator bypass and regular LLM response server-authored response.
- **Outside the region**: new Portal pages, change layout of `Collected fields` block, separate appointment draft displayin Portal UI, synchronization of values between `AppointmentDraft` and `StructuredDataState`, conflict resolution between two projections`StructuredDataState.IsComplete` on booking, new business settings/toggles to disable the second extraction flow, new DB scheme, EF migrations,external calendar integrations, changing the ChatWebApp visual interface.
- **User roles affected**: End client of ChatWebApp as a dialogue participant; authorized owner of Portal who observes `Collected fields` and calendar booking result; operator/developer through existing diagnostics/debug traces.
- **BRD compliance**: supports `docs/Product.Name-BRD.md` Sections 5.2.3 "Data Extraction Rules", 5.4 "AI Dialogue Engine", 5. 9."Customer Metrics and Integration with ELK", `US-004` "Setting up Extraction Rules", `US-011` "Chat Pass", `US-018`"Session details" and `US-019` "Data export".
- **backlog correspondence**: `docs/Feature-Backlog.md`, `ZFB-050: Change request - parallel StructuredData collection in calendar chats`.The number has been changed from the conflicting `FB-049` because `ZFB-049: Detailed log of the dialogue in the Chat Session Debug Panelclosed.
- **Backlog closeout**: After successful implementation of item `FB-050` in `docs/Feature-Backlog.md` should be updated to `[x]` until final commit; if blocker is expected, item remains open and blocker is fixed.
- **Bug Backlog Compliance**: Not applicable.
- **Git workflow**: current feature branch `FB-050-parallel-structureddata-calendar`.
- **MVP/US market/out-of-scope check**: The feature improves the MVP service entry script for US-oriented service businesses by keeping the out-of-scope boundaries of ZZXPH0ZZ/ZZXPH1ZZ: Google Calendar, payments, reminders and advanced branching not added.

## Clarifications

### Session 2026-06-20

- Q: How should FB-050 behave when `BotControlState.Paused`? A: Do not run `StructuredData` or `AppointmentDraft`; only persist client message and do not call coordinator.

## UI, navigation and coordination

- **Pages affected**: existing Portal Chat Session Details/online view only in part of the existing `Collected fields` block;ChatWebApp transcript behavior can receive server-authored calendar responses without the usual provider response.
- **Shapes affected**: Nope.
- **Affected tables/lists**: No new tables/lists in the UI; the existing `Collected fields` block continues to show only `StructuredDataState.BusinessDataJson`.
- **Changes to sidebar/topbar/breadcrumbs/profile/search**: Nope.
- **UI alternatives that require harmonization**: No, because the owner has explicitly set no changes to Portal UI; appointment draft is not displayed as a separate block, and `Collected fields` remains an existing business JSON showcase.
- **Selected and agreed decision**: no new UI controls/pages; realtime `collectedFieldsChanged` is only used to update alreadyThe existing `Collected fields` block even if the calendar coordinator returned the server-authorized response and the normal LLM response wasbypassed.
- **UILib reference examples**: Not applicable because no new layout/navigation/component is selected. The existing UI remains within the framework of previously implemented Chat Session conventions.
- **Component style**: existing `_Layout`, `_Navigation`, `_TopNavbar`, Bootstrap/INSPINIA, Font Awesome and Chat Session Razor views do not change, except for possible test selectors/assertions if they already exist.
- **Portal UI Conventions**: `docs/Portal-UI-Conventions.md` complied with: tabs, confirmation dialog and notifications not affected; state-changing Portal POST actions not added.

## User scenarios and verification

### User History 1 - Update both projections to booking validation (Priority: P1)

As a calendar-enabled chat template owner, I want each client message to update both `AppointmentDraft` and `AppointmentDraft` first.owner-defined `StructuredData`, and then calendar coordinator accepted deterministic booking decision.

**Why is this a priority?**: Without this calendar turn can end with a server-authored booking/clarification response prior to the clean business JSON update, and Portal `Collected fields`, export/webhooks/visibility will lag behind the actual dialogue.

**Independent verification**: calendar chat template with active calendar and `### Extraction rules ###` receives client message; after processing to coordinator validation, `ChatSessionAppointmentDraft` and `ChatSessionStructuredDataState` are updated, and coordinator uses only draft.

**Acceptance scenarios**:

1. **Dano.** chat template with active calendar and owner-defined `Extraction rules`, ** when** client sends a message withappointment details and business fields, **then** `AppointmentDraft` and `StructuredDataState.BusinessDataJson` are updated to calendar coordinator validation.
2. **Dano.** coordinator returns `NeedsMoreInformation`, `Unavailable`, `NeedsConfirmation` or `Booked`, ** when**The usual LLM response bypass is **then** changes to `StructuredDataState` are saved and available in Portal `Collected fields`.
3. **Dano.** chat template without an active calendar, ** when * the client sends a message, ** then * appointment draft flow does not execute, and the usual `StructuredData` collection path retains the same behavior.
4. **Dano.** bot control state is paused, ** when** the client sends a message, ** then** the system saves the client message but does not run `StructuredData`, `AppointmentDraft` or calendar coordinator.

---

### User History 2 - Keep booking and business data independent (Priority: P1)

As a calendar chat owner, I want booking to remain deterministic-only based on `AppointmentDraft` and clean business data to remain a standalone showcase for Portal, export and webhooks.

**Why is this a priority?**: FB-048 separated typed appointment draft from clean business JSON precisely to avoid stale/generic scan errors; FB-050 should not return booking dependence on `StructuredDataState`.

**Independent verification**: create scenarios with divergent values in draft and business JSON, with `StructuredDataState.IsComplete = false/true`, and with structured extraction failure; coordinator outcome should depend only on draft and calendar rules.

**Acceptance scenarios**:

1. **Dano.** `AppointmentDraft` contains valid booking fields, and `StructuredDataState.BusinessDataJson` contains different or incomplete business fields, **when** coordinator validates booking, **then** booking decision uses draft only.
2. **Dano.** `StructuredData` extraction ended in error after successful `AppointmentDraft` update, ** when** coordinator can validatebooking flow continues and structured extraction failure remains diagnostic/debug trace only.
3. **Dano.** `StructuredDataState.IsComplete` does not block, allow or alter booking.

---

### User History 3 - Update Portal Collected fields with server-authored responses (Priority: P2)

As a Portal owner watching an active session, I want to see new collected fields without manual refresh.turns, where the calendar coordinator sent a server-authorized response and there was no conventional LLM response.

**Why is this a priority?**: Owner-facing session visibility should reflect collected business fields, regardless of whether the turn provider chat has continued or the deterministic calendar coordinator has been completed.

**Independent verification**: via Portal realtime test open Chat Session Details/online view, process calendar turn with`Extraction rules` and server-authored coordinator response, wait for `collectedFieldsChanged` and make sure that the `Collected fields` block showsUpdated business JSON.

**Acceptance scenarios**:

1. **Dano.** calendar chat with `Extraction rules` and owner observes session details, ** when** client turn updates `StructuredDataState` andCoordinator returns server-authored response, **then** Portal receives `collectedFieldsChanged` and updates existing `Collected fields`.
2. **Dano.** owner-defined `Extraction rules` list only business fields, ** when** appointment draft contains service/date/time/contactPortal `Collected fields` does not display appointment draft values unless rulesexplicitly requested them.

### Border cases

- Bot paused: client message is accepted and persisted, but `StructuredData` collection, `AppointmentDraft` update and calendar coordinator are not executed.
- No `### Extraction rules ###`: `StructuredData` collection is skipped as today; appointment draft still runs only for active calendar assignment.
- Inactive/archived/missing calendar: appointment draft flow is skipped or fails safely per existing calendar rules; non-calendar structured collection remains available.
- Structured extraction provider failure must not prevent coordinator from using a successfully updated draft.
- Appointment draft provider failure means coordinator should not book from invalid/new missing draft data; ordinary provider chat may continue if no deterministic safe response exists.
- Two LLM extraction calls add latency/cost for calendar chats; this is accepted for this change request and no toggle is added.
- Debug log from FB-049 should capture both extraction flows and any structured extraction error when debug capture is enabled for the owner.

## Requirements

### Functional requirements

- **FR-001**: For chat templates with an active calendar, the system MUST run `AppointmentDraft` update and `StructuredData`update on each accepted client message before the first calendar coordinator validation, unless bot paused.
- **FR-002**: For chat templates without an active calendar, the system MUST NOT start appointment draft flow and MUST keep the existing normal `StructuredData` collection path.
- **FR-003**: `AppointmentDraft` MUST remain the only source of truth for deterministic booking: event creation,availability, booking horizon, allowed services, required appointment fields, confirmation and duplicate booking mustuse draft and calendar rules only.
- **FR-004**: `StructuredDataState.BusinessDataJson` MUST be used only as clean owner-visible business data for Portal `Collected fields`, export,webhooks and visibility; it must not affect booking readiness or booking permission.
- **FR-005**: `AppointmentDraft` and `StructuredDataState.BusinessDataJson` MAY diverge and the system MUST NOT have copy/sync fields between them or require conflict resolution.
- **FR-006**: If `AppointmentDraft` update succeeds but `StructuredData` extraction fails, calendar coordinator MUST continue validation/booking from draft when draft is usable; structured failure must be logged/debugged safely.
- **FR-007**: If coordinator returns server-authored response and bypasses normal LLM response, the system MUST still persist any successful `StructuredDataState` update from the same client turn.
- **FR-008**: If successful `StructuredDataState` update occurs in a server-authored coordinator turn, the system MUST publish existing realtime `collectedFieldsChanged` notification for the owner/session.
- **FR-009**: `StructuredData` MUST collect only fields explicitly requested by owner `### Extraction rules ###`; appointment draft values mustnot appear in `Collected fields` unless those fields are explicitly requested by extraction rules.
- **FR-010**: `StructuredDataState.IsComplete` MUST NOT affect calendar booking decision, confirmation requirement, duplicate handling or event creation.
- **FR-011**: Existing FB-048 prompt/draft separation and coordinator deterministic-only guarantees MUST remain intact.
- **FR-012**: No new user-visible UI controls, settings or feature toggles are introduced for this change request.
- **FR-013**: If `BotControlState.Paused`, the system MUST only persist accepted client message and MUST NOT run `StructuredData` collection, `AppointmentDraft` update or calendar coordinator for that turn.

### Authorization and security

- **AUTH-001**: No new roles, policies or owner permissions are introduced; runtime updates remain scoped to the resolved ChatWebApp session/link and Portal owner-scoped session views.
- **AUTH-002**: No new Portal POST/state-changing actions are introduced; ChatWebApp message submission uses existing session token/link protection.
- **AUTH-003**: Existing Identity password, role and user APIs remain unchanged.
- **AUTH-004**: Clean business JSON, appointment draft and debug traces may contain client-provided PII; Serilog and diagnostics must use safe identifiers/reason codes and avoid raw phone/email/name/transcript unless already protected by owner-scoped debug panel rules.

### Data and models

- **Substances**: existing `ChatSession`, `ChatMessage`, `ChatSessionStructuredDataState`, `ChatSessionAppointmentDraft`, `AppointmentDraftFieldDefinition`, `ChatTemplateCalendarSetting`, `Calendar`, `CalendarEvent`, and FB-049 `ChatSessionDebugLogEntry`.
- **Changes to ApplicationDbContext/EF Core models**: No expected model or schema changes; feature changes orchestration sequencing and notification behavior.
- **Source of business data**: shared MS SQL database through EF Core runtime data access for both Portal and ChatWebApp.
- **Business settings/tariffs/limits**: No new business settings/toggles is added; additional extraction latency/cost for calendar chats accepted by backlog item.
- **File configuration**: No new `.env.example` variables, external connections or secrets.

### Database and Database Project

- **Affected Database Project Objects**: Nope.
- **Expected schema diff**: No; `ChatSessionStructuredDataStates`, `ChatSessionAppointmentDrafts`, `AppointmentDraftFieldDefinitions` and `ChatSessionDebugLogEntries` already exist from prior features.
- **Transfer/backfill/cleanup of data**: No need.
- **Risks of deleting/changing existing data**: Behavioral risk is double extraction per calendar client turn and independent projections diverging by design.
- **Remote target database for sync**: Not required because there is no schema diff.
- **Checking plan after schema sync**: Verify no Database project changes and no EF migrations are added.

## Observations and errors

- **Logated events**: safe Serilog events for structured collection requested/completed/failed, appointment draft requested/completed/failed, calendar coordinator server-authored bypass and realtime collected-fields notification failure; logs should include IDs/reason codes without raw PII-heavy payloads.
- **Runtime service debug panel**: Existing FB-049 persisted session Debug Panel can show both extraction flows when owner matches `ServiceDebugPanel__LoginPattern`; FB-050 does not add new debug storage or change footer runtime debug panel.
- **User errors**: ChatWebApp continues existing recoverable calendar responses, missing-info prompts, unavailable messages, confirmation requests and provider fallback; structured extraction failure does not become a user-visible blocker when draft booking can proceed.
- **Developer/operational errors**: structured extraction failure, draft failure and notification failure are diagnosable by session/client message IDs, component/stage and safe reason codes; no raw secrets or auth headers are logged.

## Criteria for success

### Measurable results

- **SC-001**: In 100% covered active-calendar turns with `Extraction rules`, both appointment draft and clean structured data are attempted before calendar coordinator returns a booking/clarification decision.
- **SC-002**: In covered server-authored coordinator turns, successful structured data changes are visible in Portal `Collected fields` without page refresh through existing realtime update.
- **SC-003**: In 100% covered divergent-projection scenarios, booking result is determined by `AppointmentDraft` and calendar rules, not by `StructuredDataState.BusinessDataJson` or `StructuredDataState.IsComplete`.
- **SC-004**: In covered structured extraction failure scenarios, successful appointment draft booking/validation flow continues without an additional provider chat call when coordinator can return a deterministic response.
- **SC-005**: In covered no-calendar templates, appointment draft flow is not invoked and ordinary structured collection behavior remains unchanged.
- **SC-006**: In covered paused-bot scenarios, neither extraction flow nor coordinator runs after accepted client message persistence.

## Verification plan

- **Minimum local inspection**: `dotnet build Portal.sln --no-restore` or documented project-level fallback if Database tooling blocks solution build.
- **Backend checks**: add/update `Portal.Tests` with filter `FB050|FB048|StructuredData|AppointmentDraft|CalendarAppointment` covering orchestration order `draft -> structured -> coordinator`, paused bot skips both extraction flows and coordinator, no-calendar skip, structured failure does not block draft booking, divergent projections, `StructuredDataState.IsComplete` ignored by booking and server-authored bypass still persists structured changes.
- **UI checks**: add/update `Portal.UiTests` with filter `FB050` only for existing behavior: Chat Session Details/online view receives `collectedFieldsChanged` and updates current `Collected fields` after a calendar server-authored response. Tests must use `Portal.UiTests/UiBrowserLauncher.cs`; no new UI layout/UILib visual pattern is introduced.
- **Pre-fix UI Verification for Bugfix**: Not applicable.
- **Post-fix UI Verification for Bugfix**: Not applicable.
- **Git branch/commit for bugfix**: Not applicable.
- **Launching UI tests**: Check `GET http://localhost:64921/Chats`; if the Portal is not running, raise the `docker compose -f Util/docker-compose.yml up --build -d` stack, wait for `/Chats`, run the `dotnet test Portal.UiTests/Portal.UiTests.csproj --settings Portal.UiTests/portal-ui.local.runsettings --filter FB050`, then stop the compose stack if it was raised only for the test.
- **Testing `.env.example`**: The feature does not add external connections, secrets or environment variables.
- **Database checks**: Verify no EF migrations and no `Database` project schema changes are added.
- **Feature Backlog closeout**: After successful checks, update `docs/Feature-Backlog.md` item `FB-050` to `[x]` and enable itchange to final commit; if item remains `[ ]`, specify blocker and do not call feature completed.

## Assumptions

- Active calendar assignment means `ChatTemplateCalendarSettings` points to an active `Calendar` for the same owner/template.
- `StructuredData` should still skip when owner prompt lacks usable `### Extraction rules ###`; appointment draft extraction remains calendar-specific and does not depend on clean extraction rules.
- Two extraction calls per calendar client turn are acceptable for MVP despite extra latency and provider cost.
- Existing FB-049 debug log implementation is available and may record both extraction flows for debug-authorized owners; FB-050 does not require another debug persistence table.
- Calendar booking remains deterministic-only and continues the FB-048 typed draft contract.
