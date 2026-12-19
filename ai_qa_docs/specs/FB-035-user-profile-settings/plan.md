# Implementation plan: User profile settings

** Branch**: `FB-035-user-profile-settings` | **Date**: 2026-05-17 | ** Specification**: [spec.md](spec.md)  
**Input data**: specification from `specs/FB-035-user-profile-settings/spec.md`

**Note**: This plan was completed by the `/speckit.plan` team.

## Summary

Implement the `User Settings -> Profile` page as a MVC/RazorZ authorized form of `Contact Information`, accessible through an existing profile route.The current placeholder ZZXPH2ZZ/ZZXPH3ZZ is replaced by DI-backed flow: upload the current Identity user profile, create-on-saveold accounts without `UserProfile`, server-side validation, save structured US address fields and success/error notificationsvia Portal notification stack. Data remains in `dbo.UserProfile`; scheme extends additive columns in project`Database`, no EF migrations.

## Technical context

**Language/version**: C# / .NET 8  
**Basic dependencies**: ASP.NET Core MVC, Razor Views, EF Core, Identity, Serilog, Bootstrap/INSPINIA, Font Awesome  
**Warehouse**: MS SQL via EF Core for profile data; schema managed by `Database` project, then synchronized with remote target database via schema compare/sync; EF migrations prohibited  
**Testing**: xUnit + FluentAssertions in `Portal.Tests`; Playwright.NET in `Portal.UiTests` via common `UiBrowserLauncher`; ZZXPH3ZZ/ZZXPH4ZZ for.NET projects  
**Target platform**: ASP.NET Core web application  
**Type of project**: ASP.NET Core MVC modular monolith  
**Productivity objectives**: There are no special high-throughput requirements; opening and saving one profile form should be a regular single-user web interaction without noticeably delaying the user.  
**Limitations**: Save route `{controller=Home}/{action=Main}/{id?}`, general layout/sidebar/topbar, existing `User Settings -> Profile` entrance, Identity flow, Database-project schema workflow, no EF migrations, no new env/config variables  
**Scale/volume**: one authenticated profile page, one `UserProfile` on `IdentityUser`, additive schema update for contact information, focused backend/UI tests

## Constitutional review

GATE: must pass to Phase 0 research. Repeat after Phase 1 design. *

- **Architecture of MVC/Razor**: PASS feature remains in `Portal/Controllers`, `Portal/Views/Profile`, `Portal/Models`, `Portal/Services` and `ApplicationDbContext`.
- **BRD Product.Name counted**: PASS spec refers to BRD 3.1, 4, 7 and 11 for account setup, single account and PII/security boundaries.
- **Feature Backlog item selected**: PASS - `docs/Feature-Backlog.md`, `FB-035: User profile settings.
- **Bug Backlog item selected for bugfix**: NOT APPLICABLE - backlog feature, not `FIX-XXX`.
- **Spec/branch naming complies with FB/FIX rule n**: PASS - branch and spec directory: `FB-035-user-profile-settings`.
- **Dedicated git branch created for bugfix**: NOT APPLICABLE.
- **Final commit for bugfix scheduled**: NOT APPLICABLE.
- **MVP/US market/out-of-scope checked**: PASS - structured US address fields correspond to the US market; billing/payment/tax forms and team accounts remain out of scope.
- **UI/navigation agreed to plan**: PASS spec captures `User Settings -> Profile`, one `Contact Information` section, structured address fields and no new sidebar item.
- **Visual style of INSPINIA/Bootstrap/Font Awesome saved**: PASS - form is planned through `_Layout`, `wrapper wrapper-content`, `ibox`, Bootstrap form classes and Font Awesome save icon.
- **Portal UI Conventions Complied with**: PASS - tabs/confirmation not applicable; notifications via standard stack; inline validation for field errors.
- **UI tests for UI changes scheduled**: PASS - add `Portal.UiTests/FB-035-user-profile-settings.cs`; readiness check `GET http://localhost:64921/Chats`; run through compose if necessary.
- **Pre-fix UI reproduction for bugfix executed/planned**: NOT APPLICABLE.
- **Post-fix UI regression scheduled for bugfix**: NOT APPLICABLE.
- **Playwright browser-launch contract saved**: PASS tests use only `Portal.UiTests/UiBrowserLauncher.cs`, without direct `playwright.Chromium.LaunchAsync(...)`.
- **No accidental complication/distributed components**: There are no microservices, queues, external address verification providers or payment/billing subsystem.
- **Security/config/data Rules Complied with**: PASS - authenticated-only page, antiforgery POST, owner scope through current Identity user, PII-safe logging.
- **`.env.example` Updated for New Connections/Integrations**: NOT APPLICABLE – No new connections, secrets or env variables.
- **Database Project: Source of Truth for Schema**: All schema changes go through `Database/dbo/Tables/UserProfile.sql`.
- **Business settings/tariffs are stored in the database**: Not APPLICABLE - no new business settings/tariffs/quotas.
- **Schema sync with remote target database planned**: PASS - additive diff, duplicate/orphan pre-check for `UserProfile.UserId`, post-sync smoke checks.
- **EF Core Models and Database Project aligned**: PASS - `ApplicationDbContext` mapping and `UserProfile` class are updated with SQL schema.
- **Logging and error handling planned**: PASS - profile open/save/validation/db failure events via Serilog without raw contact PII.
- **Tests/tests added or scheduled**: PASS - backend service/controller/schema tests and Playwright UI tests are scheduled.
- **Documentation and specifications in Russian**: PASS - feature docs in Russian, technical identifiers in English.

## Structure of the project

### Documentation of this feature

```text
specs/FB-035-user-profile-settings/
├── spec.md
├── plan.md
├── research.md
├── data-model.md
├── quickstart.md
├── contracts/
│   └── profile-mvc-contract.md
└── tasks.md
```

### Source code from the repository root

```text
Portal/
├── Controllers/
│   └── ProfileController.cs
├── Data/
│   └── ApplicationDbContext.cs
├── Models/
│   └── UserProfiles/
│       └── UserProfileViewModels.cs
├── Services/
│   └── UserProfiles/
│       ├── IUserProfileService.cs
│       └── UserProfileService.cs
├── Views/
│   └── Profile/
│       └── Main.cshtml
└── Program.cs

Database/
└── dbo/
    └── Tables/
        └── UserProfile.sql

Portal.Tests/
├── UserProfiles/
│   ├── FB035_UserProfileServiceTests.cs
│   └── FB035_ProfileControllerTests.cs
└── Settings/
    └── UserProfileSchemaTests.cs

Portal.UiTests/
└── FB-035-user-profile-settings.cs
```

**Decision on structure: `ProfileController` saves the existing route and navigation target. Profile-specific view models/services`Models/UserProfiles` and `Services/UserProfiles` stand out because save/load, create-on-save, same-as-mailing normalization and PII-safe logging.are independently tested and must not live in Razor or Controller glue. `Database/dbo/Tables/UserProfile.sql` remains the source of truthI don't need a table.

## Phase 0: Research

- Structured address schema -> the solution is fixed in [research.md] (research.md).
- Same-as-mailing persistence semantics -> solution is fixed in [research.md] (research.md).
- `UserProfile` uniqueness/owner scope -> solution is fixed in [research.md] (research.md).
- Profile MVC route/service pattern -> solution is fixed in [research.md] (research.md).
- UI notification and validation pattern -> solution is fixed in [research.md] (research.md).

## Phase 1: Design

**Data model**: [data-model.md](Zdata-model.md) describes extended `UserProfile`, `UserProfileAddress`, `ProfileFormViewModel`, validation rules, one-to-one Identity relationship and schema sync checks.

**Contracts**: [contracts/profile-mvc-contract.md](Zcontracts/profile-mvc-contract.md) describes navigation, ZZXPH0ZZ/ZZXPH1ZZ `/Profile/Main`, form fields/layout, same-as-mailing UI behavior, server-side validation, notifications and authorization.

**Quick start/checkout**: [quickstart.md](quickstart.mdZ) describes build, backend tests (Z`FB035`), UI tests (Z`FB035`), readinesscheck on `http://localhost:64921/Chats`, compose startup fallback, no changes to `.env.example`, Database schema compare and smoke checks.

**Agent context**: `AGENTS.md` is updated between `<!-- SPECKIT START -->` and `<!-- SPECKIT END -->` to indicate `specs/FB-035-user-profile-settings/plan.md`.

## Review of the Constitution after Design

- **Architecture of MVC/Razor**: PASS contracts and data model hold the feature in the MVC/Razor/EF runtime boundaries.
- **BRD Product.Name counted**: PASS - no expansion beyond account setup/contact profile.
- **Feature Backlog item selected**: PASS - `FB-035`.
- **Bug Backlog item selected for bugfix**: NOT APPLICABLE.
- **Spec/branch naming complies with FB/FIX rule n**: PASS - `FB-035-user-profile-settings`.
- **Dedicated git branch created for bugfix**: NOT APPLICABLE.
- **Final commit for bugfix scheduled**: NOT APPLICABLE.
- **MVP/US market/out-of-scope checked**: PASS - structured US fields selected; direct billing/tax/payment features not added
- **UI/navigation agreed to plan**: PASS - Unsolved UI alternatives are not available.
- **Visual style of INSPINIA/Bootstrap/Font Awesome saved**: PASS.
- **Portal UI Conventions Complied with**: PASS - standard notification stack and inline validation, no native alerts.
- **UI tests for UI changes scheduled**: PASS is the test file of this feature `Portal.UiTests/FB-035-user-profile-settings.cs`.
- **Pre-fix UI reproduction for bugfix executed/planned**: NOT APPLICABLE.
- **Post-fix UI regression scheduled for bugfix**: NOT APPLICABLE.
- **Playwright browser-launch contract saved**: PASS.
- **No accidental complication/distributed components**: PASS.
- **Security/config/data Rules Complied with**: PASS.
- **`.env.example` Updated for New Connections/Integrations**: NOT APPLICABLE.
- **Database Project: Source of Truth for Schema**: PASS.
- **Business settings/tariffs are stored in the database**: NOT APPLICABLE.
- **Schema sync with remote target database planned**: PASS.
- **EF Core Models and Database Project aligned**: PASS.
- **Logging and error handling planned**: PASS.
- **Tests/tests added or scheduled**: PASS.
- **Documentation and specifications in Russian**: PASS.

## Tracking complexity

There are no violations of the Constitution.

| Violation | Why? | Why a simpler option was rejected |
|-----------|--------------|----------------------------------------|
