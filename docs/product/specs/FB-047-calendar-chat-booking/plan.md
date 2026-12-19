# Implementation plan: FB-047 Calendars and appointment via AI chat

** Branch**: `FB-047-calendar-chat-booking` | **Date**: 2026-06-15 | ** Specification**: [spec.md](./spec.md)
**Input data**: specification from `specs/FB-047-calendar-chat-booking/spec.md`

## Summary

Ficha adds owner-oriented calendars to Portal, linking one active calendar to Chat Template, andRuntime-record of the reception during the AI-dialogue. Approach: store calendar settings and events in MS SQL via `Database`project, implement owner-scoped accessibility/booking services in Portal, expand existing Chat TemplatesEditor tab Calendars and transmit models only limited context availability of the selected active calendar.Adding an event is performed by server logic after checking the calendar rules, slot capacity and, if enabled,confirmation of the appointment summary by the user.

## Technical context

**Language/version**: C#/.NET 8, Razor Views, local JavaScript with no new frontend pipeline
**Basic dependencies**: ASP.NET Core MVC, Razor Views, EF Core, Identity, Serilog, Bootstrap/INSPINIA, Font Awesome, LiteLLM chat orchestration, Playwright/xUnit
**Warehouse**: MS SQL via EF Core for business data and business settings; scheme managed by `Database` project, then synchronized with remote target database via schema compare/sync; non-EF migrations
**Testing**: `dotnet build Portal.sln`; `dotnet test Portal.Tests/Portal.Tests.csproj --filter FB047`; `dotnet test Portal.UiTests/Portal.UiTests.csproj --settings Portal.UiTests/portal-ui.local.runsettings --filter FB047`
**Target platform**: ASP.NET Core web application, Portal + ChatWebApp with common MS SQL database
**Type of project**: ASP.NET Core MVC modular monolith
**Productivity objectives**: do not submit a full calendar to the LLM; owner-scoped queries only on the selected calendarand the booking horizon; checking the slot capacity for one short transactional section; indexes by owner,calendar, status and time of the event
**Limitations**: save route `{controller=Home}/{action=Main}/{id?}`, layout/sidebar/topbar, Identity flow, Database-project schema workflow; do not addExternal calendar provider, new UI framework, microservice or EF migrations; one calendar per chat template
**Scale/volume**: new calendar models, SQL tables, `ApplicationDbContext`, `CalendarsController`, Razor views, accessibility/booking services, Chat Templates tab -> Edit Chat -> Calendars, chat extension prompt/context and Portal.Tests/Portal.UiTests tests

## Constitutional review

GATE: must pass to Phase 0 research. Repeat after Phase 1 design. *

- **Architecture of MVC/Razor**: PASS. The implementation remains in Portal MVC/Razor with services in `Portal/Services`, without SPA or separate service.
- **BRD Product.Name counted**: PASS. Ficha extends BRD `docs/Product.Name-BRD.md` sections 4, 5.2, 5.4, 6.2 and 6.3: AI chat collects structured data, the owner configures chat template, the end client goes through AI dialogue.
- **Feature Backlog item selected**: PASS. Used by `docs/Feature-Backlog.md` item `FB-047`.
- **Feature Backlog Closeout Planned**: PASS. After successful implementation and validation, the `FB-047` string will be updated from `[ ]` to `[x]` until the final commit.
- **Bug Backlog item selected for bugfix**: Not APPLICABLE. This is a backlog feature, not `FIX-XXX`.
- **Spec/branch naming complies with FB/FIX rule n**: PASS. Current branch `FB-047-calendar-chat-booking`, spec path `specs/FB-047-calendar-chat-booking`.
- **Dedicated git branch created for bugfix**: NOT APPLICABLE.
- **Final commit for bugfix scheduled**: NOT APPLICABLE.
- **MVP/US market/out-of-scope checked**: PASS. No external calendar integrations; timezone-aware local record is suitable for US SMB appointment flows; post-MVP integrations with Google/Outlook remain out-of-scope.
- **UI/navigation agreed to plan**: PASS. Spec spec spec specifies 'Calendars -> Calendar List', detail view with tabs View/Settings/Add Event and tab Calendars in Chat Templates -> Edit Chat.
- **Visual style of INSPINIA/Bootstrap/Font Awesome saved**: PASS. Existing `ibox`, `nav nav-tabs`, `form-group`, `form-control`, `table table-striped`, Font Awesome icons are used.
- **Portal UI Conventions Complied with**: PASS. The plan uses tabs, confirmation dialog for cancel/archive/destructive operations, notification stack via `TempData` status/warning/error messages.
- **UILib examples reviewed for UI/navigation**: PASS. `UILib/calendar.html` for Striped table/calendar visual reference, `UILib/tabs.html` for tabs, `UILib/form_basic.html` for setting forms, `UILib/table_basic.html` for list.
- **UI tests for UI changes scheduled**: PASS. Add `Portal.UiTests/FB-047-calendar-chat-booking.cs`; readiness check `GET http://localhost:64921/Chats`; launch via `docker compose -f Util/docker-compose.yml up --build -d` if necessary.
- **Pre-fix UI reproduction for bugfix executed/planned**: NOT APPLICABLE.
- **Post-fix UI regression scheduled for bugfix**: NOT APPLICABLE.
- **Playwright browser-launch contract saved**: PASS. UI tests should use `Portal.UiTests/UiBrowserLauncher.cs`, without direct `playwright.Chromium.LaunchAsync(...)`.
- **No accidental complication/distributed components**: PASS. There are no microservices, queues, an external calendar or a new frontend pipeline.
- **Security/config/data Rules Complied with**: PASS. All calendar queries owner-scoped; Portal POST actions with CSRF; ChatWebApp does not accept arbitrary calendar id; logging without notes/transcript/PII.
- **`.env.example` Updated for New Connections/Integrations**: Not APPLICABLE. There are no new env vars or external integrations.
- **Database Project: Source of Truth for Schema**: PASS. New tables are added to `Database/dbo/Tables` and `Database.sqlproj`.
- **Business settings/tariffs are stored in the database**: PASS. Calendar settings and chat-template calendar assignment are stored in MS SQL.
- **Schema sync with remote target database planned**: PASS. Quickstart includes schema compare/sync validation following changes to `Database`.
- **EF Core Models and Database Project aligned**: PASS. `ApplicationDbContext` mappings must conform to SQL table definitions, constraints and indexes.
- **Logging and error handling planned**: PASS. Logs fix secure identifiers/reasons; user errors are shown through notifications; appointment notes/transcript is not logged.
- **Runtime service debug panel applied correctly**: Not APPLICABLE. The feature does not require the extension of the debug panel; only sanitized runtime messages are used for diagnosis without changing the Database.
- **Tests/tests added or scheduled**: PASS. schema/service/controller/chat orchestration/UI tests are planned.
- **Documentation and specifications in Russian**: PASS. Spec Kit artifacts are conducted in Russian.

## Structure of the project

### Documentation of this feature

```text
specs/FB-047-calendar-chat-booking/
├── spec.md
├── plan.md
├── research.md
├── data-model.md
├── quickstart.md
├── contracts/
│   ├── calendar-ui.md
│   └── chat-booking-runtime.md
└── tasks.md
```

### Source code from the repository root

```text
Portal/
├── Controllers/
│   ├── CalendarsController.cs
│   └── ChatsController.cs
├── Data/
│   └── ApplicationDbContext.cs
├── Models/
│   ├── Calendars/
│   │   ├── CalendarModels.cs
│   │   └── CalendarViewModels.cs
│   └── Chats/
│       ├── ChatTemplateModels.cs
│       └── ChatTemplateViewModels.cs
├── Services/
│   ├── Calendars/
│   │   ├── CalendarAvailabilityService.cs
│   │   ├── CalendarBookingService.cs
│   │   ├── CalendarContextBuilder.cs
│   │   └── CalendarSettingsService.cs
│   └── ChatAi/
│       ├── ChatOrchestrationService.cs
│       └── ChatPromptBuilder.cs
├── Views/
│   ├── Calendars/
│   │   ├── Index.cshtml
│   │   ├── Create.cshtml
│   │   ├── Details.cshtml
│   │   ├── _CalendarViewTab.cshtml
│   │   ├── _CalendarSettingsTab.cshtml
│   │   └── _AddEventTab.cshtml
│   ├── Chats/
│   │   ├── _EditorTabs.cshtml
│   │   ├── _EditorScripts.cshtml
│   │   └── _CalendarsTab.cshtml
│   └── Shared/
│       └── _Navigation.cshtml
└── Program.cs

Database/
├── Database.sqlproj
└── dbo/Tables/
    ├── Calendars.sql
    ├── CalendarExcludedDates.sql
    ├── CalendarEvents.sql
    └── ChatTemplateCalendarSettings.sql

Portal.Tests/
├── Calendars/
│   ├── FB047_CalendarAvailabilityTests.cs
│   ├── FB047_CalendarBookingTests.cs
│   ├── FB047_CalendarSchemaTests.cs
│   └── FB047_CalendarsControllerTests.cs
└── ChatAi/
    ├── FB047_ChatCalendarContextTests.cs
    └── FB047_ChatAppointmentBookingTests.cs

Portal.UiTests/
└── FB-047-calendar-chat-booking.cs
```

**Decision on structure**: Calendar management is allocated to its own models/services/views/controller because it is a separate itemon the left menu. Calendar binding to chat template is built into the existing `ChatsController` and partial-based editor. Runtimebooking connects to existing `ChatOrchestrationService`, `ChatPromptBuilder`, and structured data state to keep current AI-flow and non-available.Introduce a new chat endpoint.

## Phase 0: Research

Decisions and justifications are recorded in [research.md] (./research.md).

- Solve calendar storage scheme and link to Chat Templates.
- Solve the algorithm for slot availability, capacity and booking horizon.
- Solve UI-implementation of the calendar form by `UILib/calendar.html` without a new pipeline.
- Solve calendar context and server-side booking in AI orchestration.
- Solve privacy/logging boundaries for appointment notes.

## Phase 1: Design

*Data model**: designed by `Calendar`, `CalendarExcludedDate`, `CalendarEvent`, `ChatTemplateCalendarSetting`, enum/status types, view models for list/detail/settings/manual add/edit/cancel and runtime DTOs for availability/booking.

**Contracts**: UI/controller contracts are described in [contracts/calendar-ui.md](Z./contracts/calendar-ui.md) and runtime chat booking contract in [contracts/chat-booking-runtime.md](./contracts/chat-booking-runtime.md).

**Quick start/checkout**: [quickstart.md](Z./quickstart.md) describes build, Portal.Tests, UI readiness, compose fallback, Playwright tests via `UiBrowserLauncher`, schema compare/sync checks, no `.env.example`Z changes, and manual smoke path.

**Backlog closeout**: after implementing and passing the checks, update only the `FB-047` string to `docs/Feature-Backlog.md` with `[ ]` on`[x]` until final commit. If the implementation is blocked, leave `[ ]` and describe the blocker in the final report.

**Agent context**: `AGENTS.md` is updated between `<!-- SPECKIT START -->` and `<!-- SPECKIT END -->` to the `specs/FB-047-calendar-chat-booking/plan.md` plan.

### Revising the Constitution after Phase 1

- Architecture MVC/Razor: PASS, the design remains in the existing Portal/ChatWebApp boundaries.
- Database source of truth: PASS, all new SQL objects are listed for `Database`.
- UI conventions/UILib: PASS, selected references are specific and do not require a new framework.
- Security/data: PASS, owner scoping, CSRF, no arbitrary calendar id, no PII logs are included in contracts.
- Tests: PASS, coating divided into schema/service/controller/chat/UI.
- Difficulty: PASS, no violation of the Constitution.

## Tracking complexity

There are no violations of the Constitution.

| Violation | Why? | Why a simpler option was rejected |
|-----------|--------------|----------------------------------------|
| N/A | N/A | N/A |
