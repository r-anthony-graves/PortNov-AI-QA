# Bugfix specification: FIX-093 Quick Setup calendar client timezone

**Feature Branch**: `FIX-093-quick-setup-calendar-client-timezone`
**Created.**: 2026-08-14  
**Status**: Draft  
**Input description**: A Quick Setup Agent must create a calendar in a client’s timezone that creates a template.

## Purpose and boundaries

- **Purpose of the user script**: authorized Portal user creates an event-capable Chat Template through Quick Setup and the generated Calendar uses the Portal user's browser timezone.
- **Outside the region**: changing runtime appointment parsing, changing visitor timezone handling, changing manual Calendars create/edit defaults, changing existing calendars.
- **User roles affected**: authorized Portal user.
- **BRD compliance**: `docs/Product.Name-BRD.md`, MVP quick setup and calendar-enabled chat flows.
- **backlog correspondence**: `docs/Feature-Backlog.md` item `FB-071: Quick Setup agent`; bugfix tracked as `FIX-093`.
- **Backlog closeout**: Not applicable.
- **Bug Backlog Compliance**: `docs/Bug-Backlog.md` item `FIX-093`, open until pre/post UI trace and focused checks pass.
- **Git workflow**: dedicated branch `FIX-093-quick-setup-calendar-client-timezone` created before Bug Backlog/spec/tests/production-code changes; final commit required.
- **MVP/US market/out-of-scope check**: in-scope MVP scheduling correctness for US-based owners; no regulated-market behavior change.

## Current defect

- **Observable behavior**: Quick Setup creates calendars through the default calendar create model. In docker this model uses server local timezone `Etc/UTC`, so availability is presented as `09:00-17:00 UTC` even when the Portal owner is in `America/Los_Angeles`.
- **Expected behaviour**: calendars created by Quick Setup use the browser timezone of the Portal user creating the template, for example `America/Los_Angeles`.
- **Reproducibility**: always when the Portal server local timezone differs from the creator's browser timezone and Quick Setup creates a calendar.
- **Influence on the user/business**: appointment availability can be shifted by timezone, making valid local requests appear outside business hours.
- **Probable area of failure**: `Portal/wwwroot/js/quick-setup.js`, `QuickSetupConversation`, `QuickSetupController`, `QuickSetupArtifactFinalizer`.
- **Pre-fix UI evidence**: add and run `Portal.UiTests/FIX-093-quick-setup-calendar-client-timezone.cs` with `FullyQualifiedName~FIX_093_quick_setup_calendar_client_timezone`; expected failing assertion: created calendar `TimeZoneId` is `Etc/UTC` instead of `America/Los_Angeles`.

## UI, navigation and coordination

- **Pages affected**: `Quick Setup`.
- **Shapes affected**: existing Quick Setup chat composer and POST flow.
- **Affected tables/lists**: no visible table/list changes.
- **Changes to sidebar/topbar/breadcrumbs/profile/search**: Nope.
- **UI alternatives that require harmonization**: Nope.
- **Selected and agreed decision**: silently send browser timezone with Quick Setup POST requests; no new visible controls.
- **UILib reference examples**: `UILib/chat_view.html`; existing Quick Setup chat-like layout remains unchanged.
- **Component style**: existing Razor, Bootstrap/INSPINIA and scoped Quick Setup JS are reused.
- **Portal UI Conventions**: no tabs/modal/notification changes; existing CSRF and notification patterns remain.

## User scenarios and verification

### Calendar uses creator timezone (Priority: P1)

Portal owner selects or creates an event-capable Quick Setup template. When the wizard creates a calendar, that calendar uses the owner's browser timezone.

**Why is this a priority?**: fixes the user-visible scheduling error from shifted UTC business hours.

**Independent verification**: run Quick Setup in a Playwright browser context with `TimezoneId=America/Los_Angeles`, create a calendar-backed template, then assert the created `Calendar.TimeZoneId`.

**Acceptance scenarios**:

1. **Dano.** Portal user's browser timezone is `America/Los_Angeles` and selected System Template declares `calendar_required=true`, ** when** the user confirms Quick Setup artifacts, **then** the created Calendar stores `TimeZoneId=America/Los_Angeles`.
2. **Dano.** Quick Setup creates a calendar, then the existing calendar creates default is used and setup still completes.

### Border cases

- Client timezone is not provided because an older browser or script failure prevents `Intl` lookup.
- Client timezone is invalid or too long.
- User opens Quick Setup, abandons it, then opens it again; timezone is captured for the new conversation only.
- Non-calendar Quick Setup flows should not create or store a calendar.

## Requirements

### Functional requirements

- **FR-001**: Quick Setup POST requests MUST include the Portal browser timezone when available.
- **FR-002**: Quick Setup conversation persistence MUST store a validated client timezone for later finalization.
- **FR-003**: Quick Setup calendar finalization MUST set the created Calendar `TimeZoneId` from the stored client timezone when valid.
- **FR-004**: Missing or invalid client timezone MUST fall back to the existing calendar create default without blocking setup.
- **FR-005**: Manual calendar creation/editing and existing calendars MUST remain unchanged.

### Authorization and security

- **AUTH-001**: no new roles/policies; `/QuickSetup` remains `[Authorize]`.
- **AUTH-002**: existing CSRF-protected Quick Setup POST flow remains required.
- **AUTH-003**: no Identity user/role mutation beyond existing test seeding.

### Data and models

- **Substances**: existing `QuickSetupConversation`, `QuickSetupConversationMessage`, `ChatTemplate`, `Calendar`, `ChatLink`.
- **Changes to ApplicationDbContext/EF Core models**: add nullable `QuickSetupConversation.ClientTimeZoneId` with max length 100.
- **Source of business data**: MS SQL through EF Core.
- **Business settings/tariffs/limits**: no new settings or tariff limits.
- **File configuration**: no new env variables.

### Database and Database Project

- **Affected Database Project Objects**: `dbo.QuickSetupConversations` add nullable `[ClientTimeZoneId] NVARCHAR(100) NULL`.
- **SQL security bindings**: SQL users/logins/server principals/role memberships remain environment-specific and are not included.
- **Expected schema diff**: additive nullable column only.
- **Transfer/backfill/cleanup of data**: no backfill required; old conversations remain null.
- **Risks of deleting/changing existing data**: Nope.
- **Remote target database for sync**: NEEDS OWNER ACTION/approval before applying to remote DB.
- **Checking plan after schema sync**: verify `COL_LENGTH('dbo.QuickSetupConversations','ClientTimeZoneId') IS NOT NULL` and run the Quick Setup calendar UI flow.

## Observations and errors

- **Logated events**: existing Quick Setup start/finalization logs remain; optional timezone application is logged without user PII or secrets.
- **Runtime service debug panel**: not used.
- **User errors**: no new user-facing errors for timezone capture failure.
- **Developer/operational errors**: invalid timezone is ignored/falls back and may be diagnosed through server logs.

## Criteria for success

### Measurable results

- **SC-001**: focused UI test creates a Quick Setup calendar with `America/Los_Angeles` from the browser context.
- **SC-002**: focused backend finalizer test verifies stored conversation timezone is applied to calendar creation.
- **SC-003**: missing/invalid timezone does not break Quick Setup artifact creation.

## Verification plan

- **Minimum local inspection**: `dotnet build Portal/Portal.csproj --no-restore`; because Database project changes, also run Visual Studio MSBuild with SSDT if available.
- **Backend checks**: `dotnet test Portal.Tests/Portal.Tests.csproj --no-restore --filter "FullyQualifiedName~QuickSetup"`.
- **UI checks**: `Portal.UiTests/FIX-093-quick-setup-calendar-client-timezone.cs`, using `UiBrowserLauncher` and a Playwright browser context timezone.
- **Pre-fix UI Verification for Bugfix**: run the new FIX-093 UI test before production-code changes; record the failing result in `quickstart.md`.
- **Post-fix UI Verification for Bugfix**: run the same FIX-093 UI test after implementation; record pass in `quickstart.md`.
- **Git branch/commit for bugfix**: final commit on `FIX-093-quick-setup-calendar-client-timezone`.
- **Launching UI tests**: check `GET http://localhost:64921/Chats`; if needed run `docker compose -f Util/docker-compose.yml up --build -d`, then `dotnet test Portal.UiTests/Portal.UiTests.csproj --settings Portal.UiTests/portal-ui.local.runsettings --filter FullyQualifiedName~FIX_093_quick_setup_calendar_client_timezone`; stop compose if started only for tests.
- **Testing `.env.example`**: not applicable.
- **Database checks**: verify EF model and Database table agree; SSDT build if available; no environment-specific SQL security objects.
- **Feature Backlog closeout**: not applicable.

## Assumptions

- Portal user's browser timezone is the intended business timezone for Quick Setup-created calendars.
- IANA timezone ids from browsers are acceptable for the existing calendar runtime.
- Existing default calendar business hours remain unchanged.
