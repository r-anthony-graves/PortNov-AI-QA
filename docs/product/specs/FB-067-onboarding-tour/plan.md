# Implementation Plan: Onboarding Tour

** Branch**: `FB-067-onboarding-tour` | **Date**: 2026-07-22 | ** Specification**: `specs/FB-067-onboarding-tour/spec.md`
**Input data**: specification from `specs/FB-067-onboarding-tour/spec.md`

## Summary

Implement onboarding tour for new Portal users: enrollment is created when you create an account, copy is stored in`.resx` is stored in SQL via EF Core and the `Database` project. UI is built asBootstrap Tour-style popover/backdrop by reference `UILib/tour.html`, without a new frontend pipeline: first clue leads to sidebaritem `Chat Templates`, then `/Chats` highlights `New template`, and `/Chats/Create` shows three steps for `Title`, `Dialog initiator` and `Opening message`.

## Technical context

**Language/version**: C# / .NET 8  
**Basic dependencies**: ASP.NET Core MVC, Razor Views, EF Core, Identity, `IStringLocalizer`, Serilog, Bootstrap/INSPINIA, Font Awesome, owner-approved local Bootstrap Tour static assets vendored from `UILib` without package manager or frontend pipeline changes  
**Warehouse**: MS SQL via EF Core for user enrollment/progress; the scheme is managed by the `Database` project, then synchronized via schema compare/sync; not EF migrations  
**Testing**: `dotnet test` for `Portal.Tests`; Playwright UI tests in `Portal.UiTests` via `Portal.UiTests/UiBrowserLauncher.cs`; DB/full-solution check through Visual Studio MSBuild with SSDT  
**Target platform**: ASP.NET Core MVC web application  
**Type of project**: ASP.NET Core MVC modular monolith  
**Productivity objectives**: one bounded lookup tour status on an authenticated page with tour anchors; state POST must not block the main user flow when recoverable failure  
**Limitations**: Save route `{controller=Home}/{action=Main}/{id?}`, ZZXPH1ZZ/sidebar/topbar, Identity flow, Database-project schema workflow; do not add a new UI framework/build pipeline; do not use DB-backed content storage for localized tour text  
**Scale/volume**: 1 onboarding tour key for new user, 3 page groups (`portal-shell`, `chat-templates-index`, `chat-template-create`), 5 total steps, 2 additive DB tables, localized default English copy

## Constitutional review

GATE: must pass to Phase 0 research. Repeat after Phase 1 design. *

- **Architecture of MVC/Razor**: PASS implementation remains in `Portal/Controllers`, `Portal/Views/Shared`, existing Razor views, `Portal/wwwroot`, `Portal/Data` and `Portal/Models`.
- **BRD Product.Name counted**: PASS corresponds to `docs/Product.Name-BRD.md` sections 1, 2, 3.1, 4, 5.2.1 and 6.2 US-003, improving the path to the first chat template.
- **Feature Backlog item selected**: PASS - `docs/Feature-Backlog.md`, item `FB-067: Onboarding tour`.
- **Feature Backlog Closeout Planned**: PASS - after implementation and checks, update exactly the `FB-067` string from `[ ]` on `[x]` to the final commit.
- **Bug Backlog item selected for bugfix**: NOT APPLICABLE is a backlog feature, not `FIX-XXX`.
- **Spec/branch naming complies with FB/FIX rule n**: PASS - `specs/FB-067-onboarding-tour`, branch `FB-067-onboarding-tour`.
- **Dedicated git branch created for bugfix**: NOT APPLICABLE.
- **Final commit for bugfix scheduled**: NOT APPLICABLE.
- **MVP/US market/out-of-scope checked**: PASS - default copy English, feature supports MVP onboarding; out-of-scope items from spec are not affected.
- **UI/navigation agreed to plan**: PASS - owner chose guided tour in `UILib/tour.html` and set texts / buttons/order.
- **Visual style of INSPINIA/Bootstrap/Font Awesome saved**: PASS is an existing layout and owner-approved Bootstrap Tour-style local static assets, Font Awesome where needed.
- **Portal UI Conventions Complied with**: PASS - no new tabs/modals/page banners; no native alerts/confirms; notifications only for non-blocking diagnostics if later needed.
- **UILib examples reviewed for UI/navigation**: PASS - checked `UILib/tour.html`, plus relevant `UILib/buttons.html`, `UILib/form_basic.html`, `UILib/notifications.html` from spec context.
- **UI tests for UI changes scheduled**: PASS - add `Portal.UiTests/FB-067-onboarding-tour.cs`, readiness `GET http://localhost:64921/Chats`, compose fallback per `AGENTS.md`.
- **Pre-fix UI reproduction for bugfix executed/planned**: NOT APPLICABLE.
- **Post-fix UI regression scheduled for bugfix**: NOT APPLICABLE.
- **Playwright browser-launch contract saved**: PASS - feature tests must use `Portal.UiTests/UiBrowserLauncher.cs` and must not call `playwright.Chromium.LaunchAsync(...)` directly.
- **No accidental complication/distributed components**: PASS - no microservices, queues, external workflow engines, or frontend pipeline.
- **Security/config/data Rules Complied with**: PASS - authenticated endpoints, owner scoping, antiforgery POSTs, encoded resource text, no secrets.
- **`.env.example` Updated for New Connections/Integrations**: NOT APPLICABLE - no new external integration or bootstrap secret/config.
- **Database Project: Source of Truth for Schema**: PASS - additive tables/indexes/constraints planned in `Database`.
- **Database project does not include environment-specific SQL security bindings**: PASS - no SQL users/logins/server principals/role memberships.
- **SSDT/MSBuild check selected correctly**: PASS - DB/full solution validation uses Visual Studio MSBuild with SSDT, not `dotnet build Portal.sln`.
- **Business settings/tariffs are stored in the database**: NOT APPLICABLE - no new business settings/tariffs; tour content is localizable UI copy.
- **Schema sync with remote target database planned**: PASS - schema compare/sync plan must show only additive onboarding tour objects before release sync.
- **EF Core Models and Database Project aligned**: PASS - EF entities/DbSets/configuration and SQL project tables are planned together.
- **Logging and error handling planned**: PASS - safe structured Serilog events for enrollment, shown, end, missing anchors/resources and persistence failures.
- **Runtime service debug panel applied correctly**: NOT APPLICABLE - extended runtime debug panel is not needed.
- **Tests/tests added or scheduled**: PASS - backend/unit and Playwright UI checks planned below.
- **Documentation and specifications in Russian**: PASS - Spec Kit docs are Russian; code identifiers stay English.

## Structure of the project

### Documentation of this feature

```text
specs/FB-067-onboarding-tour/
├── spec.md
├── plan.md
├── research.md
├── data-model.md
├── quickstart.md
├── contracts/
│   ├── onboarding-tour-state-api.md
│   └── onboarding-tour-ui-contract.md
└── tasks.md
```

### Source code from the repository root

```text
Portal/
├── Areas/Identity/Pages/Account/
│   ├── Register.cshtml.cs       # enroll password-created users
│   └── Login.cshtml.cs          # enroll external-login-created users
├── Controllers/
│   └── OnboardingTourController.cs
├── Data/
│   └── ApplicationDbContext.cs
├── Models/
│   └── Onboarding/
├── Resources/
│   └── OnboardingTourResources.resx
├── Services/
│   └── Onboarding/
├── Views/
│   ├── Chats/
│   │   ├── Index.cshtml
│   │   └── _Editor.cshtml
│   └── Shared/
│       ├── _Layout.cshtml
│       ├── _Navigation.cshtml
│       └── _OnboardingTour.cshtml
└── wwwroot/
    ├── css/style.css
    ├── js/portal-onboarding-tour.js
    └── lib/bootstrapTour/

Database/
├── Database.sqlproj
└── dbo/Tables/
    ├── OnboardingTourStates.sql
    └── OnboardingTourStepStates.sql

Portal.Tests/
└── Onboarding/

Portal.UiTests/
└── FB-067-onboarding-tour.cs
```

**Decision on structure**: add a small Onboarding layer for service/model/controller, connect shared partial/scripts to existinglayout, add stable data anchors to existing views, and diagram state through the `Database` project. Tour text notstore in the database and do not runtime-editable management UI.

## Phase 0: Research

Completed at `research.md`.

- UI library decision: use owner-approved local Bootstrap Tour static assets from `UILib` to match `UILib/tour.html`; package manager, demo page copy and frontend pipeline changes are out of scope.
- Localization decision: store tour titles/content/buttons in `Portal/Resources/OnboardingTourResources.resx`.
- State decision: persist enrollment/disable plus per-step shown state in two DB tables.
- Enrollment decision: enroll only newly created accounts, password and external login creation paths; no backfill for existing users.
- API decision: authenticated JSON controller with antiforgery-protected POST state changes.
- Deferral decision: missing/hidden/disabled anchors do not mark shown and remain eligible.

## Phase 1: Design

**Data model**: `data-model.md` defines `OnboardingTourState`, `OnboardingTourStepState`, tour/page/step keys, SQL tables, EF mapping and indexes.

**Contracts**: `contracts/onboarding-tour-ui-contract.md` defines anchors, resources, Bootstrap Tour template and button behavior; `contracts/onboarding-tour-state-api.md` defines controller routes, JSON shapes, auth/antiforgery and idempotency.

**Quick start/checkout**: `quickstart.md` covers app build, DB/SSDT validation, UI readiness/compose flow, backend tests, Playwright feature tests, resource/key scans and Feature Backlog closeout.

**Backlog closeout**: after successful implementation and verification, update only `FB-067` in `docs/Feature-Backlog.md` from `[ ]` to `[x]` before final commit. If a blocker remains, leave item open and document blocker in final report.

**Agent context**: update `AGENTS.md` between `<!-- SPECKIT START -->` and `<!-- SPECKIT END -->` to point to this plan.

## Constitutional review after Phase 1

- **Architecture/UI/Data gates**: PASS - design stays within MVC/Razor, existing layout, local assets, SQL project source-of-truth and Identity auth.
- **Localization/content gate**: PASS - default English copy in `.resx`; no DB-backed tour content.
- **Security gate**: PASS - authenticated owner-scoped controller; POSTs require antiforgery and validate known tour/page/step keys.
- **Testing gate**: PASS - backend and Playwright coverage planned, including mobile/desktop and disabled/missing-anchor states.
- **Database gate**: PASS - additive SQL objects only; Visual Studio MSBuild/SSDT and schema compare/sync required for DB validation.

## Tracking complexity

No constitution violations or owner-approved complexity exceptions.
