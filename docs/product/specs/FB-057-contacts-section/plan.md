# Implementation plan: FB-057 Contacts

** Branch**: `FB-057-contacts-section` | **Date**: 2026-06-25 | ** Specification**: `specs/FB-057-contacts-section/spec.md`
**Input data**: specification from `specs/FB-057-contacts-section/spec.md`

## Summary

In Portal, the owner-scoped section `Contacts` is added immediately after `Chat Templates` in the sidebar. Runtime after every messageThe client incrementally extracts contact fields from the current session: full name, phone, email, address. Contact is being created.Only if you have a normalized phone or email, dedupe only runs on normalized phone/email inside the current phone.Each create/update links the contact to the original chat session. UI shows the contact table with the transition to`Chat Sessions` by contact filter and destructive `Delete`, which saves internal-only audit snapshot before removal`DeletedContacts`.

## Technical context

**Language/version**: C# / .NET 8
**Basic dependencies**: ASP.NET Core MVC, Razor Views, EF Core, Identity, Serilog, Bootstrap/INSPINIA, Font Awesome, existing LiteLLM-compatible runtime client where LLM-assisted contact extraction is needed
**Warehouse**: MS SQL via EF Core for contacts/runtime access; schema changes only through `Database` project and schema compare/sync; EF migrations are not used
**Testing**: `dotnet build Portal.sln --no-restore`; `dotnet test Portal.Tests/Portal.Tests.csproj --filter "FB057"|Contact"`; after readiness `GET http://localhost:64921/Chats`, `dotnet test Portal.UiTests/Portal.UiTests.csproj --settings Portal.UiTests/portal-ui.local.runsettings --filter FB057`
**Target platform**: ASP.NET Core web application
**Type of project**: ASP.NET Core MVC modular monolith
**Productivity objectives**: contact extraction runs after client messages without blocking user-visible chat completion; Contacts list and Chat Sessions contact filter return first page within normal Portal list behavior for accounts with up to 10,000 contacts and 100,000 contact-session links
**Limitations**: preserve default route `{controller=Home}/{action=Main}/{id?}`, shared layout/sidebar/topbar, Identity owner boundaries, existing Chat Sessions route, Database-project schema workflow, no new frontend framework/pipeline, no `DeletedContacts` owner-facing UI/export/restore, no backfill of historical sessions
**Scale/volume**: Portal MVC Contacts controller/views/view models, contact services, Chat Sessions filter extension, ChatOrchestrationService contact-extraction side effect, EF models/ApplicationDbContext mapping, Database SQL tables/indexes, Portal.Tests, Portal.UiTests feature file, Spec Kit artifacts; no ChatWebApp UI change, no campaign/contact import, no external CRM integration

## Constitutional review

GATE: passed to Phase 0 research. Repeated after Phase 1 design; no new violations found *

- **Architecture of MVC/Razor**: PASS - feature stays inside existing Portal MVC/Razor and runtime service layers.
- **BRD Product.Name counted**: PASS - supports `docs/Product.Name-BRD.md` sections 1, 4, 5.2.3, 5.4, `US-011` and `US-018`.
- **Feature Backlog item selected**: PASS - `docs/Feature-Backlog.md`, item `FB-057: Contacts`.
- **Feature Backlog Closeout Planned**: PASS - after successful implementation and verification, update only `FB-057` from `[ ]` to `[x]` before final commit; if blocked, leave open and record blocker.
- **Bug Backlog item selected for bugfix**: NOT APPLICABLE - backlog feature, not bugfix.
- **Spec/branch naming complies with FB/FIX rule n**: PASS - branch and spec directory are `FB-057-contacts-section`.
- **Dedicated git branch created for bugfix**: NOT APPLICABLE.
- **Final commit for bugfix scheduled**: NOT APPLICABLE.
- **MVP/US market/out-of-scope checked**: PASS - owner-facing contact capture fits US MVP intake use cases; campaigns, CRM, imports, global contacts and historical backfill stay out of scope.
- **UI/navigation agreed to plan**: PASS - spec fixes separate `Contacts` sidebar item after `Chat Templates`, table columns, Sessions redirect/filter, Delete confirmation and no `DeletedContacts` UI.
- **Visual style of INSPINIA/Bootstrap/Font Awesome saved**: PASS - use `_Layout`, `_Navigation`, `ibox`, Bootstrap tables/forms/buttons and Font Awesome icons.
- **Portal UI Conventions Complied with**: PASS - Delete uses shared confirmation dialog and antiforgery POST; operation results use shared notification stack; tabs not applicable.
- **UILib examples reviewed for UI/navigation**: PASS - `UILib/table_data_tables.html`, `UILib/contacts.html`, `UILib/contacts_2.html`, `UILib/sweetalert.html`, `UILib/notifications.html`, `UILib/toast_notifications.html`.
- **UI tests for UI changes scheduled**: PASS - add `Portal.UiTests/FB-057-contacts-section.cs`; readiness check `GET http://localhost:64921/Chats`; compose fallback through `docker compose -f Util/docker-compose.yml up --build -d`.
- **Pre-fix UI reproduction for bugfix executed/planned**: NOT APPLICABLE.
- **Post-fix UI regression scheduled for bugfix**: NOT APPLICABLE.
- **Playwright browser-launch contract saved**: PASS - feature UI tests must use `Portal.UiTests/UiBrowserLauncher.cs` and no direct `playwright.Chromium.LaunchAsync(...)`.
- **No accidental complication/distributed components**: PASS - no new microservice, queue, workflow engine, frontend package or external CRM.
- **Security/config/data Rules Complied with**: PASS - all reads/writes are owner-scoped; PII logs are sanitized; `DeletedContacts` is internal audit only.
- **`.env.example` Updated for New Connections/Integrations**: NOT APPLICABLE - no new external connection, secret or bootstrap variable.
- **Database Project: Source of Truth for Schema**: PASS - new tables/indexes are planned under `Database/dbo/Tables` and `Database.sqlproj`; EF migrations are forbidden.
- **Business settings/tariffs are stored in the database**: NOT APPLICABLE - no new business-managed setting/tariff/limit.
- **Schema sync with remote target database planned**: PASS - quickstart includes Database build/schema compare/sync validation and post-sync data checks.
- **EF Core Models and Database Project aligned**: PASS - plan updates EF models/ApplicationDbContext and matching Database objects together.
- **Logging and error handling planned**: PASS - safe Serilog events for extraction, dedupe, merge, delete audit and owner-validation failures.
- **Runtime service debug panel applied correctly**: NOT APPLICABLE - no runtime service debug panel messages; contact PII must not be shown there.
- **Tests/tests added or scheduled**: PASS - backend, UI and Database checks are planned.
- **Documentation and specifications in Russian**: PASS - Spec Kit artifacts are in Russian with English technical identifiers.

## Structure of the project

### Documentation of this feature

```text
specs/FB-057-contacts-section/
├── spec.md
├── plan.md
├── research.md
├── data-model.md
├── quickstart.md
├── contracts/
│   └── contacts-portal-contract.md
└── tasks.md
```

### Source code from the repository root

```text
Portal/
├── Controllers/
│   ├── ContactsController.cs
│   └── ChatSessionsController.cs                  # accepts ContactId filter through existing Index route
├── Data/
│   └── ApplicationDbContext.cs                     # contact DbSets and model mappings
├── Models/
│   ├── Contacts/
│   │   ├── ContactModels.cs
│   │   └── ContactViewModels.cs
│   └── ChatSessions/
│       └── ChatSessionDashboardViewModels.cs       # ContactId filter + active filter label
├── Services/
│   ├── Contacts/
│   │   ├── ContactExtractionService.cs
│   │   ├── ContactMergeService.cs
│   │   ├── ContactQueryService.cs
│   │   ├── ContactDeletionService.cs
│   │   └── ContactNormalizers.cs
│   ├── ChatAi/
│   │   └── ChatOrchestrationService.cs             # invokes contact extraction after accepted client message
│   └── ChatSessions/
│       └── ChatSessionDashboardQueryService.cs     # joins ContactSessions for ContactId filter
└── Views/
    ├── Contacts/
    │   └── Index.cshtml
    ├── ChatSessions/
    │   └── Index.cshtml                            # visible contact filter summary/clear path
    └── Shared/
        └── _Navigation.cshtml                      # Contacts after Chat Templates

Database/
├── Database.sqlproj
└── dbo/Tables/
    ├── Contacts.sql
    ├── ContactValues.sql
    ├── ContactSessions.sql
    └── DeletedContacts.sql

Portal.Tests/
├── Contacts/
│   ├── FB057_ContactExtractionTests.cs
│   ├── FB057_ContactMergeTests.cs
│   ├── FB057_ContactDeletionAuditTests.cs
│   └── FB057_ContactsControllerTests.cs
└── ChatSessions/
    └── FB057_ChatSessionContactFilterTests.cs

Portal.UiTests/
└── FB-057-contacts-section.cs
```

**Decision on structure**: Contacts gets its own controller/service/model namespace because it's a new business aggregate.Runtime integration remains small side-effect in existing `ChatOrchestrationService` after accepted client message.structured/appointment update paths. Chat Sessions filter extends to existing dashboard query/view model to route and listThe contract didn't split. Database objects are added by separate SQL table files and `Database.sqlproj` entries.

## Phase 0: Research

Research completed in `specs/FB-057-contacts-section/research.md`.

- Contact extraction timing resolved: invoke after each accepted client message, best-effort, without waiting for final session state.
- Extraction source resolved: dedicated platform-managed contact extraction service, independent from user `Extraction rules` and clean business JSON.
- Dedupe and merge resolved: normalized email and normalized phone are the only owner-scoped match keys; multiple matches merge into one owner contact.
- Phone/address data decisions resolved: E.164 when possible with US default region plus display value; address is full free-text value.
- Delete audit resolved: server-side transactional audit snapshot into `DeletedContacts` before delete; no tombstone/suppression and no owner-facing deleted-contact UI.
- Chat Sessions filter resolved: `ContactId` query parameter joins `ContactSessions` and remains owner-scoped.
- UI pattern resolved: new `Contacts` table page with `ibox`/Bootstrap table and existing confirmation/notification patterns.

## Phase 1: Design

**Data model**: documented in `specs/FB-057-contacts-section/data-model.md`. New entities are `Contact`, `ContactValue`, `ContactSession`, `DeletedContact`; plus service/view DTOs for extraction, list rows and delete results. Schema is additive and does not modify existing chat session/message/attachment rows.

**Contracts**: documented in `specs/FB-057-contacts-section/contracts/contacts-portal-contract.md`. Contract covers `GET /Contacts`, `POST /Contacts/{contactId}/Delete`, `GET /ChatSessions?ContactId={contactId}`, UI table/empty/delete states, no `DeletedContacts` owner route, and service-level extraction/delete semantics.

**Quick start/checkout**: documented in `specs/FB-057-contacts-section/quickstart.md`. Includes build, backend tests, Database schema checks, UI readiness, Playwright runsettings/filter, `.env.example` no-op check and backlog closeout.

**Backlog closeout**: after successful implementation and verification, update only `docs/Feature-Backlog.md` item `FB-057` to `[x]` before final commit. If implementation is blocked, leave `[ ]` and document blocker/residual risk.

**Agent context**: `AGENTS.md` updated between `<!-- SPECKIT START -->` and `<!-- SPECKIT END -->` to reference `specs/FB-057-contacts-section/plan.md`.

## Post-Design Constitution Check

- PASS - design stays inside Portal MVC/Razor and existing runtime services; no new distributed component or frontend framework.
- PASS - UI/navigation decision is already clarified and references concrete UILib pages; no unresolved UI choice remains.
- PASS - Database changes are additive, planned through `Database` project, and paired with EF model mappings; no EF migrations.
- PASS - Identity owner scope is required for Contacts, Contact Sessions filter and delete audit; `DeletedContacts` has no owner-facing UI/export/restore.
- PASS - logs and diagnostics are PII-safe; runtime service debug panel is not used.
- PASS - backend, UI, Database and backlog closeout verification are planned.

## Tracking complexity

There are no violations of the Constitution or agreed exceptions.
