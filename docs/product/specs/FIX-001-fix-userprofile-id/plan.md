# Implementation plan: Email confirmation drops when creating UserProfile

**Branch**: `004-fix-userprofile-id` (legacy; canonical new bugfix branch name: `FIX-001-fix-userprofile-id`) | **Date**: 2026-04-29 | **Spec**: [spec.md](spec.md)  
**Input**: specification from `/specs/FIX-001-fix-userprofile-id/spec.md`

**Note**: This plan was created by the `/speckit.plan` team for bugfix, which unlocks the FB-003 registration/email confirmation flow.

## Summary

Correct the confirmation link drop after registration when `ConfirmEmailModel.CreateUserProfileAsync` creates `UserProfile` without explicit `Id` and SQL table`dbo.UserProfile` does not automatically generate a key. Harmonized technical approach: make the `dbo.UserProfile.Id` an auto-generated keyin the `Database` project, explicitly fix EF Core mapping for `UserProfile`, save the current Identity flow and add checks,This will prevent the Database project from breaking up with the runtime model.

## Technical Context

**Language/Version**: C# / .NET 8  
**Primary Dependencies**: ASP.NET Core Razor Pages, ASP.NET Core Identity, EF Core, MS SQL, Serilog, xUnit/FluentAssertions, Bootstrap/INSPINIA for immutable UI account  
**Storage**: common MS SQL database; schema source of truth - project `Database`; runtime data access - EF Core `ApplicationDbContext`; EF migrations are prohibited  
**Testing**: `dotnet test Portal.Tests/Portal.Tests.csproj --no-restore`, `dotnet build Portal/Portal.csproj --no-restore`; complete `dotnet build Portal.sln` requires an SSDT environment for `Database.sqlproj`  
**Target Platform**: Portal ASP.NET Core web app on.NET 8  
**Project Type**: ASP.NET Core MVC/Razor modular monolith in current Solution  
**Performance Goals**: no specific requirements; email confirmation must remain one short request/response without additional user steps  
**Constraints**: save route `{controller=Home}/{action=Main}/{id?}`, layout/sidebar/topbar, existing Identity Razor Pages, standard Identity password/tokenFlow, Database-project schema workflow, no EF migrations and no new plaintext secrets  
**Scale/Scope**: one bugfix for `ConfirmEmail` bootstrap: `UserProfile` key generation, idempotent profile creation, role assignment, logging/error handling and schema verification

## Constitution Check

GATE: must pass to Phase 0 research. Repeat after Phase 1 design. *

- **Architecture of MVC/Razor**: The PASS fix remains in the existing Identity Razor Page and `ApplicationDbContext`.
- **BRD Product.Name counted**: PASS is supported by `docs/Product.Name-BRD.md` Section 5.1 and US-001 of Section 6.1.
- **Feature Backlog item selected**: PASS - bugfix refers to `docs/Feature-Backlog.md` item `ZFB-003: Authentication and Account'.
- **MVP/US market/out-of-scope checked**: PASS - Bug blocks MVP registration; Google OAuth, SMS OTP and billing remain outside the scope.
- **UI/navigation agreed to plan**: PASS spec detects no UI/navigation changes.
- **Visual style of INSPINIA/Bootstrap/Font Awesome saved**: PASS - account UI does not change.
- **No accidental complication/distributed components**: PASS – No services, queues or new runtime components are added.
- **Security/config/data Rules Complied with**: PASS - no secrets are added; Identity APIs remain the only way to deal with users/roles.
- **Database Project: Source of Truth for Schema**: PASS - schema fix is planned through `Database/dbo/Tables/UserProfile.sql`.
- **Business settings/tariffs are stored in the database**: NOT APPLICABLE - Bugfix does not add business settings.
- **Schema sync with remote target database planned**: PASS - schema compare/sync for `dbo.UserProfile.Id` and validation of existing data is included in quickstart.
- **EF Core Models and Database Project aligned**: PASS plan requires explicit mapping and SQL schema agreement.
- **Logging and error handling planned**: PASS - profile bootstrap failure must log without token/secrets and not show Developer Exception Page to the user.
- **Tests/tests added or scheduled**: PASS - unit/integration-style checks and SQL schema text check are scheduled.
- **Documentation and specifications in Russian**: PASS.

## Project Structure

### Documentation (this feature)

```text
specs/FIX-001-fix-userprofile-id/
├── spec.md
├── plan.md
├── research.md
├── data-model.md
├── quickstart.md
├── contracts/
│   └── confirm-email-bootstrap-contract.md
├── checklists/
│   └── requirements.md
└── tasks.md
```

### Source Code (repository root)

```text
Portal/
├── Areas/Identity/Pages/Account/
│   ├── ConfirmEmail.cshtml
│   └── ConfirmEmail.cshtml.cs
└── Data/
    └── ApplicationDbContext.cs

Database/
└── dbo/Tables/UserProfile.sql

Portal.Tests/
├── Auth/ConfirmEmailBootstrapTests.cs
└── Settings/NoEfMigrationsTests.cs
```

**Structure Decision**: bugfix only affects confirmation bootstrap path, `UserProfile` EF mapping, Database projecttable definition and tests. No new pages, controllers, navigation entries or external integrations are needed.

## Phase 0: Research

- Resolved: `dbo.UserProfile.Id` must become an auto-generated numerical primary key in the Database project so that the current insert `new UserProfile { UserId = user.Id }` is correct for SQL Server.
- Resolved: EF mapping must explicitly fix the table/key/value generation for `UserProfile` so that the runtime model does not rely on implicit conventions.
- Resolved: `UserProfile.UserId` must remain mandatory and must have uniqueness at the business rule level; if uniqueThe schema sync plan is required to check existing duplicates before application.
- Resolved: `ConfirmEmailModel` must remain idempotent: an existing profile or role does not result in repeated insertion/error.
- Resolved: failure in bootstrap profile should be logged and give a secure status message, but should not change UI/navigation.
- Resolved: SQL Server-specific key generation cannot be reliably confirmed by the EF InMemory test alone; Database project SQL and manual/SSDT schema sync verification are required.

## Phase 1: Design

**Data model**: `UserProfile` receives a consistent generated key strategy (`Id` auto-generated in MS SQL), a mandatory `UserId`, nullable ZZXPH3ZZ/ZZXPH4ZZ; communication with `IdentityUser` remains via `UserId`.

**Contracts**: user-facing/internal contract is described in [contracts/confirm-email-bootstrap-contract.md](contracts/confirm-email-bootstrap-contract.md): valid confirmation link, repeated confirmation, invalid token, profile bootstrap failure and expected data outcomes.

**Quickstart/checks**: [quickstart.md](Zquickstart.md) records build/test commands, SQL schema inspection, SSDT schema compare/sync checks, manual registration check and no-EF-migrations/no-navigation-change checks confirmation.

**Agent context**: `AGENTS.md` is updated between `<!-- SPECKIT START -->` and `<!-- SPECKIT END -->` on `specs/FIX-001-fix-userprofile-id/plan.md`.

## Post-Design Constitution Check

- **Architecture of MVC/Razor**: PASS design remains within the Identity Razor Page, EF Core Context and Database project.
- **BRD Product.Name counted**: PASS - Registration confirmation blocker fixes for BRD 5.1/US-001.
- **Feature Backlog item selected**: PASS - FB-003.
- **MVP/US market/out-of-scope checked**: PASS is limited to email confirmation bootstrap.
- **UI/navigation agreed to plan**: PASS - UI changes absent.
- **Visual style of INSPINIA/Bootstrap/Font Awesome saved**: PASS: The visual components do not change.
- **No accidental complication/distributed components**: PASS.
- **Security/config/data Rules Complied with**: PASS - No new secrets/config; Identity APIs are retained.
- **Database Project: Source of Truth for Schema**: PASS - schema change is performed in `Database`.
- **Business settings/tariffs are stored in the database**: NOT APPLICABLE.
- **Schema sync with remote target database planned**: PASS - Quickstart requires schema compare/sync and post-sync data check.
- **EF Core Models and Database Project aligned**: PASS mapping and table definition are designed together.
- **Logging and error handling planned**: PASS.
- **Tests/tests added or scheduled**: PASS.
- **Documentation and specifications in Russian**: PASS.

## Complexity Tracking

> Complete only if there are violations of the Constitution Check that have been explicitly agreed upon.

| Violation | Why Needed | Simpler Alternative Rejected Because |
|-----------|------------|-------------------------------------|
| No. | Not applicable. | Not applicable. |
