# Implementation plan: Public ICS link for Calendars

** Branch**: `FB-058-calendar-public-ics` | **Date**: 2026-06-26 | ** Specification**: [spec.md](./spec.md)  
**Input data**: specification from `/specs/FB-058-calendar-public-ics/spec.md`

## Summary

Add a `Calendars -> Calendar -> Settings` block to the existing `Public Link` screen, which allows the calendar owner to configure the URL-safe publicname, period of publication 30/60/90 days, flag `Include notes in ICS`, generate/revoke token and get read-only anonymous ICSfeed. Technical approach: new business entity `CalendarPublicLink` in MS SQL/Database project and EF Core, new calendar publishingservice for tokens/ICS, owner-only management actions in the existing Calendars context, separate anonymous endpoint`/calendars/{calendar_name}?token=...`, public base URL configuration via `Server__BaseUrl`.

## Technical context

**Language/version**: C# / .NET 8  
**Basic dependencies**: ASP.NET Core MVC, Razor Views, EF Core, Identity, Serilog, Bootstrap/INSPINIA, Font Awesome; no new NuGet dependencies are required.  
**Warehouse**: MS SQL via EF Core for business data and business settings; the scheme is managed by the `Database` project, then synchronized with the remote target database via schema ZZXPH1Z; not EF migrations.  
**Testing: `dotnet build Portal.sln --no-restore`; `dotnet test Portal.Tests/Portal.Tests.csproj --filter "FB058"|CalendarPublicLink|Ics"`; `dotnet test Portal.UiTests/Portal.UiTests.csproj --settings Portal.UiTests/portal-ui.local.runsettings --filter FB058" after readiness check "GET http://localhost:64921/Chats`.  
**Target platform**: ASP.NET Core web application.  
**Type of project**: ASP.NET Core MVC modular monolith.  
**Productivity objectives**: ICS feed must perform one indexed token/publication lookup and one bounded events query by calendar/period; the period is limited to 90 days, output read-only and idempotent.  
**Limitations**: Save route `{controller=Home}/{action=Main}/{id?}`, layout/sidebar/topbar, Identity flow, Database-project schema workflow; do not add Google Calendar API, CalDAV, two-way sync, reminders, new frontend framework or EF migrations.  
**Scale/volume**: one feature branch `FB-058`; changes in calendar models/services/views/controllers, Database table for publication, env examples, backend and Playwright UI tests.

## Constitutional review

GATE: passed to Phase 0 research. Repeated after Phase 1 design. *

- **Architecture of MVC/Razor**: PASS - feature remains in Portal MVC/Razor, uses existing Calendar controllers/views/services.
- **BRD Product.Name counted**: PASS - spec refers to `docs/Product.Name-BRD.md` sections 3.2, 4, 5.0, 5.4 and fixes that the Google Calendar API remains post-MVP/out-of-scope.
- **Feature Backlog item selected**: PASS - `docs/Feature-Backlog.md`, item `FB-058: Public ICS link for Calendars'.
- **Feature Backlog Closeout Planned**: PASS - after successful implementation and validation, update exactly item `FB-058` from `[ ]` to `[x]` to final commit.
- **Bug Backlog item selected for bugfix**: NOT APPLICABLE is a backlog feature, not a bugfix.
- **Spec/branch naming complies with FB/FIX rule n**: PASS - `specs/FB-058-calendar-public-ics`, branch `FB-058-calendar-public-ics`.
- **Dedicated git branch created for bugfix**: NOT APPLICABLE.
- **Final commit for bugfix scheduled**: NOT APPLICABLE.
- **MVP/US market/out-of-scope checked**: PASS script supports appointment workflow for US-market MVP, provider-specific sync/reminders/payments outside scope.
- **UI/navigation agreed to plan**: PASS - the owner specified the placement in `Calendars -> Calendar -> Settings`; spec fixes the block `Public Link` without a new tab / page.
- **Visual style of INSPINIA/Bootstrap/Font Awesome saved**: PASS is designed as a ZZXPH0ZZ/Bootstrap form inside existing settings tab, action buttons with Font Awesome.
- **Portal UI Conventions Complied with**: PASS - POST + antiforgery, notification stack, shared confirmation dialog for regenerate/disable, existing tabs are saved.
- **UILib examples reviewed for UI/navigation**: PASS - verified by `UILib/form_basic.html`, `UILib/buttons.html`, `UILib/tabs.html`, `UILib/tabs_panels.html`, `UILib/notifications.html`; spec fixes references.
- **UI tests for UI changes scheduled**: PASS - add `Portal.UiTests/FB-058-calendar-public-ics.cs`, readiness check `GET http://localhost:64921/Chats`, if necessary `docker compose -f Util/docker-compose.yml up --build -d`.
- **Pre-fix UI reproduction for bugfix executed/planned**: NOT APPLICABLE.
- **Post-fix UI regression scheduled for bugfix**: NOT APPLICABLE.
- **Playwright browser-launch contract saved**: PASS - feature-specific UI tests must use `Portal.UiTests/UiBrowserLauncher.cs`, without direct `playwright.Chromium.LaunchAsync(...)`.
- **No accidental complication/distributed components**: PASS - no microservices, queues, provider APIs; one additive endpoint in the current monolith.
- **Security/config/data Rules Complied with**: PASS - plaintext token not stored, ZZXPH0Z non-secret env config, owner-only management, anonymous access only by token.
- **`.env.example` Updated for New Connections/Integrations**: PASS - plans to add `Server__BaseUrl` to `Portal/.env.example` and `Util/.env.portal.example`.
- **Database Project: Source of Truth for Schema**: PASS - new table/indices/constraints are designed in `Database`, without EF migrations.
- **Business settings/tariffs are stored in the database**: PASS - per-calendar publication settings are stored in `dbo.CalendarPublicLinks`.
- **Schema sync with remote target database planned**: PASS - quickstart includes Database build/schema compare and check expected additive diff.
- **EF Core Models and Database Project aligned**: PASS - Add EF model/DbSet/configuration and the corresponding SQL object to `Database`.
- **Logging and error handling planned**: PASS - safe reason-code logging without token/full URL/event notes/PII; generic public rejection.
- **Runtime service debug panel applied correctly**: NOT APPLICABLE - Extended runtime debug panel is not used.
- **Tests/tests added or scheduled**: PASS - backend, UI, build, env, schema checks scheduled.
- **Documentation and specifications in Russian**: PASS - Spec Kit documents are kept in Russian, technical identifiers in English.

## Structure of the project

### Documentation of this feature

```text
specs/FB-058-calendar-public-ics/
├── spec.md
├── plan.md
├── research.md
├── data-model.md
├── quickstart.md
├── contracts/
│   ├── calendar-public-link-management.md
│   └── public-ics-feed.md
└── tasks.md
```

### Source code from the repository root

```text
Portal/
├── Controllers/
│   ├── CalendarsController.cs                 # owner management POST actions
│   └── CalendarPublicLinksController.cs        # anonymous ICS endpoint, route /calendars/{calendar_name}
├── Services/Calendars/
│   ├── CalendarSettingsService.cs              # details model hydration for Public Link block
│   ├── CalendarPublicLinkService.cs            # settings/token lifecycle + feed lookup
│   └── CalendarIcsSerializer.cs                # RFC5545-safe text output
├── Models/Calendars/
│   ├── CalendarModels.cs                       # CalendarPublicLink entity
│   └── CalendarViewModels.cs                   # Public Link view models
├── Views/Calendars/
│   └── _CalendarSettingsTab.cshtml             # new Public Link ibox
├── Data/
│   └── ApplicationDbContext.cs                 # DbSet/configuration
├── Program.cs                                  # service registration
└── .env.example                                # Server__BaseUrl

Database/
├── Database.sqlproj
└── dbo/Tables/CalendarPublicLinks.sql

Portal.Tests/
└── Calendars/
    └── FB058_CalendarPublicIcsTests.cs

Portal.UiTests/
└── FB-058-calendar-public-ics.cs

Util/
└── .env.portal.example                         # Server__BaseUrl for compose/local env
```

**Decision on structure**: Management stays in the current Calendars context because the UI is located inside the existing one.Settings tab and must inherit the owner's authorization. Anonymous read-only feed stands out as a separate controllerexplicit lowercase route `/calendars/{calendar_name}`, so as not to mix public endpoint with authenticated `Calendars/{id:guid}` actions and not to changedefault route.

## Phase 0: Research

- Token lifecycle/storage -> solved: full token is returned only in generate/regenerate response; in DB lookup/verifier + hash is stored, plaintext/full URL is not logged and does not fall into TempData.
- URL-safe public name uniqueness -> solved: active uniqueness by `(OwnerUserId, PublicNameNormalized)`, same slug allowed for different owners; endpoint validates both route slug and token-bound publication.
- ICS generation strategy -> solved: lightweight in-project serializer with RFC5545 escaping, UTC ZZXPH0ZZ/ZZXPH1ZZ, bound active event query; no new package dependency.
- UI placement/reference -> decided: third ZZXPH0Z block in existing Settings tab; references `UILib/form_basic.html`, `UILib/buttons.html`, `UILib/tabs.html`, `UILib/tabs_panels.html`, `UILib/notifications.html`.
- `Server__BaseUrl` configuration -> solved: non-secret bootstrap env value, normalize trailing slash, validate absolute HTTP/HTTPS before showing/copying link or generating token.
- Database/schema workflow -> decided: additive `dbo.CalendarPublicLinks` table in Database project; no EF migrations; schema compare/sync verification in quickstart.

**Output: [research.md] (./research.md) contains solutions, rationale and alternatives.

## Phase 1: Design

**Data model**: [data-model.md](Z./data-model.md) describes `CalendarPublicLink`, related EF/Core models, UI view model, validation rules, state transitions `NotConfigured -> ConfiguredWithoutToken -> Active -> Disabled -> Active` and token regeneration.

**Contracts**: 
- [contracts/public-ics-feed.md](./contracts/public-ics-feed.md) - anonymous read-only ICS endpoint `/calendars/{calendar_name}?token=...`, headers, status codes, ICS fields, security rules.
- [contracts/calendar-public-link-management.md](./contracts/calendar-public-link-management.md) - owner UI/backend contract for Save/Generate/Regenerate/Disable actions and one-time copyable URL behavior.

**Quick start/checkout**: [quickstart.md] (./quickstart.md) captures build, backend test filter, UI readiness/compose flow, Playwright command, env example checks, Database schema compare/sync checks and backlog closeout.

**Backlog closeout**: after successful implementation and validation, update only the `FB-058` string to `docs/Feature-Backlog.md` with `[ ]` on`[x]` until final commit. If the implementation is blocked, leave `[ ]` and describe the blocker/residual risk.

**Agent context**: `AGENTS.md` is updated between `<!-- SPECKIT START -->` and `<!-- SPECKIT END -->` on `specs/FB-058-calendar-public-ics/plan.md`. There is no standard script for agent context update in `.specify/scripts/powershell`, so the update is done manually on skill demand.

## Constitutional review after Phase 1

- **Architecture of MVC/Razor**: PASS design artifacts retain MVC/Razor and existing Portal layers.
- **UI/navigation/UILib**: The selected block in the Settings tab is confirmed by spec and documented references.
- **Security/config/data**: PASS - token plaintext not stored, `Server__BaseUrl` documented, business settings in SQL.
- **Database source of truth**: PASS - `Database` objects and EF model are both in scope; no EF migrations.
- **Tests/observability**: PASS - backend/UI/schema/env checks and safe logging are specified.
- **Violations of the constitution**: Nope.

## Tracking complexity

> There are no violations of the Constitution.

| Violation | Why? | Why a simpler option was rejected |
|-----------|--------------|----------------------------------------|
| N/A | N/A | N/A |
