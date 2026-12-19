# Feature specification: Calendars and appointment via AI chat

**Feature Branch**: `FB-047-calendar-chat-booking`
**Created.**: 2026-06-15
**Status**: Draft
**Input description**: “Implement calendar functionality to use the calendar during an interview with an agent:managing calendars through the left menu, linking one calendar to the chat template, transferring calendar events tothe context of the model and the creation of an event after a confirmed record.

## Purpose and boundaries

- **Purpose of the user script**: The user of the platform configures the internal availability calendar, connects it to the AI chat and allows the end client to make an appointment directly in the dialogue without a separate form.
- Outside the region: Google Calendar and other external calendar integrations, recurring events, staff/resource scheduling,payment/deposit flow, SMS/email reminders, multi-calendar selection for one chat template, advanced branching/required-field builder fromRemote FB-028 scope.
- **User roles affected**: Authorized Portal user as owner of calendars and chat templates; end clientChatWebApp as a member of chat recording; admin only through existing shared rights/diagnostics, without separate adminUI.
- **BRD compliance**: implements `docs/Product.Name-BRD.md` sections 3.2 "Service Record", 4 "Solution Review", 5.0 "Configuration in the database"Data", 5.2 "Creating and Configuring Chat", 5.4 "AI Dialogue Engine"; takes into account 10 "Out of MVP coverage", where Google CalendarIt remains post-MVP.
- **backlog correspondence**: `docs/Feature-Backlog.md`, item `ZFB-047: Calendars and appointments via AI chat`.
- **Backlog closeout**: After successful implementation of `FB-047` in `docs/Feature-Backlog.md` should be updated from `[ ]` on `[x]` to final commit; if blocker is expected, item remains open and blocker is fixed.
- **Bug Backlog Compliance**: Not applicable.
- **Git workflow**: current branch of `FB-047-calendar-chat-booking`, created by pre-hook `speckit.git.feature`.
- **MVP/US market/out-of-scope check**: The feature supports the MVP vertical entry for services for the US market, but remains an internal Product.Name calendar and does not violate the post-MVP restriction on Google Calendar integration.

## Clarifications

### Session 2026-06-15

- Q: How is the duration of the event to check the employment calendar? A: A calendar has a fixed `Appointment duration`; all manual and AI events use this duration.
- Q: Do I always need to request customer confirmation before creating an event? A: This is the setting of the `Request confirmation before adding to calendar` calendar:If enabled, the AI shows an appointment summary and creates an event only after confirmation; if turned off, the eventIt is created immediately after data collection and successful availability verification.
- Q: How is the record limited for future dates? A: The calendar has a `Booking horizon days` setting with default 30; if the client requestsappointment outside the horizon, the AI must correctly report that the current calendar does not allow you to write more thanN days in advance and do not create an event.
- Q: What lifecycle actions are available for calendar events? A: The owner can edit and canceledit revalidates interval/rules/capacity, cancel translates the event to `Canceled` and releases slot without hard delete.
- Q: Is it possible to remove the calendar from active work after creation? A: Owner can soft-archive calendar; archivedcalendar saves history, disappears from the selection for new chat-template assignments/bookings and does not accept new events.

## UI, navigation and coordination

- **Pages affected**: a new item on the left menu `Calendars`; the page "Calendars -> List of calendars"; the page of a specific calendar; the existing page `Chat Templates -> Edit Chat`.
- **Shapes affected**:
  - `Create Calendar`: `Name` required text max 160; `Time zone` required select; `Allowed start time` / `Allowed end time` required time inputs; `Appointment duration` required positive minutes select/input; `Minimum interval between events` required non-negative minutes select/input; `Maximum events at the same time` required integer default 1 min 1; `Booking horizon days` required positive integer default 30; `Allowed days` weekday checkboxes; `Request confirmation before adding to calendar` checkbox; `Excluded dates` repeatable date list; primary action `Save`, secondary `Cancel`.
  - `Calendar Settings`: Same fields, server-side validation, save via POST with antiforgery token.
  - `Add/Edit Event`: `Title` required text max 160, `Date` required date, `Start time` required time, optional `Notes` textarea; event end time is calculated from calendar `Appointment duration`; submit validates allowed time/day/exclusion/minimum interval/capacity before save.
  - `Chat Templates -> Calendars`: single select `Calendar` with empty option, required `Event title` text max 160 only when calendar selected; save through the chat-template editor pattern.
- **Affected tables/lists**: the main calendar list shows active calendars with name, timezone, allowed days/timewindow, upcoming event count, updated date and actions; archived calendars are not shown in the main listevents/history in the database for audit/data retention; event list/agenda for selected calendar showsowner-visible events with edit/cancel actions
- **Changes to sidebar/topbar/breadcrumbs/profile/search**: add `_Navigation.cshtml` to `Calendars` with Font Awesome calendar icon between `Chat Sessions` and `Dialog Export`; topbar/profile/search are unchanged; breadcrumbs show `Calendars / <Calendar name>`.
- **UI alternatives that require harmonization**: Nope. The owner explicitly set the navigation “Calendars –> Calendars List”, detail view with tabs “view”, “settings”, “add event”, as well as the tab `Calendars` in `Chat Templates -> Edit Chat`.
- **Selected and agreed decision**: separate sidebar `Calendars`; detail view uses tabs: `View`, `Settings`, `Add Event`; `Chat Templates -> Edit Chat`Z receives additional tab `Calendars`; maximum one calendar is available for one template.
- **UILib reference examples**: verified by `UILib/calendar.html` for the basic calendar form "Striped Table" inside `ibox`,`UILib/tabs.html` and the existing `Portal/Views/Chats/_EditorTabs.cshtml` for tabs, `UILib/form_basic.html` for the settings/add event form, `UILib/table_basic.html` for striped/responsive lists.
- **Component style**: use current `_Layout.cshtml`, `_Navigation.cshtml`, `_TopNavbar.cshtml`, `wrapper wrapper-content`, `ibox`, Bootstrap grid, `form-group`,`form-control`, `btn`, `table table-striped`, Font Awesome icons. `UILib` is a reference catalog, not allowed to add a new one.frontend pipeline.
- **Portal UI Conventions**: tabs synchronized with query string via chat template tabs; archive/cancel and otherdestructive-like actions use the shared confirmation dialog; operation results are displayed via shared notificationstack/TempData keys.

## User scenarios and verification

### User History 1 - Calendar Management (Priority: P1)

As an authorized Portal user, I want to create an accessibility calendar, manually add events, edit.Cancel records and archive outdated calendars to prepare and maintain schedules for customers.

**Why is this a priority?**: Without a calendar and events, it is impossible to securely connect the recording to an AI chat.

**Independent verification**: the user opens `Calendars`, creates a calendar with working days/hours, sees it in thelist, opens the detail page, changes settings, adds a valid event manually, edits the event with a repeatBy checking availability, cancels the event and archives the calendar via confirmation dialog.

**Acceptance scenarios**:

1. **Dano.** Authorized user without calendars, ** when** he creates a calendar with a name, working window09:00-17:00, 60 minute intervals, weekdays Mon-Fri and excluded holiday date, **then** the calendar is retained andappears on the `Calendars` list.
2. **Dano.** Calendar with permitted Mon-Fri 09:00-17:00 and excluded date, **when** user attempts manuallyadd an event outside the window, on a weekend or on an excluded date, **then **the event is not saved and the usersees an understandable mistake.
3. **Dano.** calendar with `Appointment duration = 60`, `Minimum interval between events = 15` and `Maximum events at the same time = 1`, ** when** the user adds a second event with the intersectinginterval or insufficient buffer, **then** retention is blocked; with `Maximum events at the same time = 2`, a second intersecting eventAllowed and the third blocked.
4. **Dano.** When the owner changes its date or start time, the system reverts the allowed rules, buffer and capacity before saving.
5. **Dano.** an existing active event ** when ** the owner confirms cancel action ** then ** the event becomes `Canceled` status, ceases to block capacity and remains available for audit/view history.
6. **Dano.** active calendar, ** When the owner confirms archive action, **then** the calendar gets status`Archived`, its events remain saved for audit/data retention, the calendar disappears from the main list of `Calendars` andNo longer available for new chat-template assignments or bookings.

---

### User history 2 - Calendar binding to chat template (Priority: P1)

As a chat template owner, I want to select a single calendar and set the name of the event being created so that a specific AI chat can record customers on the correct schedule.

**Why is this a priority?**: Calendar binding determines which events are transmitted to the models and where the record is stored.

**Independent verification**: The user opens `Chat Templates -> Edit Chat`, goes to tab `Calendars`, selects a calendar, enters an event title, saves and after reload sees the selected values.

**Acceptance scenarios**:

1. **Dano.** The user has two calendars, ** when** he edits the chat template, ** then** the `Calendars` tab allows you to select no more than one calendar or leave the selection empty.
2. **Dano.** The calendar is selected, ** when* the `Event title` field is empty, ** then** the save shows validation error; if the calendar is not selected, the event title is not required.
3. **Dano.** User A and user B have different calendars, ** when ** user A edits his chat template, ** then ** he only sees his active calendars.
4. **Dano.** chat template uses a calendar, ** when** the owner archives that calendar, **then** the new automatic record for that template is disabled before the active calendar is selected.

---

### User Story 3 - Recording via AI chat (Priority: P1)

As an end customer, I want to give you a desired date and time in the conversation, and AI needs to check the availability of the calendar.propose alternatives to conflict and create an event according to the calendar confirmation setting.

**Why is this a priority?**: This is a key user value feature: chat not only collects data, but also completes the script with a record.

**Independent verification**: chat template with the selected calendar conducts a dialogue about the record, receives the service and date / time,checks the free slot, if necessary shows the appointment summary, creates an event calendar and savesNotes based on the collected request.

**Acceptance scenarios**:

1. **Dano.** The selected calendar has a free slot "Tomorrow 3pm" in the timezone calendar and confirmation setting is turned off.**When the client requests to sign up and reports the service, **then the AI confirms the record and appears in the calendarEvent with configured title and notes from the dialogue.
2. **Dano.** Slot "Tomorrow 3pm" has already reached capacity, ** when** the client requests this slot, **then** AI does not promise to record for busy time and offers the nearest allowable free slots from the same calendar.
3. **Dano.** The client immediately reports "this Friday 1pm", ** when** AI already has sufficient request/service and confirmationsetting is turned off, **then** the system checks the slot and, when available, creates an event without undue repeated questioning about the slot.Date.
4. **Dano.** confirmation setting is enabled ** when** the customer communicates the service and free desired time, **then** AIShows the appointment summary with the service/request, date, time and duration, and the event is created only afterExplicit customer confirmation.
5. **Dano.** The calendar has `Booking horizon days = 30`, ** when** the client requests an appointment for a date further than 30 days from the current dateIn the calendar, **then** AI reports that the current calendar does not allow you to write more than 30 days in advance, and the eventIt's not created.

---

### User History 4 - Calendar Context for Model (Priority: P2)

As a chat template owner, I want the chosen calendar to automatically fall into the AI context just for that chat, so that the model responds with real employment and accessibility rules in mind.

**Why is this a priority?**: The model should see accessibility, but the context should be scoped, bound, and secure.

**Independent verification**: When a client communicates to a chat template with a calendar, the AI request receives calendar rules and relevant events; with a template without a calendar, there is no calendar context.

**Acceptance scenarios**:

1. **Dano.** chat template with calendar, ** when** the client sends a record message, **then** AI gets the calendar availability context without other users' events and other calendars.
2. **Dano.** chat template without calendar, ** when** the client is having a regular dialogue, ** then** calendar rules/events are not added to the model context and events are not created.

### Border cases

- The client specifies a relative date (Z`tomorrow`, `this Friday`) - the date is settled relative to the current session date and timezone calendar.
- Client specifies elapsed time, prohibited weekday, excluded date or time outside allowed window - AI must explain the inaccessibility and suggest acceptable alternatives.
- The client specifies a date further than `Booking horizon days` - AI must name the current calendar limit in days and not create an event.
- Multiple customers choose the last free time interval at the same time – the recording is done atomically, and only one client receives confirmation at capacity 1.
- The owner edits the event into a busy/prohibited interval - the change is rejected, the original event remains unchanged.
- The owner cancels an AI-created event – the slot is freed for future manual or AI recording, but the canceled event is not physically deleted.
- The owner archives the calendar associated with the chat template - the existing events/history is stored in the database for audit/dataretention, but archived calendar is not shown in the main list of `Calendars`, is not shown as a selectable option, andNo new bookings are created.
- The owner changes the calendar settings after the start of the chat session - new checks use the current settings at the time of recording.
- Calendar unassigned/deleted/archived while chat is active - AI does not create an event and returns a recoverable message about the unavailability of the record.
- Notes may contain PII from a customer request; they are stored only in the owner-scoped calendar event and are not logged in their entirety.
- In the owner's example, the final "Tuesday 06/16 3pm" after selecting "Tuesday 1pm" is considered a scroll; the confirmation must use the selected slot.

## Requirements

### Functional requirements

- **FR-001**: The system MUST show the authorized user the left-hand menu item `Calendars` leading to his calendar list.
- **FR-002**: The user must be able to create a calendar with a name, timezone, allowed time window,appointment duration, minimum interval between events, maximum events at the same time, booking horizon days, allowedweekdays, confirmation setting and excluded dates.
- **FR-003**: System MUST validate calendar settings: name not empty, start time before end time, appointmentAllowed time window, minimum interval non-negative, maximum events at the sameat least 1, booking horizon days are positive, at least one allowed weekday is selected.
- **FR-004**: The user MUST see a list of calendars and proceed to a specific calendar from the list.
- **FR-005**: The specific calendar page MUST have tabs `View`, `Settings`, `Add Event`; the main `View` displays the calendar by reference `UILib/calendar.html` "Striped Table".
- **FR-006**: The user MUST be able to manually add an event to the calendar via tab `Add Event` if the eventinterval calculated from start time and calendar `Appointment duration` corresponds to allowed days/time/exclusions/minimum interval/capacity.
- **FR-007: The system MUST block manual and automatic event creation if the selected event interval violatesCalendar rules overlap with employment over `Maximum events at the same time` or do not comply with `Minimum interval between events`.
- **FR-008**: User MUST be able to edit title, date, start time and notes of existingChange of date/start time MUST pass again allowed days/time/exclusions/minimum interval/capacity validation.
- **FR-009**: The User MUST be able to cancel an active event via confirmation dialog; the canceled event is not physically deleted and is not counted as an employment for future bookings.
- **FR-010**: User MUST be able to have a soft-archive active calendar via confirmation dialog; archivedcalendar is not physically deleted, saves events/history for audit/data retention, is hidden from the main list of `Calendars`This feature does not accept new manual or AI events.
- **FR-011**: Archived calendar MUST NOT appear as a selectable option for new chat-template calendar assignments.if the chat template is already associated with the archived calendar, automatic booking for that template is disabled until an activecalendar is selected.
- **FR-012**: In `Chat Templates -> Edit Chat`, the system MUST add tab `Calendars` with the single-select active calendar of the owner and text field for the name of the automatically generated event.
- **FR-013**: A maximum of one calendar must be selected for one chat template; an empty choice means that the calendar context and automatic recording are disabled.
- **FR-014**: If an active calendar is selected for chat template, the system MUST add a request bounded context to the AI.calendar settings, relevant active events/employment and available alternatives within `Booking horizon days`; eventsOther owners, archived calendars, unattached calendars and canceled events are not transferred as occupied slots.
- **FR-015**: AI dialogue MUST support appointment intention: collect service/request, date and time, checkAccessibility and confirmation only after a successful server-side event creation.
- **FR-016**: If the requested slot is occupied or inadmissible, the system MUST offer the client the nearest free slots and create an event only after selecting one of them.
- **FR-017**: If calendar setting `Request confirmation before adding to calendar` is enabled, AI MUST show an appointment summary and create an event onlyafter explicit customer confirmation; if setting is turned off, AI can create an event immediately after collecting sufficientdata and successful availability verification.
- **FR-018**: If the requested appointment is further than `Booking horizon days`, the AI MUST inform the client that the current calendar is notIt allows you to record more than N days in advance, and the event should not be created.
- **FR-019**: Automatically generated event MUST use title from `Chat Templates -> Calendars` and notes generated from queryclient, transcript summary and/or current structured business JSON collected by existing prompt-based extractionflow.
- **FR-020**: The system MUST prevent duplicate booking for a single chat session if the client repeats the confirmation or resends the same request after an already created record.
- **FR-021**: All state-changing calendar, event, and chat-template calendar settings must be performed via POST with antiforgery token and server-side validation.

### Authorization and security

- **AUTH-001**: Access to `Calendars` and calendar settings has only an authenticated owner; each request is filtered by `OwnerUserId`.
- **AUTH-002**: Chat template can only select the same owner's calendar; an attempt to link someone else's calendar id is rejected.
- **AUTH-003**: ChatWebApp can only create an event through an existing resolved chat link/session context where the ownerand chat template is already defined by the server; the client does not transmit arbitrary calendar id.
- **AUTH-004**: POST create/update/delete-like operations require antiforgery in Portal; ChatWebApp runtime actions use the existing session/link protection model.
- **AUTH-005**: Notes and structured request data are considered potential PII; full notes should not be included in Serilog/debug logs.

### Data and models

- **Substances**: Calendar (name, timezone, status Active/Archived, allowed time window, appointment duration, minimum interval, capacity, booking horizon days, allowed weekdays, require confirmation before adding), CalendarExcludedDate, CalendarEvent (start/end calculated from calendar duration at creation/update time, title, notes, source, status Active/Canceled), ChatTemplateCalendarSettings.
- **Changes to ApplicationDbContext/EF Core models**: add owner-scoped calendar models, excluded dates, events and one-to-one/one-to-zero settings for chat template calendar assignment; runtime data access remains EF Core.
- **Source of business data**: common MS SQL database via `ApplicationDbContext`; Portal and ChatWebApp use the same database.
- **Business settings/tariffs/limits**: calendar settings are stored in the database as business-managed settings of a specific owner/calendar, not in YAML/JSON/static config.
- **File configuration**: No new external connections, secrets or `.env.example` variables are required.

### Database and Database Project

- **Affected Database Project Objects**: new tables `dbo.Calendars`, `dbo.CalendarExcludedDates`, `dbo.CalendarEvents`, `dbo.ChatTemplateCalendarSettings`; foreign keys to `dbo.AspNetUsers` and`dbo.ChatTemplates`; owner/calendar/status/date/time indices; constraints for required fields, calendar status, event status, appointment duration,capacity/minimum/booking horizon values and unique one-settings-per-template.
- **Expected schema diff**: add the listed tables/constraints/indexes; the existing `dbo.ChatTemplates` is not disruptive if a separate settings table is selected.
- **Transfer/backfill/cleanup of data**: Backfill is not required; there is no default calendar for existing chat templates.
- **Risks of deleting/changing existing data**: Low, because new objects are added additively; data-loss risk only in future destructive calendar/event actions, which should require confirmation.
- **Remote target database for sync**: The same remote MS SQL database used by the current Portal/ChatWebApp schema compare/sync process; connection details are taken from the existing deployment environment and are not fixed in spec.
- **Checking plan after schema sync**: schema compare shows only expected new calendar objects; smoke queryChecks calendar, excluded date, event and chat template assignment for test owner; existing chatTemplates remain with no calendar assignment.

## Observations and errors

- **Logated events**: calendar created/updated/archived, manual event created/updated/canceled/rejected, chat template calendar assigned/unassigned, booking requested,booking created, booking rejected due to capacity/rules/horizon/archived-calendar, booking duplicate ignored; without full transcript, notes, phone/emailor secret values.
- **Runtime service debug panel**: not used for calendar UI; if AI booking diagnostics are added, they must be sanitized, bound, runtime-only and without DB persistence.
- **User errors**: Portal shows validation errors near fields and operation notifications; ChatWebApp responds with understandable messages about unavailable time and offers alternatives.
- **Developer/operational errors**: Serilog events include safe identifiers (`calendarId`, `chatTemplateId`, `chatSessionId`, reason category), exception category and correlation data without PII-heavy notes.

## Criteria for success

### Measurable results

- **SC-001**: An authorized user can create a calendar, adjust availability rules and manually add a valid event in less than 3 minutes without recourse to documentation.
- **SC-002**: In 100% verified scenarios, a busy, prohibited or out-of-horizon slot does not result in the creation of an event.For busy/prohibited slots, the system offers at least two available alternatives if they exist in the near future.The allowed window, and for an out-of-horizon query, the current calendar limit in days.
- **SC-003**: In 100% of chat-template scripts, no more than one calendar is selected, and templates without a calendar do not receive a calendar context and do not create events.
- **SC-004**: When you try to write two clients to the last event interval with capacity 1 at the same time, no more than one event is created.
- **SC-005**: Calendar UIs and tabs do not have horizontal overflow on desktop and mobile viewport.
- **SC-006: The Owner may edit a valid event and cancel an active event; the canceled event does not block re-recording to the same interval.
- **SC-007**: Archived calendar saves event history for audit/data retention, hidden from main list`Calendars` is not shown for new chat-template assignments and does not accept new manual or AI bookings.

## Verification plan

- **Minimum local inspection**: `dotnet build Portal.sln`.
- **Backend checks**: add/update `Portal.Tests` for calendar validation, capacity rules, event edit/cancel lifecycle,calendar archive behavior, owner scoping, chat-template assignment, booking success/conflict/duplicate flows, model-context builderwithout cross-owner leakage.
- **UI checks**: add `Portal.UiTests/FB-047-calendar-chat-booking.cs`; check `Calendars` list/create/detail tabs, settings validation, manual add/edit/cancel event, archivecalendar, `Chat Templates -> Edit Chat?tab=calendars`, mobile overflow; browser launch only through `Portal.UiTests/UiBrowserLauncher.cs`. References: `UILib/calendar.html`, `UILib/tabs.html`, `UILib/form_basic.html`,`UILib/table_basic.html`.
- **Launching UI tests**: check the `GET http://localhost:64921/Chats`; if the Portal is not running, raise the `docker compose -f Util/docker-compose.yml up --build -d` stack, wait for the `/Chats`, run the `dotnet test Portal.UiTests/Portal.UiTests.csproj --settings Portal.UiTests/portal-ui.local.runsettings --filter FB047`, then stop the compose stack if it was raised only for the test.
- **Testing `.env.example`**: Not applicable, the feature does not add external connections/integration.
- **Database checks**: Check SQL project build/schema compare, availability of new calendar tables/constraints/indexes, no unexpected changes to existing tables, successful preservation of owner-scoped calendar/event/assignment after sync.
- **Feature Backlog closeout**: After successful checks, update `docs/Feature-Backlog.md` item `FB-047` to `[x]` and enable changec final commit; if the item remains `[ ]`, specify the blocker and do not call the feature completed.

## Assumptions

- The "permitted time interval for adding events" is treated as the daily time window of a calendar in the timezone calendar.Per-day different hours, recurring holidays and staff-specific schedules remain outside the current scope.
- `Appointment duration` is set at the calendar level and applies to all manual and AI events of this calendar; `Minimum interval between events` specifies the required buffer between event intervals.
- `Booking horizon days` is set at the calendar level, the default is 30 and limits both the slots offered and the automatic creation of appointments.
- Owner dates (`tomorrow`, `Friday 06/12`, `Tuesday 06/16`) are examples of dialogue, not fixed dates; runtime resolves relative dates by session date and calendar timezone.
- If there is no timezone in the existing user profile, the calendar stores its own `Time zone` set at creation; default valueThere may be an application default for an MVP, but the user sees and can change it.
- Notes events are formed from the data of the current chat session and the existing structured extraction algorithm.JSON is missing, notes save a short sanitized summary/selected user request from transcript.
