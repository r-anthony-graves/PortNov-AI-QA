# Feature specification: Public ICS link for Calendars

**Feature Branch**: `FB-058-calendar-public-ics`  
**Created.**: 2026-06-26  
**Status**: Draft  
**Input description**: "In the Calendars -> Calendar -> Settings section, add the ability to publish a calendar forAdditions to external applications. ICS publication format, reading only. Add a Public Link block similar to Settings andExcluded dates with the ability to specify a URL-safe name without spaces, select the period of sharing 30/60/90 days, generate andSave the calendar access token. Reference format: [current server]/calendars/[calendar name]&token=...;current server add to.env as Server  BaseUrl.

## Purpose and boundaries

- **Purpose of the user script**: The owner of the Portal calendar receives a read-only public ICS link to the selected calendar and adds it to an external calendar application without two-way integration.
- **Outside the region**: Creating, modifying or removing events from external applications; Google Calendar API and othersprovider-specific integrations; CalDAV; reminders; recurring events; payments; change appointment booking runtime;The new frontend framework/icon package/build pipeline.
- **User roles affected**: Authorized Portal user as calendar owner; anonymous ICS client of an external calendar application that has a URL with a token; admin does not receive a separate UI.
- **BRD compliance**: supports `docs/Product.Name-BRD.md` sections 3.2 "Record for Services", 4 "Review of Solution", 5.0 "Configuration in the database"Data", 5.4 "AI dialogue engine" through portability of appointments to external tools of the owner. Considers the section10: Google Calendar integration remains post-MVP and is not included in scope.
- **backlog correspondence**: `docs/Feature-Backlog.md`, item `ZFB-058: Public ICS link for Calendars'.
- **Backlog closeout**: After successful implementation of item `FB-058` in `docs/Feature-Backlog.md` should be updated to `[x]` until final commit; if blocker is expected, item remains open and blocker is fixed.
- **Bug Backlog Compliance**: Not applicable.
- **Git workflow**: current feature branch `FB-058-calendar-public-ics` created via Spec Kit git extension to backlog/spec. change
- **MVP/US market/out-of-scope check**: The feature improves the MVP vertical record for services for the US market because the owner canSee appointments in the usual external calendar. It does not add post-MVP external calendar sync, Google CalendarAPI, reminders, payments or compliance-heavy medical workflow.

## Clarifications

### Session 2026-06-26

- Q: How to store ICS token? A: Store only hashed token; full URL is copyable only immediately after generate/regenerate; later UI shows masked token and offers regenerate.
- Q: What is the uniqueness of `calendar_name`? Owner-scoped unique: one owner cannot have two active public links with the same public name; different owners may reuse it.
- Q: Should event notes be included in ICS? A: Owner toggle: Public Link block has a checkbox to include/exclude notes in ICS.

## UI, navigation and coordination

- **Pages affected**: An existing `Calendars -> Calendar -> Settings` page for a specific calendar.
- **Shapes affected**: a new `Public Link` block inside the existing `Settings` tab. Fields: `Public calendar name` required text max 160, onlyURL-safe lowercase letters/digits/hyphen, no spaces, unique among the current owner's active public links; `Sharing period` required selectwith options `30`, `60`, `90` days and default `30`; `Include notes in ICS` checkbox, default off for newpublications; copyable `Public ICS link` only immediately after token generate/regenerate; masked token/link state after reload; actions`Save public link`, ZZXPH11ZZ/ZZXPH12ZZ, `Copy link`, `Disable public link`.
- **Affected tables/lists**: existing event/calendar tables remain visible as before; new `Public Link` block shows current publication state and masked token state, not a new list.
- **Changes to sidebar/topbar/breadcrumbs/profile/search**: Nope. Existing `Calendars` sidebar item, breadcrumbs and topbar remain unchanged.
- **UI alternatives that require harmonization**: Nope. Add block `Public Link` in `Calendars -> Calendar -> Settings`, analogous to existing `Settings` and `Excluded dates` blocks.
- **Selected and agreed decision**: do not add a new tab or page. Add a third `ibox` block `Public Link` in `_CalendarSettingsTab` after the main `Settings` block and before/near `Excluded dates`, preserving the current tab and query contract `tab=settings`.
- **UILib reference examples**: verified by `UILib/form_basic.html` for ibox form layout, input groups and validation states; `UILib/buttons.html` forFont Awesome action buttons; ZZXPH2ZZ/ZZXPH3ZZ for preserving the existing tab pattern; `UILib/notifications.html` and `docs/Portal-UI-Conventions.md` for resultnotifications; existing `Portal/Views/Calendars/_CalendarSettingsTab.cshtml` for local block style.
- **Component style**: use existing `_Layout.cshtml`, `_Navigation.cshtml`, `_TopNavbar.cshtml`, `wrapper wrapper-content`, `ibox`, Bootstrap grid, `form-group`, `form-control`, `btn`, Font Awesome icons and the current Calendars Razor partial pattern.
- **Portal UI Conventions**: state-changing actions use POST with antiforgery and TempData notification stack. `Regenerate token` and `Disable public link` are irreversible-like for external subscriptions and must use the shared confirmation dialog. No native `alert`/`confirm`.

## User scenarios and verification

### User History 1 - Create a Public ICS Link (Priority: P1)

As a calendar owner, I want to set a public name, select a publication period, and generate a token to copy the ICS link and add the calendar to an external application.

**Why is this a priority?**: save public link and token the external calendar cannot subscribe to Portal appointments

**Independent verification**: open existing calendar `Settings`, fill in `Public calendar name`, select `30/60/90 days`, generate token, save, verify copyable link format and successful notification.

**Acceptance scenarios**:

1. **Dano.** active calendar without public link, ** when** the owner enters `my-service-calendar`, selects `30 days`, leaves `Include notes in ICS` offand clicks ZZXPH3ZZ/ZZXPH4ZZ, **then** the system saves publication settings and shows a copyable URL beginning withconfigured `Server__BaseUrl`.
2. **Dano.** The owner has entered the name `My Calendar` or `my_calendar`, ** when** he keeps the Public Link, **then** the retention is blocked.with field-level validation explaining that only URL-safe slug characters are allowed and spaces are not allowed.
3. **Dano.** public link retained, ** when** owner of reloads `Calendars -> Calendar -> Settings`, ** then** block shows the saved public name, selected sharing period and current link state without requiring a new calendar setup.

---

### User History 2 - Connect feed in an external application (Priority: P1)

As a calendar owner, I want an external calendar app to be able to read ICS feed by URL+token to see upcoming appointments without logging into Portal.

**Why is this a priority?**: Read-only subscription through the standard ICS format.

**Independent verification**: perform anonymous GET at generated URL and verify `text/calendar` response with active events for selected period and no state-changing capability.

**Acceptance scenarios**:

1. **Dano.** calendar has active manual and AI-created appointments inside selected sharing period, ** when** externalclient requests generated by ICS URL with token, **then** response is valid ICS that can be added to Microsoft Outlook,Apple Calendar/Mac Calendar and other standards-compliant calendar applications, and contains those appointments withsummary, start/end time and timezone-safe date/time values.
2. **Dano.** appointment belongs to another owner/calendar, ** when ** same token feed is requested, ** then ** that appointment is not present in the ICS output.
3. **Dano.** request is missing token or uses wrong token, ** when** endpoint is requested anonymously, ** then** system rejects the request without leaking whether a calendar/public name exists.
4. **Dano.** appointment is outside selected 30/60/90-day sharing period, ** when** feed is requested, **then** it is excluded from the output.
5. **Dano.** event has notes and `Include notes in ICS` is enabled, ** when** feed is requested with a valid token, **then** ICS`DESCRIPTION` contains the owner-visible event notes without transcript, raw structured JSON or debug data.
6. **Dano.** event has notes and `Include notes in ICS` is disabled, ** when** feed is requested with a valid token, **then** ICS omits event notes or uses only minimal non-PII description text.

---

### User Story 3 - Manage public link security (Priority: P1)

As a calendar owner, I want a regenerate or disable token to quickly revoke an old ICS link if it has been disclosed or is no longer needed.

**Why is this a priority?**: Anonymous read access; owner must be able to revoke access without deleting ZZXPH0Z

**Independent verification**: regenerate token and verify old URL stops working while new URL works; disable publication and verify all public feed requests are rejected.

**Acceptance scenarios**:

1. **Dano.** saved public link, ** when** owner confirms `Regenerate token`, **then** old URL stops returning ICS and new copyable URL works.
2. **Dano.** saved public link, ** when** owner confirms `Disable public link`, ** then** publication becomes inactive and anonymous requests with the previous token no longer return calendar data.
3. **Dano.** regenerate/disable succeeds, ** when** Portal redirects back to `Settings`, **then** result is shown through the shared notification stack without layout shift.

### Border cases

- `Server__BaseUrl` is missing or invalid: Portal cannot present a public link and shows a clear configuration error to the owner; token generation should not create a misleading URL.
- `Server__BaseUrl` has a trailing slash: generated URL normalizes to exactly one slash before `/calendars/...`.
- Public calendar name differs only by case: validation normalizes to lowercase and rejects conflicts among the current owner's active public links; another owner may use the same normalized name.
- Calendar is archived: existing public link is disabled or no longer returns events; owner cannot generate a new active public link for an archived calendar.
- Event title or notes contain PII: ICS output includes event notes only when the owner explicitly enabled `Include notes in ICS`; even then, it must not include hidden debug data, chat transcript or raw structured JSON.
- Canceled event exists in the period: it must not appear as an active booking in the ICS feed; if cancellation export is not explicitly implemented, omission is acceptable for MVP.
- External calendar sends repeated GET requests: requests are idempotent and do not update calendar/event state except safe access diagnostics.
- URL-safe name is changed after external subscription: newly generated link uses the new name; old link behavior follows token/slug validation and must not expose cross-calendar data.
- Long event titles or notes exceed a single ICS content line: output must use RFC5545 line folding so common clients such as Microsoft Outlook and Apple Calendar/Mac Calendar can parse the feed.

## Requirements

### Functional requirements

- **FR-001**: System MUST add a `Public Link` block to existing `Calendars -> Calendar -> Settings` for active calendars.
- **FR-002**: The user must be able to enter a public calendar name used in the URL path segment.
- **FR-003**: Public calendar name MUST be URL-safe: lowercase `a-z`, digits and hyphen only; no spaces; trimmed; max 160 characters; must not be empty when publication is active.
- **FR-003a**: Public calendar name MUST be unique among active public links owned by the same user; different owners may use the same public name because the token authorizes a specific publication.
- **FR-004**: The system MUST provide `Sharing period` select with exactly `30`, `60`, `90` day options and default value `30`.
- **FR-005**: The user must be able to generate and save an access token for the selected calendar publication.
- **FR-006**: Generated public URL MUST use configured `Server__BaseUrl` and canonical format `[Server__BaseUrl]/calendars/[calendar_name]?token=...`.
- **FR-007**: The prompt-provided `&token=...` format is treated as the required token query parameter; if additional query parameters are added later, they use normal `&` query syntax after `?token=...`.
- SHOULD show a copyable public ICS link only in the current response immediately after tokengenerate/regenerate, when a valid public name, sharing period and `Server__BaseUrl` are configured; after reload, UI shows masked token/linkState and offers regenerate to obtain a new copyable URL.
- **FR-009**: Anonymous GET to the public ICS URL with a valid token MUST return read-only ICS (`text/calendar`) for the selected calendar.
- **FR-010**: ICS feed MUST include active `CalendarEvent` records for the selected calendar from current calendar-local date through current date plus selected sharing period.
- **FR-011**: ICS feed MUST include manual and AI-created appointments that meet the period/status rules.
- **FR-011a**: Public Link settings MUST include `Include notes in ICS` checkbox, default off for new publications.
- **FR-011b**: When `Include notes in ICS` is enabled, ICS `DESCRIPTION` MUST include owner-visible `CalendarEvent.Notes`; when disabled, ICS MUST omit notes or use only minimal non-PII description text.
- **FR-012**: ICS feed MUST NOT expose appointments from other owners/calendars, archived calendars or events outside the selected sharing period.
- **FR-013**: Public ICS endpoint MUST NOT expose any create/update/delete operation and MUST NOT require Portal login when token is valid.
- **FR-014**: Missing, invalid, disabled or stale token MUST be rejected with a generic response that does not reveal owner, calendar id, event count or whether public name exists.
- **FR-015**: User MUST be able to regenerate token; regeneration invalidates previously generated URLs for the same publication.
- **FR-016**: User MUST be able to disable public link; disabling stops future anonymous ICS access without deleting calendar or events.
- **FR-017: Regenerate and disable actions MUST use confirmation dialog because they break existing external subscriptions.
- **FR-018**: All Portal state-changing actions for public link settings/token lifecycle MUST use POST, antiforgery token and server-side validation.
- **FR-019**: `.env` examples MUST document non-secret `Server__BaseUrl` for Portal local and compose runs.
- **FR-020**: System MUST NOT add Google Calendar API, two-way synchronization, CalDAV, reminders or a new frontend pipeline in this feature.

### Authorization and security

- **AUTH-001**: Only authenticated owner can view or change Public Link settings for their calendar; every Portal request filters by `OwnerUserId`.
- **AUTH-002**: Anonymous ICS access is authorized only by valid token tied to a single calendar publication and must not accept arbitrary owner/calendar ids from client input.
- **AUTH-003**: Token is secret-equivalent. The database stores only a token hash/verifier, not plaintext token. Full token and full public URL must not be written to Serilog, debug panel, exception messages or analytics events.
- **AUTH-004**: Regenerating token invalidates previous token immediately after successful save.
- **AUTH-005**: Disabling public link revokes anonymous read access while preserving calendar/events.
- **AUTH-006**: Calendar event notes may contain PII; ICS export includes notes only when the owner explicitly enables `Include notes in ICS`. It must not include raw chat transcripts, structured JSON, debug prompts or hidden diagnostics.

### Data and models

- **Substances**: existing `Calendar`, `CalendarEvent`; new `CalendarPublicLink` publication settings for a calendar: calendar id, owner id, public name/slug normalized to owner-scoped active uniqueness, sharing period days, include notes in ICS flag default false, token hash/verifier (plaintext token is never persisted), active state, created/updated/regenerated/disabled timestamps.
- **Changes to ApplicationDbContext/EF Core models**: add owner-scoped model for calendar public link settings and relationship to `Calendar`; runtime data access remains EF Core.
- **Source of business data**: shared MS SQL database through existing `ApplicationDbContext`; Portal and public ICS endpoint use the same calendar/event data.
- **Business settings/tariffs/limits**: per-calendar publication settings are business data stored in MS SQL, not YAML/JSON/static files.
- **File configuration**: add non-secret `Server__BaseUrl` to `Portal/.env.example` and `Util/.env.portal.example`; root `.env.example` may mention the canonical variable location. No real hostnames/secrets in tracked examples.

### Database and Database Project

- **Affected Database Project Objects**: add `dbo.CalendarPublicLinks` or equivalent additive owner-scoped publication table; foreign keys to `dbo.Calendars` and `dbo.AspNetUsers`; filtered unique index or equivalent constraint for active `(OwnerUserId, PublicNameNormalized)`; lookup index by token hash/verifier; constraints for active state and sharing period values `30`, `60`, `90`.
- **Expected schema diff**: additive table/indexes/constraints only; existing `dbo.Calendars`, `dbo.CalendarEvents`, `dbo.CalendarExcludedDates` and `dbo.ChatTemplateCalendarSettings` must not be destructively changed.
- **Transfer/backfill/cleanup of data**: no backfill required; existing calendars start with no active public link.
- **Risks of deleting/changing existing data**: low; feature adds publication settings and does not delete calendar/event records. Token regeneration/disable affects external access only.
- **Remote target database for sync**: same remote MS SQL database used by current Portal/ChatWebApp schema compare/sync process; connection details stay in deployment environment and are not stored in spec.
- **Checking plan after schema sync**: schema compare shows only expected public link objects; smoke query verifies a calendar can have no public link by default, one active publication after save, and token regeneration updates publication without changing events.

## Observations and errors

- **Logated events**: public link saved, token generated/regenerated, public link disabled, ICS feed requested, ICS request rejected by reason category, ICS generation failed; logs use safe identifiers/reason codes and may record whether notes export is enabled, but never include full token, full URL, event notes or PII-heavy values.
- **Runtime service debug panel**: not used; this is Portal calendar publishing, not chat runtime orchestration.
- **User errors**: validation errors appear near Public Link fields; operation result uses shared notification stack. Missing `Server__BaseUrl` shows actionable configuration error in the block.
- **Developer/operational errors**: diagnostics identify missing/invalid base URL, token lookup failure, denied owner access, invalid slug, schema/data mismatch and ICS serialization failure with safe ids and reason codes.

## Criteria for success

### Measurable results

- **SC-001**: In 100% covered owner scenarios, a user can create a public ICS link for an active calendar in under 2 minutes using the existing Settings page.
- **SC-002**: In 100% covered external access scenarios, valid token returns parseable ICS and invalid/missing/disabled token does not return calendar data.
- **SC-003**: In 100% covered owner-scope scenarios, feed contains only events from the selected owner's selected calendar and never includes other owners/calendars.
- **SC-004**: In 100% covered period scenarios, events outside selected 30/60/90-day window are excluded.
- **SC-005**: Regenerating token invalidates the old URL and makes the new URL work in the same verification run.
- **SC-006**: Public Link UI has no horizontal overflow, broken button text or incoherent overlap on supported desktop and mobile viewport widths.
- **SC-007**: In 100% covered notes-export scenarios, notes appear in ICS only when `Include notes in ICS` is enabled and are omitted when disabled.
- **SC-008**: Generated ICS feed can be added to Microsoft Outlook, Apple Calendar/Mac Calendar and other standards-compliant calendar apps in covered compatibility smoke checks, including events with long folded titles/notes.

## Verification plan

- **Minimum local inspection**: `dotnet build Portal.sln --no-restore`.
- **Backend checks**: add/update `Portal.Tests` with filter `FB058|CalendarPublicLink|Ics` for slug validation, owner-scoped public name uniqueness, same slug allowed for different owners, sharing period options, include-notes flag default false and ICS `DESCRIPTION` behavior, owner scoping, token generation/regeneration/disable, token hash/verifier persistence without plaintext token, missing `Server__BaseUrl`, anonymous token access, ICS content type, CRLF endings, RFC5545 escaping/line folding and period filtering.
- **UI checks**: add/update `Portal.UiTests/FB-058-calendar-public-ics.cs`; verify Public Link block in `Calendars -> Calendar -> Settings`, slug validation, period select, `Include notes in ICS` checkbox default off and persistence, generate/save/copy state available only immediately after generate/regenerate, masked state after reload, regenerate/disable confirmation dialogs, notifications, desktop/mobile layout. Tests must use `Portal.UiTests/UiBrowserLauncher.cs`. References: `UILib/form_basic.html`, `UILib/buttons.html`, `UILib/notifications.html`, existing `_CalendarSettingsTab.cshtml`.
- **ICS compatibility smoke**: after generated URL works anonymously, verify subscription/import in Microsoft Outlook and Apple Calendar/Mac Calendar when those clients are available in the test environment; if unavailable, verify the feed with parser-level checks and record the limitation in `quickstart.md`.
- **Pre-fix UI Verification for Bugfix**: Not applicable.
- **Post-fix UI Verification for Bugfix**: Not applicable.
- **Git branch/commit for bugfix**: Not applicable.
- **Launching UI tests**: check the `GET http://localhost:64921/Chats`; if the Portal is not running, raise the `docker compose -f Util/docker-compose.yml up --build -d` stack, wait for the `/Chats`, run the `dotnet test Portal.UiTests/Portal.UiTests.csproj --settings Portal.UiTests/portal-ui.local.runsettings --filter FB058`, then stop the compose stack if it was raised only for the test.
- **Testing `.env.example`**: verify `Server__BaseUrl` appears in `Portal/.env.example` and `Util/.env.portal.example` with safe non-secret placeholder and no real secret; root `.env.example` remains consistent with app-specific env guidance.
- **Database checks**: build Database project/schema compare, verify only expected public link objects are added, no EF migrations are introduced, and post-sync smoke query confirms public link lifecycle without modifying existing calendar events.
- **Feature Backlog closeout**: after successful implementation and verification, update only `docs/Feature-Backlog.md` item `FB-058` to `[x]` before final commit. If implementation is blocked, leave `[ ]` and document blocker/residual risk.

## Assumptions

- `calendar_name` in the requested URL is treated as a URL slug chosen by the owner, not the internal `Calendar.Name`.
- The owner-provided `&token=...` example means that token is a query parameter; canonical generated URL uses `?token=...` for the first query parameter.
- Sharing period means upcoming active events from current date in the calendar's timezone through N days ahead, where N is `30`, `60` or `90`.
- Default sharing period is `30` days.
- `Include notes in ICS` is an owner-controlled publication setting and defaults to off for new public links to reduce accidental PII exposure.
- Public ICS feed is read-only subscription output; external apps may cache it and poll repeatedly.
- `Server__BaseUrl` is non-secret environment configuration for the public Portal base URL and should be normalized without trailing slash when generating links.
