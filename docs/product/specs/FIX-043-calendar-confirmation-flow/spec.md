# Bugfix specification: FIX-043 Calendar confirmation flow

**Feature Branch**: `FIX-043-calendar-confirmation-flow`  
**Created.**: 2026-06-20  
**Status**: Complete  
**Input description**: "Implement appointment confirmation flow: soft confirmations to be accepted only afterserver-owned waiting confirmation context, and remove double confirmation LLM summary + calendar coordinator prompt.

## Purpose and boundaries

- **Purpose of the user script**: the end client confirms the already shown server-authored appointment summarynatural phrases (`all good`, `I confirm`, `looks good`) without repeated question, and the calendar owner keeps safebehavior of `RequireConfirmationBeforeAdd`.
- **Outside the region**: new Portal/ChatWebApp UI components, new calendar settings, database schema change, Google Calendar/external calendar integrations, reminders/payments, change deterministic source of truth for booking.
- **User roles affected**: The end client of ChatWebApp; the owner of Portal, which configures the calendar and the confirmation-before-add option.
- **BRD compliance**: `docs/Product.Name-BRD.md`, sections appointment/chat automation MVP and `US-011` chat.
- **backlog correspondence**: `docs/Feature-Backlog.md` associated with `FB-047`, `FB-048` and `FB-050`.
- **Backlog closeout**: Not applicable to bugfix.
- **Bug Backlog Compliance**: `docs/Bug-Backlog.md`, item `FIX-043`, closed after pre/post trace, backend tests, build fallback and no schema/env checks.
- **Git workflow**: Dedicated branch `FIX-043-calendar-confirmation-flow` is created prior to changing Bug Backlog/spec/tests/production- code; final commit is mandatory.
- **MVP/US market/out-of-scope check**: appointment scheduling is core MVP for US service businesses; fix reduces abandoned/duplicated confirmation friction without expanding scope.

## Current defect * (required for bugfix/FIX-XXX) *

- **Observable behavior**: Dental Clinic transcript shows LLM-generated appointment summary asking for confirmation. User replies `all good`; server coordinator then asks `Please confirm this appointment`. User replies `I confirm`; coordinator repeats the same confirmation prompt. Booking succeeds only after exact `Confirmed`.
- **Expected behaviour**: only the server-owned coordinator confirmation prompt controls final event creation when `RequireConfirmationBeforeAdd` is enabled. After that prompt, natural affirmative replies such as `all good`, `looks good`, `I confirm`, `yes please`, `go ahead` book the appointment. If the parameter is disabled, the coordinator should book after validation without adding a confirmation step.
- **Reproducibility**: reproducible with selected active calendar, `RequireConfirmationBeforeAdd = true`, complete appointment draft, prior server-authored confirmation prompt and latest client message `all good` or `I confirm`.
- **Influence on the user/business**: user sees repeated confirmation requests, may abandon booking, and may lose trust because the bot appears to ignore explicit confirmation.
- **Probable area of failure**: `CalendarAppointmentCoordinator.IsExplicitConfirmation` accepts only narrow exact values and has no awaiting-confirmation context; `ChatPromptBuilder` also allows ordinary provider to phrase a final summary/confirmation before deterministic coordinator owns that step.
- **Pre-fix UI evidence**: `Portal.UiTests/FIX-043-calendar-confirmation-flow.cs`, filter `FullyQualifiedName~FIX_043_calendar_confirmation_flow`, expected fail before production fix: after a seeded server-authored confirmation prompt, sending `all good` repeats `Please confirm this appointment` and creates no `CalendarEvent`.

## UI, navigation and coordination * (required for UI changes) *

- **Pages affected**: ChatWebApp transcript behavior only; Portal UI layout is unchanged.
- **Shapes affected**: Nope.
- **Affected tables/lists**: Nope.
- **Changes to sidebar/topbar/breadcrumbs/profile/search**: Nope.
- **UI alternatives that require harmonization**: Nope.
- **Selected and agreed decision**: no new visible controls; improve existing server-authored chat replies and provider prompt guardrails.
- **UILib reference examples**: No Portal layout/navigation/component decision.
- **Component style**: Existing ChatWebApp chat UI stays unchanged.
- **Portal UI Conventions**: Not applicable; tabs, confirmation dialog and notifications are not changed.

## User scripts and check *(required)*

### Soft confirmation after server prompt books once (Priority: P1)

Server-authorized appointment confirmation prompt and answers in normal language. The system accepts the confirmation and books without repeating the prompt.

**Why is this a priority?**: it directly fixes the owner-provided transcript and prevents confirmation loops.

**Independent verification**: seed an awaiting-confirmation calendar chat, send `all good` through ChatWebApp, and verify the final assistant reply is booked confirmation and exactly one AI calendar event exists.

**Acceptance scenarios**:

1. **Dano.** selected calendar with `RequireConfirmationBeforeAdd = true` and draft awaiting confirmation, ** when** client sends `all good`, **then** coordinator books the appointment and does not repeat `Please confirm this appointment`.
2. **Dano.** same state, ** when** client sends `I confirm`, **then** coordinator books the appointment.
3. **Dano.** complete draft but no prior awaiting/server confirmation context, ** when** client sends soft text such as `all good`, **then** coordinator asks for explicit confirmation instead of booking.

---

### User History 2 - RequireConfirmationBeforeAdd remains authoritative (Priority: P1)

The calendar owner can turn on or off confirmation-before-add, and runtime follows that setting exactly.

**Why is this a priority?**: the setting is an owner-controlled safety gate; fixing soft confirmations must not silently add or remove confirmation requirements.

**Independent verification**: backend coordinator regressions cover both enabled and disabled calendar settings.

**Acceptance scenarios**:

1. **Dano.** `RequireConfirmationBeforeAdd = false` and complete valid draft, ** when ** valid coordinatorates an available slot, ** then ** event is created without requiring a confirmation phrase.
2. **Dano.** `RequireConfirmationBeforeAdd = true` and no prior server confirmation context, ** when** coordinator validates an available slot, **then** it returns a server-authored confirmation prompt instead of booking.

---

### User Story 3 - Provider does not own final confirmation (Priority: P2)

Ordinary LLM response should collect missing details, but final appointment summary/confirmation belongs to the deterministic coordinator.

**Why is this a priority?**: it removes the first half of the double-confirmation UX by preventing provider-authored final confirmation language before server validation.

**Independent verification**: prompt-builder regression verifies calendar prompt tells the provider not to ask for final appointment summary confirmation and to let server validation/coordinator return the required prompt.

**Acceptance scenarios**:

1. **Dano.** calendar context is present, ** when** provider prompt is built, **then** system prompt bans provider-authorized final confirmation/summary approval and names server-owned confirmation.

### Border cases

- Soft phrases are accepted only with `RequireConfirmationBeforeAdd = true` and awaiting/server-confirmation context.
- Strong commands such as `confirm`, `confirmed`, `yes`, `book it`, `schedule it` keep existing explicit behavior.
- If the user changes date/time/service after a confirmation prompt, the message should not be treated as confirmation unless it is an affirmative confirmation phrase.
- Existing booking gates still run after confirmation: duplicate booking, availability, booking horizon, capacity and prompt-derived required fields.
- No appointment data is copied into `StructuredDataState` as part of this fix.

## Requirements * (required)*

### Functional requirements

- **FR-001**: When `RequireConfirmationBeforeAdd = true`, coordinator MUST accept soft confirmation phrases only after current draft is pendingconfirmation or prior assistant message is the server-authorized confirmation prompt for the conversation.
- **FR-002**: Soft confirmation phrases MUST include at least `all good`, `looks good`, `correct`, `yes please`, `go ahead`, `I confirm`, `works for me`, `sounds good`.
- **FR-003**: Without awaiting/server-confirmation context, soft phrases MUST NOT bypass confirmation-required calendar setting.
- **FR-004**: When `RequireConfirmationBeforeAdd = false`, coordinator MUST continue booking valid available drafts without asking for confirmation.
- **FR-005**: Ordinary provider prompt for calendar chats MUST instruct the LLM not to ask for final appointment summary confirmation before server validation/coordinator response.
- **FR-006**: Existing FIX-038 through FIX-042 and ZZXPH2ZZ/ZZXPH3ZZ appointment regressions MUST remain green.

### Authorization and security

- **AUTH-001**: No authorization changes; existing session token and owner-scoped calendar assignment rules remain.
- **AUTH-002**: No new POST/UI state-changing Portal actions.
- **AUTH-003**: Identity APIs unchanged.

### Data and models

- **Substances**: existing `ChatSession`, `ChatMessage`, `ChatSessionAppointmentDraft`, `Calendar`, `CalendarEvent`.
- **Changes to ApplicationDbContext/EF Core models**: Nope.
- **Source of business data**: MS SQL through existing EF Core context.
- **Business settings/tariffs/limits**: uses existing `Calendar.RequireConfirmationBeforeAdd`; no new setting.
- **File configuration**: Nope.

### Database and Database Project

- **Affected Database Project Objects**: Nope.
- **Expected schema diff**: Nope.
- **Transfer/backfill/cleanup of data**: Nope.
- **Risks of deleting/changing existing data**: Nope.
- **Remote target database for sync**: Not applicable.
- **Checking plan after schema sync**: Not applicable.

## Observations and errors

- **Logated events**: existing appointment requested/confirmation required/booked logs remain; no raw confirmation text logging is added.
- **Runtime service debug panel**: Not used.
- **User errors**: server-authored replies remain clear: either confirm prompt or booked confirmation.
- **Developer/operational errors**: backend tests cover confirmation parsing/context; no new secrets or excessive PII logging.

## Success criteria * (required)*

### Measurable results

- **SC-001**: FIX-043 UI regression passes: `all good` after server confirmation books and does not repeat confirmation prompt.
- **SC-002**: Backend selected tests pass for `FIX043|FIX042|FIX041|FIX040|FIX039|FIX038|FB047|FB048`.
- **SC-003**: Prompt-builder regression confirms provider no longer owns final appointment confirmation wording.
- **SC-004**: No Database schema, `.env.example`, Portal UI layout, or new dependency changes.

## Verification plan

- **Minimum local inspection**: `dotnet build Portal.sln --no-restore` or project build fallback if Database tooling blocks solution build.
- **Backend checks**: `dotnet test Portal.Tests/Portal.Tests.csproj --filter "FIX043"|FIX042|FIX041|FIX040|FIX039|FIX038|FB047|FB048"`.
- **UI checks**: `Portal.UiTests/FIX-043-calendar-confirmation-flow.cs`; no layout change.
- **Pre-fix UI Verification for Bugfix**: run `dotnet test Portal.UiTests/Portal.UiTests.csproj --settings Portal.UiTests/portal-ui.local.runsettings --filter FullyQualifiedName~FIX_043_calendar_confirmation_flow` before production code change; record expected fail in quickstart.
- **Post-fix UI Verification for Bugfix**: same filter should pass after fix; record in quickstart.
- **Git branch/commit for bugfix**: branch `FIX-043-calendar-confirmation-flow`; expected commit `fix(FIX-043): calendar-confirmation-flow`.
- **Launching UI tests**: follow standard `/Chats` readiness, compose or local dotnet run fallback, and common `UiBrowserLauncher`.
- **Testing `.env.example`**: Not applicable.
- **Database checks**: no schema changes; verify no `Database/` diff.
- **Feature Backlog Closeout**: Not applicable.

## Assumptions

- The owner wants the existing `RequireConfirmationBeforeAdd` setting to remain the only switch for final confirmation behavior.
- The final confirmation step is deterministic calendar behavior, not ordinary provider-owned dialog.
- A prior server-authored `Please confirm this appointment` message is safe context for accepting natural affirmative replies.
