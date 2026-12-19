# Implementation plan: Local display timestamps and timezone-safe booking

** Branch**: `FB-064-client-timezone-timestamps` | **Date**: 2026-07-08 | ** Specification**: [spec.md](./spec.md)
**Input data**: specification from `specs/FB-064-client-timezone-timestamps/spec.md`

**Note**: This plan was created by the `/speckit.plan` team.

## Summary

Feecha translates user-facing timestamps from UTC-only display to local browser time, saving persistentlytimestamps are like UTC instants. The implementation should add a single client-side local time renderer for Portal and ChatWebApp.request-scoped browser timezone context for date filters/export/appointment interpretation, server-side UTC normalization for `DateTimeKind.Unspecified`local export columns, and timezone-safe appointment flow, where `business/calendar time` is primary and visitor/browser time is shownOnly if it's different.

## Technical context

**Language/version**: C#/.NET 8; JavaScript without a new frontend build pipeline
**Basic dependencies**: ASP.NET Core MVC, Razor Views, EF Core 8, Identity, Serilog, SignalR, Bootstrap/INSPINIA, Font Awesome,ClosedXML, PDFsharp-MigraDoc, Microsoft.Playwright. No new runtime NuGet dependencies planned; timezone resolutionIt runs through.NET `TimeZoneInfo` and browser `Intl.DateTimeFormat`.
**Warehouse**: MS SQL via EF Core for business data; persistent timestamps remain in existing ZZXPH0ZZ/calendar localfields. Schema changes are not planned; the `Database` project remains the source of truth for the schema and should not be changed for this schema.feature.
**Testing**: xUnit in `Portal.Tests`; Playwright/xUnit in `Portal.UiTests` via `Portal.UiTests/UiBrowserLauncher.cs`; app-only build through `dotnet build Portal/Portal.csproj --no-restore` and `dotnet build ChatWebApp/ChatWebApp.csproj --no-restore`.
**Target platform**: ASP.NET Core web applications Portal and ChatWebApp, locally and in Docker/Windows/Linux runtime.
**Type of project**: ASP.NET Core MVC modular monolith with a separate coordinated `ChatWebApp` project.
**Productivity objectives**: local timestamp rendering should be O(n) by the number of rendered `<time>` elementsfilter/export queries must remain sargable over existing UTC columns; SignalR append formatting must notDemand full page rerender.
**Limitations**: Save route `{controller=Home}/{action=Main}/{id?}`, layout/sidebar/topbar, Identity flow, Database-project schema workflow, existing webhook UTC contract, no persisted browser timezone, no new frontend framework/build pipeline.
**Scale/volume**: cross-cutting UI/data contract across Portal timestamp tables/details/settings/debug panel, Dashboard/Sessions/Dialog Export filters, Dialog Export package writers, Portal and ChatWebApp realtime payloads, ChatWebApp transcript/realtime, calendar appointment confirmation and server actions, plus focused backend/UI regression tests.

## Constitutional review

*GATE: pre-design check passed. Phase 1 design is also passed. *

- **Architecture of MVC/Razor**: PASS. The solution remains in the existing controllers/services/Razor/static JS without new services or frontend pipeline.
- **BRD Product.Name counted**: PASS. Spec refers to BRD 3.2, 4, 5.4, 5.5, 5.6, 5.9, 6.3, 6.4, 6.5.
- **Feature Backlog item selected**: PASS. `docs/Feature-Backlog.md` item `ZFB-064: Local display timestamps and timezone-safe booking`.
- **Feature Backlog Closeout Planned**: PASS. After successful implementation and validation, exactly `FB-064` should be upgraded from `[ ]` to `[x]` to the final commit; with blocker item, it remains open.
- **Bug Backlog item selected for bugfix**: Not APPLICABLE. This is a backlog feature, not `FIX-XXX`.
- **Spec/branch naming complies with FB/FIX rule n**: PASS. Spec directory and branch: `FB-064-client-timezone-timestamps`.
- **Dedicated git branch created for bugfix**: NOT APPLICABLE.
- **Final commit for bugfix scheduled**: NOT APPLICABLE.
- **MVP/US market/out-of-scope checked**: PASS. Multi-timezone US UX is included in the MVP foundation; HIPAA, Google Calendar, external calendar sync and webhook local timestamps excluded.
- **UI/navigation agreed to plan**: PASS. Spec captures browser timezone, suffix/offset, local date filters, export local columns, UTC-only webhooks, business/visitor appointment display rules; no new navigation entries.
- **Visual style of INSPINIA/Bootstrap/Font Awesome saved**: PASS. Changes to existing tables/forms/time labels/notifications.
- **Portal UI Conventions Complied with**: PASS. No new tabs/modal navigation; recoverable timezone errors use `window.Portal.notify`/notification stack if user-visible.
- **UILib examples reviewed for UI/navigation**: PASS. Reviewed `UILib/table_basic.html`, `UILib/form_basic.html`, `UILib/calendar.html`, `UILib/notifications.html`.
- **UI tests for UI changes scheduled**: PASS. Add `Portal.UiTests/FB-064-client-timezone-timestamps.cs`; cover Portal Sessions list/detail including Debug Panel timestamps when available, Chat Templates/event notification timestamp views, Dashboard/Dialog Export date filters, export form context, ChatWebApp transcript/realtime, appointment confirmation with different and same business/visitor timezone. Readiness check: `GET http://localhost:64921/Chats`; run via `docker compose -f Util/docker-compose.yml up --build -d` when needed.
- **Pre-fix UI reproduction for bugfix executed/planned**: NOT APPLICABLE.
- **Post-fix UI regression scheduled for bugfix**: NOT APPLICABLE.
- **Playwright browser-launch contract saved**: PASS. Feature-specific UI tests must use `Portal.UiTests/UiBrowserLauncher.cs`, no direct `playwright.Chromium.LaunchAsync(...)`.
- **No accidental complication/distributed components**: PASS. No microservices, queues, external workflow, or DB-backed timezone profile.
- **Security/config/data Rules Complied with**: PASS. Browser timezone and UTC bounds are untrusted request inputs; server validates and recomputes authoritative UTC ranges. No secrets/config added.
- **`.env.example` Updated for New Connections/Integrations**: NOT APPLICABLE. No new external integration or bootstrap variable.
- **Database Project: Source of Truth for Schema**: PASS. No schema change expected.
- **Database project does not include environment-specific SQL security bindings**: PASS. No SQL users/logins/role memberships added.
- **SSDT/MSBuild check selected correctly**: PASS. App-only builds use `dotnet build` for Portal/ChatWebApp; if implementation unexpectedly touches Database/full solution, use Visual Studio MSBuild with SSDT.
- **Business settings/tariffs are stored in the database**: NOT APPLICABLE. No new business setting.
- **Schema sync with remote target database planned**: NOT APPLICABLE. No schema diff expected.
- **EF Core Models and Database Project aligned**: PASS. Existing EF/DB timestamp fields remain; runtime/view models only unless implementation discovers a schema need and updates plan/spec.
- **Logging and error handling planned**: PASS. Invalid timezone, malformed UTC range, fallback, DST invalid/ambiguous and appointment conversion events are logged via Serilog without raw PII.
- **Runtime service debug panel applied correctly**: NOT APPLICABLE. No extended debug panel messages are required; existing Debug Panel timestamp rendering remains in UI display scope and follows the local display contract.
- **Tests/tests added or scheduled**: PASS. Backend and Playwright tests are planned in Phase 1/quickstart.
- **Documentation and specifications in Russian**: PASS. Spec Kit docs are in Russian with English technical identifiers.

## Structure of the project

### Documentation of this feature

```text
specs/FB-064-client-timezone-timestamps/
├── spec.md
├── plan.md
├── research.md
├── data-model.md
├── quickstart.md
├── contracts/
│   ├── appointment-timezone-contract.md
│   ├── client-timezone-ui-contract.md
│   ├── export-package-contract.md
│   └── server-time-context-contract.md
└── tasks.md
```

### Source code from the repository root

```text
Portal/
├── Controllers/
│   ├── ChatSessionsController.cs
│   ├── DialogExportController.cs
│   ├── HomeController.cs
│   └── CalendarsController.cs
├── Models/
│   ├── ChatSessions/
│   ├── Dashboard/
│   ├── DialogExport/
│   └── Calendars/
├── Services/
│   ├── Time/                    # planned small helpers for UTC normalization/timezone context/formatting
│   ├── ChatSessions/
│   ├── Dashboard/
│   ├── DialogExport/
│   └── Calendars/
├── Views/
│   ├── ChatSessions/
│   ├── DialogExport/
│   ├── Calendars/
│   ├── Chats/
│   └── Home/Main.cshtml
└── wwwroot/js/
    ├── portal-local-time.js      # planned shared Portal local time renderer
    └── chat-session-realtime.js

ChatWebApp/
├── Pages/Link.cshtml
├── Services/
└── wwwroot/js/
    ├── chat-client-local-time.js # planned ChatWebApp renderer using same contract
    └── chat-client-session-realtime.js

Portal.Tests/
├── Time/
├── DialogExport/
├── Calendars/
└── Dashboard/

Portal.UiTests/
└── FB-064-client-timezone-timestamps.cs

Database/                         # expected unchanged
```

**Decision on structure**: Add small reusable time helpers to `Portal/Services/Time` (or existing service namespace if)implementation finds a closer pattern), app-local JS renderers in Portal/ChatWebApp web roots, and update existing Razor/views/services inplace. Do not introduce a shared frontend package or copy UI demo pages.

## Phase 0: Research

Research complete in [research.md](./research.md). All planning unknowns resolved:

- UTC storage/serialization remains canonical; UI receives explicit UTC instants with `Z`.
- Existing email/event notification placeholders whose names include `Utc` keep UTC semantics; local email formatting remains out of scope.
- Browser local display uses `Intl.DateTimeFormat` with short timezone name and numeric offset; server fallback uses UTC if browser timezone is unavailable.
- Server resolves browser timezone request-scoped through .NET `TimeZoneInfo`, including IANA/Windows mapping fallback where required.
- Local date filters are converted to UTC ranges server-side from browser-local date and validated timezone context.
- Export local columns are generated server-side using the request-scoped browser timezone, alongside existing UTC columns.
- Appointment business rules remain in `Calendar.TimeZoneId`; visitor ambiguous phrases are interpreted in visitor browser timezone, then converted to business calendar time for availability/conflict checks.
- DST invalid/ambiguous local inputs are explicit validation/confirmation paths, not silent shifts.
- No Database schema migration and no `.env.example` change are required.

## Phase 1: Design

**Data model**: See [data-model.md](./data-model.md). Design uses existing persisted entities plus runtime/view models:
`UtcTimestamp`, `BrowserTimeContext`, `LocalDisplayTimestamp`, `LocalDateFilterRange`, `DialogExportLocalTimeContext`, `AppointmentTimeDisplay`, `CalendarSlotIdentity`.

**Contracts**:

- [client-timezone-ui-contract.md](./contracts/client-timezone-ui-contract.md): DOM/data attributes, JS renderer, realtime formatting, hidden browser timezone fields.
- [server-time-context-contract.md](./contracts/server-time-context-contract.md): request-scoped browser timezone validation, local date filter conversion, UTC normalization.
- [export-package-contract.md](./contracts/export-package-contract.md): UTC + local export columns/properties and fallback behavior.
- [appointment-timezone-contract.md](./contracts/appointment-timezone-contract.md): business vs visitor timezone semantics, slot identity, server actions and confirmation display.

**Quick start/checkout**: See [quickstart.md](./quickstart.md). Minimum implementation verification:

- `dotnet build Portal/Portal.csproj --no-restore`
- `dotnet build ChatWebApp/ChatWebApp.csproj --no-restore`
- `dotnet test Portal.Tests/Portal.Tests.csproj --filter "FB064|TimeZone|DialogExport|Calendar|Dashboard"`
- UI readiness `GET http://localhost:64921/Chats`
- `dotnet test Portal.UiTests/Portal.UiTests.csproj --settings Portal.UiTests/portal-ui.local.runsettings --filter "FB064"`
- If Portal is not running, use `docker compose -f Util/docker-compose.yml up --build -d` and stop it after tests if it was started only for this run.
- Confirm `Database/` and `Database.sqlproj` unchanged; if changed, stop and update spec/plan for SSDT/MSBuild/schema sync.

**Backlog closeout**: After successful implementation and checks, update exactly `FB-064` in `docs/Feature-Backlog.md` from `[ ]` to `[x]` before final feature commit. If any blocker remains, leave item open and record blocker/residual risk in final report.

**Agent context**: `AGENTS.md` is updated between `<!-- SPECKIT START -->` and `<!-- SPECKIT END -->` to point at this plan.

## Tracking complexity

| Violation | Why? | Why a simpler option was rejected |
|-----------|--------------|----------------------------------------|
| None | Not applicable | Not applicable |
