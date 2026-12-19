# Bugfix specification: FIX-040 Calendar slot selection stale time

**Feature Branch**: `FIX-040-calendar-slot-selection-stale-time`
**Created.**: 2026-06-17
**Status**: Complete
**Input description**: Implement option 5: hybrid parser/coordinator fix, where LLM remains for conversation/extraction, coordinator does deterministic booking, and parser does not reuse stale date/time after unavailable slots.

## Purpose and boundaries

- **Purpose of the user script**: The end client can choose another proposed slot or name a new date/time after the unavailable answer, and the calendar records the fresh selection.
- **Outside the region**: Removal of coordinator in favor of only-LLM, new UI navigation, new calendar settings, external calendar integrations.
- **User roles affected**: The end client of ChatWebApp; the template owner indirectly receives the correct calendar events.
- **BRD compliance**: `docs/Product.Name-BRD.md`, appointment/chat automation MVP.
- **backlog correspondence**: `docs/Feature-Backlog.md` bound by `FB-047`; used structured runtime from `FB-027`.
- **Backlog closeout**: Not applicable to bugfix.
- **Bug Backlog Compliance**: `docs/Bug-Backlog.md`, item `FIX-040`, open to pre/post trace, backend tests, build and commit.
- **Git workflow**: Dedicated branch `FIX-040-calendar-slot-selection-stale-time` is created prior to changing Bug Backlog/spec/tests/production- code; final commit is mandatory.
- **MVP/US market/out-of-scope check**: bug blocks MVP appointment booking for US-style date/time examples (`06/19 09:00`, weekday + 1pm).

## Current defect * (required for bugfix/FIX-XXX) *

- **Observable behavior**: After an unavailable response with suggestions, the agent repeats the old unavailable slot (`06/19 17:00` or`06/19 13:00`) even when the user selects the proposed slot `06/19 09:00`, `06/19 10:00`, `06/19 11:00` or a new weekday request.
- **Expected behaviour**: Fresh client message takes precedence over the old transcript/structured state for date/time; exact suggested slot and ordinal choices like `first one` must be resolved in suggested slot.
- **Reproducibility**: always with transcript, where earlier client messages contain date/time, and the latest message contains a new slot without a new service phrase.
- **Influence on the user/business**: The client cannot complete the entry after conflict suggestions; the available slots appear blocked, although the calendar offers them.
- **Probable area of failure**: `Portal/Services/Calendars/AppointmentRequestParser.cs` parses date/time from aggregate transcript/structured values instead of latest message first; suggested slots are not recognized as selection state.
- **Pre-fix UI evidence**: `Portal.UiTests/FIX-040-calendar-slot-selection-stale-time.cs`, filter `FullyQualifiedName~FIX_040_calendar_slot_selection_stale_time`, expected fail: after choosing `06/19 09:00`, no AI calendar event is created and final assistant repeats old unavailable `06/19 17:00`.

## UI, navigation and coordination * (required for UI changes) *

- **Pages affected**: ChatWebApp transcript behavior only; Portal UI layout is unchanged.
- **Shapes affected**: Nope.
- **Affected tables/lists**: Nope.
- **Changes to sidebar/topbar/breadcrumbs/profile/search**: Nope.
- **UI alternatives that require harmonization**: Nope.
- **Selected and agreed decision**: no visible UI changes; use existing ChatWebApp message flow and server-authored calendar replies.
- **UILib reference examples**: UI layout/components do not change.
- **Component style**: Existing ChatWebApp chat UI stays unchanged.
- **Portal UI Conventions**: Not applicable; no tabs/dialogs/notifications are changed.

## User scripts and check *(required)*

### User history 1 - Selection of the proposed slot (Priority: P1)

After reporting an unavailable time, the client selects one of the offered slots and receives a booking confirmation.

**Why is this a priority?**: This is a direct script broken in the owner transcript.

**Independent verification**: backend coordinator regression and ChatWebApp UI regression seed prior unavailable response, then send `06/19 09:00`.

**Acceptance scenarios**:

1. **Dano.** conversation has service `Massage` and assistant suggested `06/19 09:00 or 06/19 10:00 or 06/19 11:00`, ** when** client sends `06/19 09:00`, **then** calendar event is created at `06/19 09:00`.
2. **Dano.** same suggestions, ** when** client sends ZZXPH0Z, **then** first suggested slot is selected and booked.

---

### User Story 2 - New slot replaces old one (Priority: P1)

date/time after a failed attempt, and stale earlier attempts do not override it.

**Why is this a priority?**: prevents repeating the same unavailable message and fixes weekday corrections.

**Independent verification**: parser/coordinator tests with older `tomorrow 1pm`/`tomorrow 5pm` messages and latest `Next Tuesday 1pm`.

**Acceptance scenarios**:

1. **Dano.** transcript contains older `tomorrow 5pm`, ** when** latest message contains `06/19 10:00`, ** then** parser returns `06/19 10:00`, not `06/19 17:00`.
2. **Dano.** transcript contains older `tomorrow 1pm` and `Monday 1pm`, ** when** latest message contains `Next Tuesday 1pm`, **then** parser resolves Tuesday at 13:00.

### Border cases

- Exact suggested slot may be sent without service words.
- Latest message can contain slash date + 24-hour time, weekday + AM/PM time, or ordinal phrase.
- Existing structured service should still be reused while stale structured date/time should not override a fresh client slot.
- Booking horizon and availability messages remain deterministic coordinator responsibilities.

## Requirements * (required)*

### Functional requirements

- Parser MUST parse date/time from the latest client message first when the latest message contains a recognizable date or time.
- **FR-002**: Parser MUST NOT reuse older transcript/structured date/time when the latest client message provides a new slot.
- **FR-003**: Parser MUST support exact selection of recent assistant suggested slots formatted as `MM/dd HH:mm`.
- **FR-004**: Parser MUST support ordinal selection of recent suggestions (`first one`, `second`, `third`) at least for the last assistant unavailable response.
- **FR-005**: Coordinator MUST continue deterministic booking only after full service/date/time are available; LLM remains responsible for wider conversation/extraction.
- **FR-006**: Existing generic service inference and structured service reuse from ZZXPH0ZZ/ZZXPH1ZZ MUST remain green.

### Authorization and security

- **AUTH-001**: No authorization changes; existing owner-scoped calendar assignment and session token checks remain.
- **AUTH-002**: No new POST/UI state-changing actions.
- **AUTH-003**: Identity APIs unchanged.

### Data and models

- **Substances**: existing `ChatSession`, `ChatMessage`, `ChatSessionStructuredDataState`, `CalendarEvent`.
- **Changes to ApplicationDbContext/EF Core models**: Nope.
- **Source of business data**: MS SQL through existing EF Core context.
- **Business settings/tariffs/limits**: No new settings.
- **File configuration**: Nope.

### Database and Database Project

- **Affected Database Project Objects**: Nope.
- **Expected schema diff**: Nope.
- **Transfer/backfill/cleanup of data**: Nope.
- **Risks of deleting/changing existing data**: Nope.
- **Remote target database for sync**: Not applicable.
- **Checking plan after schema sync**: Not applicable.

## Observations and errors

- **Logated events**: Existing `AppointmentRequested`, booking/unavailable logs remain; no raw transcript logging is added.
- **Runtime service debug panel**: Not used.
- **User errors**: Existing unavailable/horizon/confirmation messages remain.
- **Developer/operational errors**: backend tests cover stale parser behavior; no new secrets or PII logging.

## Success criteria * (required)*

### Measurable results

- **SC-001**: FIX-040 UI regression passes and creates a calendar event for the selected suggested slot.
- **SC-002**: Backend `FIX040|FIX039|FIX038|FB047` selected tests pass.
- **SC-003**: No Database schema, `.env.example`, UI layout, or new dependency changes.

## Verification plan

- **Minimum local inspection**: `dotnet build Portal.sln --no-restore` or project build fallback if Database tooling blocks solution build.
- **Backend checks**: `dotnet test Portal.Tests/Portal.Tests.csproj --filter "FIX040"|FIX039|FIX038|FB047"`.
- **UI checks**: `Portal.UiTests/FIX-040-calendar-slot-selection-stale-time.cs`; no layout change.
- **Pre-fix UI Verification for Bugfix**: run `dotnet test Portal.UiTests/Portal.UiTests.csproj --settings Portal.UiTests/portal-ui.local.runsettings --filter FullyQualifiedName~FIX_040_calendar_slot_selection_stale_time` before production code change; record expected fail in quickstart.
- **Post-fix UI Verification for Bugfix**: same filter should pass after fix; record in quickstart.
- **Git branch/commit for bugfix**: branch `FIX-040-calendar-slot-selection-stale-time`; expected commit `fix(FIX-040): calendar-slot-selection-stale-time`.
- **Launching UI tests**: follow standard `/Chats` readiness, compose or local dotnet run fallback, and common `UiBrowserLauncher`.
- **Testing `.env.example`**: Not applicable.
- **Database checks**: no schema changes; verify no `Database/` diff.
- **Feature Backlog Closeout**: Not applicable.

## Assumptions

- Calendar timezone remains source of local date interpretation; this fix does not change timezone selection UX.
- Last assistant unavailable message is the authoritative source for ordinal suggested slot selection.
- Suggested-slot parsing is bounded to recent assistant text and does not persist new state.
