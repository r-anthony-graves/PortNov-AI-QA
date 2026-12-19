# Specification of the feature: Local display timestamps and timezone-safe booking

**Feature Branch**: `FB-064-client-timezone-timestamps`
**Created.**: 2026-07-08
**Status**: Draft
**Input description**: "In UI, most timestamps are displayed in UTC. You need to store timestamps on the server asUTC/GMT, but the client must work with time in their local timezone. Clarification of the owner: timezone is taken fromPortal operator and ChatWebApp visitor see each local time; date filters work locallyExport adds local columns to browser timezone; timestamps show suffix/offset; appointment visitorphrases like `tomorrow at 10` are treated as visitor browser time; export local columns use browser timezone; webhooksOnly UTC remains.

## Purpose and boundaries

- **Purpose of the user script**: Remove the UTC-only display from the user UI and make the work with the dates expectedPortal operator sees timestamps in timezone of its browser, end client ChatWebApp seestimestamps in the timezone of your browser, and the calendar record stores business rules in `Calendar.TimeZoneId`.
- **Outside the region**: DB migration to `datetimeoffset`, saving user timezone in profile/tenant settings, newfrontend framework/build pipeline, external calendar integrations, Google Calendar API, change webhook payload to localtimestamps, changes in tariffs/quotas/business settings.
- **User roles affected**: Authorized user of Portal; end client of ChatWebApp; owner of business calendar accepting appointments; recipient of export file.
- **BRD compliance**: complies with `docs/Product.Name-BRD.md` Sections 3.2 (‘Recording for Services’), 4 (general Portal/ChatWebApp/backend process), 5. 4.(AI dialogue engine), 5.5 (real monitoring/operator), 5.6 (export/webhook actions), 5.9 (timestamps in events/metrics),6.3 US-009/US-011/US-012, 6.4 US-013/US-014/US-015, 6.5 US-017/US-018/US-019.
- **backlog correspondence**: `docs/Feature-Backlog.md` item `ZFB-064: Local display timestamps and timezone-safe booking`.
- **Backlog closeout**: After successful implementation and validation, item `FB-064` in `docs/Feature-Backlog.md` should be updated from `[ ]` on`[x]` until final commit. If the implementation is blocked, item remains open, blocker is recorded in the final report.And the feature is not called complete.
- **Bug Backlog Compliance**: It doesn't apply.
- **Git workflow**: current branch of ZZXPH0Z; implementation must be executed and commuted in this branch by a separate feature commit.
- **MVP/US market/out-of-scope check**: The feature is included in the MVP as the quality/UX foundation for the US market with multiple timezone. It doesn’t add HIPAA, Google Calendar, team accounts, or external calendar sync.

## Clarifications

### Session 2026-07-08

- Q: Should the browser timezone be saved to the database or used only as part of the current request/form/realtime action? A: Request-scoped only; browser timezone is not saved in the database.
- Q: What is the canonical format for user-facing local timestamps? A: Short timezone name plus numeric UTC offset, e.g. `Jul 8, 2026, 12:30 PM PDT (UTC-07:00)`.
- Q: How to show appointment time when browser timezone is different from business/calendar timezone? Business/calendar time is primary; browser/visitor time is shown only when it differs.
- Q: What Domain Terminology Do You Use for Timezone Owner's Office Calendar? A: Canonical terms: `business` / `business calendar`.

## UI, navigation and coordination

- **Pages affected**: Portal Dashboard, Sessions list/detail, Dialog Export, Chat Templates list, Contacts, Usage, Calendars list/detail/month/settings public link timestamps, event notification/webhook settings timestamps, Service Debug Panel; ChatWebApp public chat page.
- **Shapes affected**: date filter forms on Dashboard, Sessions, Dialog Export; export download form; appointmentbooking/confirmation flows in ChatWebApp; calendar manual event form only in the part of the explicit signature calendar timezone, without changingbusiness logic form.
- **Affected tables/lists**: tables with columns `Updated UTC`, `Last activity UTC`, `Started UTC`, `Completed UTC`, attachment uploaded timestamps, event/webhook timestamps, calendar event/slot lists, export preview rows.
- **Changes to sidebar/topbar/breadcrumbs/profile/search**: Nope.
- **UI alternatives that require harmonization**: Nope. The owner agreed: browser timezone for Portal/ChatWebApp UI, browser timezone for local export columns, webhooks UTC-only, visitor browser time for ambiguous appointment phrases.
- **Selected and agreed decision**: user-facing timestamps are shown as local browser time with short timezonename plus numeric UTC offset, such as `Jul 8, 2026, 12:30 PM PDT (UTC-07:00)`. Date-only filters are local browser days. Calendar business time`Calendar.TimeZoneId` remains; appointment displays show business/calendar time as primary and browser/visitor time only ifIt's different. Visitor ambiguous date/time phrases are interpreted as visitor browser time and before booking.Confirmation is shown with business time only when different.
- **UILib reference examples**: `UILib/table_basic.html` for dense timestamp columns in tables; `UILib/form_basic.html` for date filter forms andhidden/client timezone fields without new UI framework; `UILib/calendar.html` for calendar appointment display; `UILib/notifications.html` is only applicableUser-visible recoverable errors if browser timezone is not recognized.
- **Component style**: preserved `_Layout.cshtml`, `_Navigation.cshtml`, `_TopNavbar.cshtml`, `ibox`, Bootstrap ZZXPH4ZZ/ZZXPH5ZZ, `form-control`, `table table-striped`, Font Awesome icons. ChatWebApp remains a separate page with no Portal layout.
- **Portal UI Conventions: No new navigation entries, tabs, modal patterns or confirmation dialogs are added. Iftimezone fallback/error shows the user to use the general notification stack. Existing confirmation patterns forexport/download/state-changing actions do not change.

## User scenarios and verification

### User History 1 - Portal timestamps in local operator time (Priority: P1)

Authorized Portal user browses sessions, contacts, templates, usage, calendars, debug entries and seestimestamps in your browser’s timezone with clear suffix/offset instead of UTC-only text.

**Why is this a priority?**: This is the main pain of the current UI and the widest source of user error in the U.S.

**Independent verification**: run Portal UI tests in managed browser timezone and check that the same UTC instant is displayed as local time with suffix/offset on Sessions list/detail and Dialog Export preview.

**Acceptance scenarios**:

1. **Dano.** session with `LastActivityUtc = 2026-07-08T19:30:00Z` and Portal browser in `America/Los_Angeles`, ** when** the user opens the Sessions list, **then** `Last activity` is displayed as local browser time with suffix/offset, not as `2026-07-08 19:30 UTC`.
2. **Dano.** same UTC instant and Portal browser in `America/New_York`, ** when** the user opens Session details, **then**transcript/message timestamps and summary timestamps are displayed in New York local time with timezone suffix/offset.

---

### User History 2 - ChatWebApp timestamps in local visitor time (Priority: P1)

The end client opens the public chat link and sees transcript timestamps in the timezone of its browser, regardless of the timezone server and timezone owner of the Portal.

**Why is this a priority?**: The end client does not know about server UTC and expects the usual local chat time.

**Independent verification**: Open ChatWebApp in two browser timezone and make sure the same message instants are displayed differently, but the ZZXPH0ZZ/wire value remains UTC.

**Acceptance scenarios**:

1. **Dano.** message created at `2026-07-08T19:30:00Z`, ** when** visitor browser timezone `America/New_York`, **then** ChatWebApp shows local visitor time with suffix/offset.
2. **Dano.** realtime operator message ** when ** ChatWebApp receives SignalR event ** then ** appended message uses the same local format as initial server-rendered transcript.

---

### User History 3 - Date filters work on local browser days (Priority: P1)

The user filters Dashboard, Sessions and Dialog Export by calendar dates and receives results for their local day, not for the UTC day.

**Why is this a priority?**: without this, the user in Pacific/Eastern timezone sees an incomplete or offset day.

**Independent verification**: Create sessions around midnight UTC and check the `2026-07-08` filter in `America/Los_Angeles` and `America/New_York`.

**Acceptance scenarios**:

1. **Dano.** The user in `America/Los_Angeles` selects From/To `2026-07-08`, ** when** applies the Sessions filter, **then** the server searches for the UTC range corresponding to `2026-07-08 00:00:00` through the next local midnight in Los Angeles.
2. **Dano.** DST transition day, ** when** the user filters Dialog Export by that date, ** then** range is built from local midnight to next local midnight without assuming that the day is always 24 hours.

---

### User Story 4 - Export includes UTC and local columns (Priority: P2)

The user downloads dialogs export and receives audit-friendly UTC columns plus local columns in the timezone browser from which the export was launched.

**Why is this a priority?**: The business user is comfortable reading local timestamps, and integrations and auditing need UTC values.

**Independent verification**: Download CSV/XLSX/JSON/PDF export from browser timezone `America/New_York` and check for UTC and local timestamp columns.

**Acceptance scenarios**:

1. **Dano.** Dialog Export download from browser timezone `America/New_York`, ** when** the user downloads CSV, ** then** ZZXPH1Z records contain UTC timestamp columns and matching local columns with timezone metadata.
2. **Dano.** webhook event delivery, ** when** an event is sent out, ** then** payload contains only UTC timestamp fields and does not add local/browser-specific fields.

---

### User Story 5 - Appointment booking without timezone conflicts (Priority: P1)

The owner of the business calendar keeps the calendar in his local timezone, and the visitor from another timezone can choose or name the time without hidden bias and without conflict slots.

**Why is this a priority?**: The vertical entry for services is critical for MVP scenarios, and the US has several timezone.

**Independent verification**: calendar `America/Los_Angeles`, visitor browser `America/New_York`; check allowed hours, slot confirmation, event `StartUtc/EndUtc`, local event date/time and conflict detection.

**Acceptance scenarios**:

1. **Dano.** business calendar in `America/Los_Angeles` from allowed hours 09:00-17:00 and visitor browser `America/New_York`, **when** visitorSelects server-offered slot `10:00 AM PDT`, then**** UI shows primary business time `10:00 AM PDT` and secondary visitorequivalent `1:00 PM EDT` and booking saves the event as business local `10:00` plus UTC instant.
2. **Dano.** visitor writes `tomorrow at 10` without explicit timezone, ** when** browser timezone `America/New_York`, **then** requestInterpreted as visitor browser time, converted to business time to check availability and confirmationBusiness time plus visitor time only if different.
3. **Dano.** When a visitor from another timezone chooses equivalent local time, then conflict detection blocks booking of the same business slot.
4. **Dano.** visitor browser timezone matches `Calendar.TimeZoneId`, ** when** appointment confirmation displays the selected slot, ** then** UI shows only business/calendar time without the duplicate string `Your time`.

### Border cases

- EF/SQL `datetime2` returns `DateTimeKind.Unspecified`; UI/API must not lose UTC semantics or serialize ambiguous local-looking timestamp.
- Browser timezone is unavailable or not supported by the server platform; the system uses secure fallback without distorting UTC.
- DST invalid local time: visitor/Portal local date/time falls into non-existent time; the user receives an understandable message or the system asks for clarification.
- DST ambiguous local time: The system selects a deterministic policy and/or asks for confirmation to avoid creating an incorrect appointment.
- Realtime updates and initial page render show the same local format.
- Export runs without JavaScript hidden timezone fields; the system saves UTC columns and adds local columns only when the valid browser timezone/offset context.
- Calendar owner changes `Calendar.TimeZoneId`; new bookings use the current timezone, historical events retain their own `TimeZoneId` and UTC instant.

## Requirements

### Functional requirements

- **FR-001: The system must continue to store persistent timestamps as UTC instants in existing `*Utc` fields and must not translate persisted values to browser local time before writing.
- **FR-002**: The system MUST give user timestamp values to HTML/API/realtime payloads as ISO-8601 UTC instants with an explicit UTC marker (`Z`) or equivalent unambiguous UTC representation.
- **FR-003**: Portal UI MUST display all user-facing timestamps in the timezone browser of the current user with a short timezone name plus numeric UTC offset, such as `PDT (UTC-07:00)`.
- **FR-004**: ChatWebApp UI MUST display transcript/realtime timestamps in the end client browser's timezone with a short timezone name plus numeric UTC offset, such as `EDT (UTC-04:00)`.
- **FR-005**: Server Razor/UI code MUST NOT use server `ToLocalTime()` as a client-local way to display timestamps.
- **FR-006**: Dashboard, Sessions and Dialog Export date filters MUST treat selected dates as browser-local calendar days and send/use the appropriate UTC range `[local midnight, next local midnight)`.
- **FR-007**: Date filter validation MUST compare local dates as user dates, not UTC instants.
- **FR-008**: Dialog Export preview MUST show timestamps in browser local timezone and downloaded CSV/XLSX/JSON/PDF packagesMUST contain UTC timestamp columns and additional local timestamp columns for the timezone exporting browseruser.
- **FR-009**: Webhook payloads MUST remain UTC-only for timestamp fields and MUST NOT add browser-local timestamp fields.
- **FR-010**: Email/event notification placeholders, where timestamp semantics are already called `Utc`, MUST save UTC fields; local email formatting is not included in this feature.
- **FR-011**: Calendar allowed hours, available slots, capacity, excluded dates, booking horizon and conflicts MUST be calculated in `Calendar.TimeZoneId` and not in the browser timezone of the owner of Portal or visitor.
- **FR-012**: Calendar event records MUST keep `StartUtc`, `EndUtc`, `LocalDate`, `LocalStartTime` and event `TimeZoneId` so that historical appointments remain interpreted after the calendar timezone change.
- **FR-013**: Appointment UI/AI confirmation MUST show business/calendar time as primary value and show visitor/browser time only when it differs from business/calendar time.
- **FR-014**: Ambiguous visitor phrases such as `tomorrow at 10` MUST be interpreted as visitor browser time.Convert to business/calendar timezone for availability/conflict checks and confirm to the user with business time plus visitortime only if they are different.
- **FR-015**: Server-offered slot selection MUST use stable server-provided slot identity or UTC instant and repeat server-side availability validation before booking.
- **FR-016**: UI labels MUST NOT be called column/filter `UTC` if displayed value is local browser time; UTC labels are only permissible for explicit UTC/audit/export/webhook fields.
- **FR-017: Implementation MUST cover initial render and realtime append/update paths with the same local formatting contract.
- **FR-018**: If browser timezone cannot be defined or validated, the system MUST keep UTC data and queries correct and show a safe fallback without silent time shift.
- **FR-019**: Browser timezone context MUST be used only as request-scoped input for current display.Filter, export download or appointment interpretation and MUST NOT be stored in persistent DB records.
- **FR-020**: Local timestamp formatting MUST include date/time, short timezone name and numeric UTC offset so that DST-related values are readable and testable.

### Authorization and security

- **AUTH-001**: Access to Portal pages remains through existing Identity authentication and owner-scope authorization; timezone display does not extend access to others.
- **AUTH-002**: Existing POST/state-changing actions retain antiforgery validation. Hidden fields with browser timezone/UTC bounds are considered untrusted input and must be server-validated.
- **AUTH-003**: Export download is only available to an authorized data owner and the existing entitlement checks.Local columns should not disclose more data than UTC columns.
- **AUTH-004**: Public ChatWebApp visitor timezone is used only as a request-scoped context for the current chat/appointmentUX and must not become persistent session/profile data or cross-session tracking identifier in this feature.

### Data and models

- **Substances**: UTC Timestamp, Request-scoped Browser Time Context, Local Display Timestamp, Local Date Filter Range, Export Local Timestamp Column, Calendar Time Zone, Visitor Time Zone, Appointment Slot.
- **Changes to ApplicationDbContext/EF Core models**: Schema changes are not planned. Runtime/read model normalization may mark existing `*Utc` DateTime values as UTC to avoid `DateTimeKind.Unspecified` ambiguity.
- **Source of business data**: existing MS SQL through EF Core for sessions, messages, attachments, contacts, calendars, event notifications and exports.
- **Business settings/tariffs/limits**: There are no new business-managed settings.
- **File configuration**: No new external integration is added. If Windows/IANA timezone mapping requires a library, `.env.example` does not change.

### Database and Database Project

- **Affected Database Project Objects**: schema changes are not required; existing `DATETIME2` `*Utc` columns and `CalendarEvents` local/UTC fields remain.
- **SQL security bindings**: SQL users/logins/server principals/role memberships are environment-specific and are not included in `Database.sqlproj`, DACPAC or schema compare/sync.
- **Expected schema diff**: Nope.
- **Transfer/backfill/cleanup of data**: No need.
- **Risks of deleting/changing existing data**: No planned destructive data changes.
- **Remote target database for sync**: It is not required because there is no schema diff.
- **Checking plan after schema sync**: not applicable; it is sufficient to confirm the absence of changes to the ZZXPH0ZZ/Database schema for this feature, unless the scheduling determines the need for schema change.

## Observations and errors

- **Logated events**: invalid/unrecognized browser timezone, fallback to UTC display/export local columns, malformed filter UTC bounds, appointment timezone interpretation, DST invalid/ambiguous local time, mismatch between selected slot and calendar availability.
- **Runtime service debug panel**: is not the primary UI of this feature; existing debug panel timestamps must follow Portal local display contract without adding DB persistence.
- **User errors**: If browser timezone is unavailable or date filter bounds invalid, the UI shows recoverable notification/validation message and preserves UTC-safe behavior.
- **Developer/operational errors**: Serilog logs include sanitized timezone id, offset, page/operation, user/session/calendar ids where already allowed, without message body, secrets, raw PII, or webhook secrets.

## Criteria for success

### Measurable results

- **SC-001**: 100% identified user-facing timestamp displays in Portal and ChatWebApp show browser-local time with short timezone name and numeric UTC offset, except explicitly UTC audit/export/webhook fields.
- **SC-002**: Date filter tests for at least two browser timezones (`America/Los_Angeles`, `America/New_York`) return expected sessions for local calendar days including a boundary near UTC midnight.
- **SC-003**: Dialog Export files in supported formats contain both UTC and local timestamp values for session/message/attachment timestamps when browser timezone is available.
- **SC-004**: Webhook payload regression confirms no browser-local timestamp fields are added.
- **SC-005**: Appointment booking regression with business calendar timezone different from visitor browser timezone preserves business slot rules, shows secondary visitor time only when different, and prevents duplicate/conflicting bookings.
- **SC-006**: Initial render and realtime updates display timestamps in the same local format on Sessions detail and ChatWebApp transcript.

## Verification plan

- **Minimum local inspection**: `dotnet build Portal/Portal.csproj --no-restore` and `dotnet build ChatWebApp/ChatWebApp.csproj --no-restore`. If an implementation changes `Database.sqlproj` or a full solution DBintegration, use Visual Studio MSBuild with SSDT, e.g. `MSBuild.exe Portal.sln /restore:false`; `dotnet build Portal.sln` is not validFull-solution testing for `.sqlproj`.
- **Backend checks**: add/update tests for UTC DateTime normalization, ISO UTC serialization contract includingPortal realtime payloads, local date filter UTC bounds, Dialog Export UTC/local columns, webhook UTC-only payload,email/event notification `Utc` placeholder preservation, calendar/visitor timezone conversion and conflict detection.
- **UI checks**: add/update Playwright tests in `Portal.UiTests` for Sessions list/detail including Debug Panel timestampswhen available, Chat Templates/event notification timestamp views, Dashboard filter, Dialog Export preview/download form timezonefields, ChatWebApp transcript/realtime timestamps, calendar appointment confirmation with different visitor/calendar timezone. Tests mustuse `Portal.UiTests/UiBrowserLauncher.cs`.
- **Launching UI tests**: check the `GET http://localhost:64921/Chats`; if the Portal is not running, raise the `docker compose -f Util/docker-compose.yml up --build -d` stack, wait for the `/Chats`, run the `dotnet test Portal.UiTests/Portal.UiTests.csproj --settings Portal.UiTests/portal-ui.local.runsettings --filter <filter>`, then stop the compose stack if it was raised only for the test.
- **Testing `.env.example`**: not applicable unless a new external integration/config. is added
- **Database checks**: Confirm the absence of schema diff. If plan phase adds schema impact, update spec/plan and run SSDT/MSBuild checks.
- **Feature Backlog closeout**: After successful checks, update `docs/Feature-Backlog.md` item `FB-064` to `[x]` and include this change in the final commit; if blocker remains, item remains `[ ]`.

## Assumptions

- Browser timezone is the source of truth for user-facing local display in Portal and ChatWebApp.
- Browser timezone context is request-scoped and is not persisted in the database.
- User-facing local timestamp suffix uses short timezone name plus numeric UTC offset.
- Export local columns use browser timezone of the user who starts the export.
- Webhooks remain UTC-only to keep external integration contracts deterministic.
- Appointment calendar business rules use business/calendar timezone from `Calendar.TimeZoneId`.
- Appointment displays show browser/visitor time only when it differs from business/calendar time.
- Ambiguous visitor appointment phrases without explicit timezone are interpreted as visitor browser time.
- Existing calendar local/UTC event fields are sufficient; no database migration is planned.
