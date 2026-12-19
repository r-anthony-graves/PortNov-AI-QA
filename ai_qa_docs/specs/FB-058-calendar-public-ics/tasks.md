# Tasks: Public ICS link for Calendars

**Input data**: Design documents from `/specs/FB-058-calendar-public-ics/`  
**Preconditions**: [plan.md](./plan.md), [spec.md](./spec.md), [research.md](./research.md), [data-model.md](./data-model.md), [contracts/](./contracts/), [quickstart.md](./quickstart.md)

**Tests**: The feature changes schema/data access, token security, anonymous endpoint and UI, so backend tests and Playwright UI tests are mandatory.  
**Observability**: Important events are logged through Serilog without token, full URL, notes, transcript, raw structured JSON or redundant PII. Runtime service debug panel is not used.

## Format: '[ID] [P?] [Story] Description'

- **[P]**: can be executed in parallel if the files are different and there is no dependency
- **[Story]**: user story (`US1`, `US2`, `US3`)
- The description specifies the exact path to the file or explicitly states that the task does not change files.

## Phase 1: Setup (Common Infrastructure)

**Appointment**: Prepare the working context and fix the limitations before changing the production code.

- [X] T001 Check that the current branch of `FB-058-calendar-public-ics` and active spec points to `specs/FB-058-calendar-public-ics` in `.specify/feature.json` (no file change)
- [X] T002 Check the agreed UI/navigation solution and UILib references in `specs/FB-058-calendar-public-ics/spec.md`
- [X] T003 Check Constitutional Gates, Database Workflow and Test Plan in `specs/FB-058-calendar-public-ics/plan.md`
- [X] T004 [P] Check management contract for owner actions in `specs/FB-058-calendar-public-ics/contracts/calendar-public-link-management.md`
- [X] T005 [P] Check public endpoint contract for anonymous ICS feed in `specs/FB-058-calendar-public-ics/contracts/public-ics-feed.md`
- [X] T006 Check existing calendar settings UI pattern in ZZXPH0Z

---

## Phase 2: Foundational (Blocking Preconditions)

**Appointment**: Add the general schema, EF model, configuration, DI and test scaffolding that all user stories need.

**Critical: You cannot start a user story work until this phase is complete.

- [X] T007 Add SQL table, constraints and indexes for `dbo.CalendarPublicLinks` to `Database/dbo/Tables/CalendarPublicLinks.sql`
- [X] T008 Add `Database/dbo/Tables/CalendarPublicLinks.sql` to `Database/Database.sqlproj`
- [X] T009 Add entity `CalendarPublicLink` and relationship with `Calendar` to `Portal/Models/Calendars/CalendarModels.cs`
- [X] T010 Add `DbSet<CalendarPublicLink>` and Fluent configuration/indexes/constraints to `Portal/Data/ApplicationDbContext.cs`
- [X] T011 [P] Add public link view models/options to `Portal/Models/Calendars/CalendarViewModels.cs`
- [X] T012 [P] Add `Server__BaseUrl=<portal-public-base-url>` with safe comment in `Portal/.env.example`
- [X] T013 [P] Add `Server__BaseUrl=<portal-public-base-url>` with safe comment in `Util/.env.portal.example`
- [X] T014 Create service interfaces/contracts for public link lifecycle and ICS generation in ZZXPH0Z
- [X] T015 Create base URL validation/normalization helper for `Server__BaseUrl` in `Portal/Services/Calendars/CalendarPublicLinkService.cs`
- [X] T016 Create cryptographically secure random token generation and deterministic hash/verification helper without plaintext persistence
- [X] T017 Register calendar public link services in DI in `Portal/Program.cs`
- [X] T018 [P] Add test fixture helpers for CalendarPublicLink to `Portal.Tests/Calendars/FB058_CalendarPublicIcsTests.cs`
- [X] T019 Add UI test class skeleton with `UiBrowserLauncher` to `Portal.UiTests/FB-058-calendar-public-ics.cs`
- [X] T020 EF Migrations and Code First Workflow (no file change)

**Checkpoint: Foundation is ready, user stories can be implemented.

---

## Phase 3: User History 1 - Create a Public ICS Link (Priority: P1)

**Purpose**: The calendar owner configures the public name, sharing period, notes flag and generates a one-time copyable ICS URL.  
**Independent verification**: open `Calendars -> Calendar -> Settings`, fill in Public Link, generate/save, see URL with `Server__BaseUrl`, reload shows saved state without full token.

### Tests / Verification for User History 1

- [X] T021 [P] [US1] Add backend tests for slug validation, owner-scoped uniqueness, 30/60/90 period and `IncludeNotesInIcs` default false to `Portal.Tests/Calendars/FB058_CalendarPublicIcsTests.cs`
- [X] T022 [P] [US1] Add backend tests for cryptographically random token generation, one-time URL, missing/invalid `Server__BaseUrl` and no plaintext token persistence in `Portal.Tests/Calendars/FB058_CalendarPublicIcsTests.cs`
- [X] T023 [US1] Add Playwright UI test for Public Link block, invalid slug, period select, notes checkbox, generate/copy and masked reload state in `Portal.UiTests/FB-058-calendar-public-ics.cs`

### Implementation of user history 1

- [X] T024 [US1] Implement normalize/validate/save public link settings in `Portal/Services/Calendars/CalendarPublicLinkService.cs`
- [X] T025 [US1] Create token and one-time public URL response model
- [X] T026 [US1] Integrate Public Link hydration into `CalendarDetailsViewModel` via `Portal/Services/Calendars/CalendarSettingsService.cs`
- [X] T027 [US1] Add owner POST actions `PublicLink` and `PublicLink/Generate` with `[ValidateAntiForgeryToken]`, owner filtering, ModelState/server-side validation and safe result handling in `Portal/Controllers/CalendarsController.cs`
- [X] T028 [US1] Add `Public Link` ibox with fields/actions/copyable URL state to `Portal/Views/Calendars/_CalendarSettingsTab.cshtml`
- [X] T029 [US1] Add field-level validation messages and safe operation notifications for Public Link forms in `Portal/Views/Calendars/_CalendarSettingsTab.cshtml`
- [X] T030 [US1] Add safe Serilog events for save/generate/config error without token/full URL to `Portal/Services/Calendars/CalendarPublicLinkService.cs`

**Checkpoint: US1 is functional and verifiable independently.

---

## Phase 4: User History 2 - Connect feed in an external application (Priority: P1)

**Purpose**: An anonymous external calendar client reads valid read-only ICS feed on URL+token without Portal login.  
**Independent verification**: anonymous GET generated URL returns `text/calendar`; invalid/missing token returns generic 404; feed contains only active events in selected period and owner/calendar scope.

### Tests / Verification for User History 2

- [X] T031 [P] [US2] Add backend tests for ICS serializer escaping, CRLF endings, RFC5545 line folding, UTC dates, optional DESCRIPTION and Outlook/Mac Calendar-compatible content shape in `Portal.Tests/Calendars/FB058_CalendarPublicIcsTests.cs`
- [X] T032 [P] [US2] Add backend tests for feed period filtering, active-only events, owner/calendar scoping and archived calendar rejection in `Portal.Tests/Calendars/FB058_CalendarPublicIcsTests.cs`
- [X] T033 [P] [US2] Add backend/controller tests for anonymous valid token response, generic 404 for missing/invalid/stale token and slug mismatch in `Portal.Tests/Calendars/FB058_CalendarPublicIcsTests.cs`

### Implementation of user history 2

- [X] T034 [ZUS2] Implement `CalendarIcsSerializer` with CRLF, RFC5545 text escaping, RFC5545 line folding, UTC ZZXPH1ZZ/ZZXPH2ZZ, `UID`, ZZXPH2Z,optional `DESCRIPTION` and compatibility with Microsoft Outlook and Apple Calendar/Mac Calendar
- [X] T035 [US2] Implement anonymous feed resolution by slug+token with constant-time hash verification in ZZXPH0Z
- [X] T036 [US2] Active event query for calendar-local sharing window and notes toggle in ZZXPH0Z
- [X] T037 [ZUS2] Add `[AllowAnonymous]` controller route `GET /calendars/{calendar_name}` to `Portal/Controllers/CalendarPublicLinksController.cs`
- [X] T038 [ZUS2] Install `text/calendar; charset=utf-8`, inline filename and `Cache-Control: no-store` in `Portal/Controllers/CalendarPublicLinksController.cs`
- [X] T039 [US2] Add safe Serilog events/reason codes for ICS generated/rejected without token/full URL/notes in `Portal/Controllers/CalendarPublicLinksController.cs`

**Checkpoint: US2 is functional and verifiable independently after US1-generated token.

---

## Phase 5: User Story 3 - Manage public link security (Priority: P1)

**Purpose**: The owner can regenerate or disable public link, old URLs stop working, UI shows confirmations and notifications.  
**Independent verification**: regenerate makes old URL generic 404 and new URL valid; disable makes current URL generic 404; UI uses shared confirmation dialog and notification stack.

### Tests / Verification for User History 3

- [X] T040 [P] [US3] Add backend tests for token regeneration invalidates old URL and keep settings in `Portal.Tests/Calendars/FB058_CalendarPublicIcsTests.cs`
- [X] T041 [P] [US3] Add backend tests for disable publication and archived calendar blocks generation/feed access to `Portal.Tests/Calendars/FB058_CalendarPublicIcsTests.cs`
- [X] T042 [US3] Add Playwright UI test for regenerate/disable confirmation dialogs, notifications and old/new URL behavior to `Portal.UiTests/FB-058-calendar-public-ics.cs`

### Implementation of user history 3

- [X] T043 [US3] Regenerate token lifecycle and stale token rejection in `Portal/Services/Calendars/CalendarPublicLinkService.cs`
- [X] T044 [US3] Disable public link lifecycle in ZZXPH0Z
- [X] T045 [ZUS3] Add owner POST action `PublicLink/Disable` and regenerate branch in generate action with `[ValidateAntiForgeryToken]`, owner filtering, ModelState/server-side validation and safe result handling in `Portal/Controllers/CalendarsController.cs`
- [X] T046 [US3] Add shared confirmation dialog attributes for regenerate and disable in `Portal/Views/Calendars/_CalendarSettingsTab.cshtml`
- [X] T047 [US3] Add disabled/active/masked state rendering to `Portal/Views/Calendars/_CalendarSettingsTab.cshtml`
- [X] T048 [US3] Add safe Serilog events for regenerate/disable without token/full URL to `Portal/Services/Calendars/CalendarPublicLinkService.cs`

**Checkpoint**: US3 is functional and verifiable independently after the ZZXPH1ZZ/ZZXPH2ZZ token/feed path.

---

## Final Phase: Polish and Cross-cutting Concerns

**Appointment**: Final check, documentation of results and closeout.

- [X] T049 Check `Server__BaseUrl` in env examples and absence of real secrets in `Portal/.env.example`
- [X] T050 Check `Server__BaseUrl` in compose env example and absence of real secrets in `Util/.env.portal.example`
- [X] T051 [P] Check no direct Playwright browser launch outside helper for this feature
- [X] T052 [P] Verify compliance with `UILib/form_basic.html`, `UILib/buttons.html`, `UILib/tabs.html`, `UILib/tabs_panels.html`, `UILib/notifications.html` and Portal UI conventions in `Portal/Views/Calendars/_CalendarSettingsTab.cshtml`
- [X] T053 Check absence of token/full URL/event notes in logs and exception messages in `Portal/Services/Calendars/CalendarPublicLinkService.cs`
- [X] T054 Perform backend tests `dotnet test Portal.Tests/Portal.Tests.csproj --filter "FB058|CalendarPublicLink|Ics"` (no file change)
- [X] T055 Minimum build of `dotnet build Portal.sln --no-restore` (no file change)
- [X] T056 Check UI readiness `GET http://localhost:64921/Chats`; if the Portal is not running, raise `docker compose -f Util/docker-compose.yml up --build -d` (no file change)
- [X] T057 Perform UI tests `dotnet test Portal.UiTests/Portal.UiTests.csproj --settings Portal.UiTests/portal-ui.local.runsettings --filter FB058`, then manual smoke subscription/import ICS URL in Microsoft Outlook and Apple Calendar/MacCalendar if available, and stop compose stack if it was started only for tests (no file change)
- [X] T058 Check desktop/mobile layout, empty/config-error states, validation errors, no overlap and keyboard access for Public Link block in `Portal/Views/Calendars/_CalendarSettingsTab.cshtml`
- [X] T059 Database schema compare/sync plan for remote target DB and expected additive diff only for `Database/dbo/Tables/CalendarPublicLinks.sql` (no file change)
- [X] T060 Check no EF migrations added to repository for FB-058 (no file change)
- [X] T061 Update actual verification results, blockers or residual risk in `specs/FB-058-calendar-public-ics/quickstart.md`
- [X] T062 After successful checks, update only item `FB-058` with `[ ]` on `[x]` in `docs/Feature-Backlog.md`

---

## Dependencies and implementation

- **Phase 1 Setup: no dependencies.
- **Phase 2 Foundational**: Depends on Setup and blocks all user stories.
- **US1 (Phase 3)**: depends on Foundation; gives owner UI/settings/token generation and MVP management path.
- **US2 (Phase 4)**: depends on Foundation and US1 token generation path; endpoint/feed tests can be written in parallel after entity/service contracts.
- **US3 (Phase 5)**: depends on US1 settings/token lifecycle and US2 feed rejection path.
- **Final Phase**: After the selected user stories

## Parallel execution examples

### US1

```text
T021 and T022 can be authored together in Portal.Tests/Calendars/FB058_CalendarPublicIcsTests.cs before T024/T025.
T023 can be authored in Portal.UiTests/FB-058-calendar-public-ics.cs while T024/T025 implement backend behavior.
T028/T029 can be worked after T026 exposes the view model.
```

### US2

```text
T031, T032 and T033 can be prepared as test cases before T034-T037.
T034 can be implemented independently from T037 once the serializer input contract is decided.
T038 and T039 can be completed after T037 creates the controller.
```

### US3

```text
T040 and T041 can be added before T043/T044.
T042 can be added after US1 UI test helpers exist.
T046/T047 can be completed after T045 exposes the regenerate/disable routes.
```

## Implementation strategy

### MVP first

1. Complete Phase 1 and Phase 2.
2. US1: Owner can configure and generate one-time public URL.
3. Check US1 independently through backend and UI tests.

### Incremental delivery

1. Add US2 anonymous ICS feed and verify contract with generated URL.
2. Add US3 regenerate/disable lifecycle and verify old URLs stop working.
3. Run final build/backend/UI/schema/env checks.
4. Close `docs/Feature-Backlog.md` item `FB-058` only after successful verification.

## Notes

- Do not add EF migrations or Code First schema workflow.
- Do not add Google Calendar API, CalDAV, reminders, two-way sync, new UI framework, icon pack or frontend build pipeline.
- Token/full URL are secret-equivalent: never persist plaintext token, never log full URL.
- ICS output must remain standards-friendly for Microsoft Outlook, Apple Calendar/Mac Calendar and other common calendar clients.
- `IncludeNotesInIcs` defaults off and is the only path for exporting `CalendarEvent.Notes` into ICS `DESCRIPTION`.
- Playwright feature tests must use `Portal.UiTests/UiBrowserLauncher.cs`.
