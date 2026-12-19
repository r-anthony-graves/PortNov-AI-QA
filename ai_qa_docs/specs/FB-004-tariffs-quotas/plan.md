# Implementation plan: Tariffs and quotas

**Branch**: `005-tariffs-quotas` (legacy; canonical new branch name: `FB-004-tariffs-quotas`) | **Date**: 2026-04-29 | **Spec**: [spec.md](spec.md)  
**Input**: specification from `/specs/FB-004-tariffs-quotas/spec.md`

**Note**: This plan was created by the `/speckit.plan` team for FB-004.

## Summary

Implement runtime enforcement of tariffs and quotas on top of the FB-002 directories: assigning an effective tariff to the user, checking and writing off quotas, accounting for the UTC calendar month, deactivating tariffs without migrating existing customers, two operational unlocks (Z`reset usage` and `temporary override` work) and documented SQL templates for controlled databaseflow before a separate admin UI. Technical approach: `Database` remains the source of truth for new assignment tables/Zusage/audit; `Portal` adds EF Core models and scoped quota service; UI/navigation does not change.

## Technical Context

**Language/Version**: C# / .NET 8  
**Primary Dependencies**: ASP.NET Core MVC/Razor, ASP.NET Core Identity, EF Core, MS SQL, Serilog, xUnit/FluentAssertions, Bootstrap/INSPINIA and Font Awesome without new UI dependencies  
**Storage**: general MS SQL database; schema source of truth - project `Database`; runtime access - EF Core `ApplicationDbContext`; EF migrations are prohibited  
**Testing**: `dotnet test Portal.Tests/Portal.Tests.csproj --no-restore`, `dotnet build Portal/Portal.csproj --no-restore`; complete `dotnet build Portal.sln` may require SSDT tooling for `Database.sqlproj`  
**Target Platform**: Portal ASP.NET Core web app on.NET 8; future-compatible contract for `ChatWebApp`  
**Project Type**: ASP.NET Core MVC/Razor modular monolith in current Solution  
**Performance Goals**: quota check for one user and one quota key should be included in one short database-backed request; local check should return decision in less than 1 second with available database  
**Constraints**: save route `{controller=Home}/{action=Main}/{id?}`, layout/sidebar/topbar, Identity flow, Database-project schema workflow, no EF migrations, no new UI/navigation elements, no hardcoded tariff business grid and no rules in files  
**Scale/Scope**: one enforcement slice for tariffs/quotas: user plan assignments, quota usage/events, ZZXPH2Z audit, quota service, tests, Database schema changes, SQL templates and documentation; billing, pricing UI and admin UI outside scope

## Constitution Check

GATE: must pass to Phase 0 research. Repeat after Phase 1 design. *

- **Architecture of MVC/Razor**: PASS implementation remains in `Portal`, `ApplicationDbContext`, services and `Database`; no new UI pages/controllers is required.
- **BRD Product.Name counted**: PASS - coated with BRD 5.0, 5.2.2, 5.7, 5.8.3, 5.9.1, 5.9.4, 8, 9 and 11.
- **Feature Backlog item selected**: PASS is implemented by FB-004: Tariffs and quotas.
- **MVP/US market/out-of-scope checked**: PASS - tariff enforcement is included in the MVP; billing, public pricing and admin UI remain outside the scope.
- **UI/navigation agreed to plan**: PASS spec captures the absence of new pages, forms, sidebar/topbar/breadcrumb/profile/search changes.
- **Visual style of INSPINIA/Bootstrap/Font Awesome saved**: PASS - UIs do not change; if future blocked states appear in profile features, they must use the existing style.
- **No accidental complication/distributed components**: PASS does not include microservices, queues, workflow engines or external dependencies.
- **Security/config/data Rules Complied with**: PASS - business rules in MS SQL, administrative operations are protected by role/policy, secrets and PII are not written in SQL templates / logs.
- **Database Project: Source of Truth for Schema**: PASS - all new tables/Zconstraints/indexes are planned in `Database`.
- **Business settings/tariffs are stored in the database**: PASS plans, limits, capabilities, assignments, usage and reset/override are stored in MS SQL.
- **Schema sync with remote target database planned**: PASS - quickstart requires schema compare/sync, backup/rollback plan and post-sync checks.
- **EF Core Models and Database Project aligned**: PASS - New EF models are added along with SQL objects; EF migrations are not used.
- **Logging and error handling planned**: PASS - quota decisions, consumes, resets, overrides, config errors and concurrency conflicts are logged through Serilog without secrets.
- **Tests/tests added or scheduled**: PASS - planned xUnit tests for quota decisions, periods, reset/override, concurrency and SQL schema text checks.
- **Documentation and specifications in Russian**: PASS.

## Project Structure

### Documentation (this feature)

```text
specs/FB-004-tariffs-quotas/
├── spec.md
├── plan.md
├── research.md
├── data-model.md
├── quickstart.md
├── sql-templates.md
├── contracts/
│   └── quota-service-contract.md
├── checklists/
│   └── requirements.md
└── tasks.md
```

### Source Code (repository root)

```text
Portal/
├── Data/
│   └── ApplicationDbContext.cs
├── Models/
│   ├── Settings/
│   │   └── SettingsModels.cs
│   └── Quotas/
│       └── QuotaModels.cs
└── Services/
    └── Quotas/
        ├── IQuotaService.cs
        └── QuotaService.cs

Database/
└── dbo/Tables/
    ├── UserPlanAssignments.sql
    ├── QuotaUsageCounters.sql
    ├── QuotaUsageEvents.sql
    └── QuotaAdjustments.sql

Portal.Tests/
└── Quotas/
    ├── QuotaDecisionTests.cs
    ├── QuotaPeriodTests.cs
    ├── QuotaResetOverrideTests.cs
    ├── QuotaConcurrencyTests.cs
    └── QuotaSchemaTests.cs
```

**Structure Decision**: FB-004 uses the existing ZZXPH0ZZ/ZZXPH1ZZ as the source of plan limits/capabilities, but adds a separate `Quotas` layer for assignments, usage, decisions and audit. `Database` receives only schema objects; SQL templates are stored as documentation artifact in spec directory, not as production runtime config.

## Phase 0: Research

- Resolved: an effective plan is computed via `UserPlanAssignment`; a missing assignment for an existing user is considered a configuration/backfill error, and new users must receive a default active plan at bootstrap/registration flow.
- Resolved: tariff deactivation prohibits new assignments, but does not transfer existing users; legacy/deactivated assignment remains valid until explicit reassignment and logged.
- Resolved: Monthly quotas are considered calendar month UTC, `[first day 00:00, next month first day 00:00)`.
- Resolved: usage modeled via append-only `QuotaUsageEvent` plus `QuotaUsageCounter` for fast decision/consume; counter updated transactionally with concurrency token/rowversion.
- Resolved: `reset usage` and `temporary override` are different audit operations in a single adjustment/audit table; reset changes the estimated use of the period, override changes the effective limit for the duration.
- Resolved: SQL templates are documented in `sql-templates.md` with placeholders, pre-check SELECT, transaction wrapper, expected result and rollback guidance; they do not replace the ZZXPH1Z project and do not contain real ids/secrets.

## Phase 1: Design

**Data model**: `UserPlanAssignment`, `QuotaUsageCounter`, `QuotaUsageEvent`, `QuotaAdjustment` (ZZZXPH4ZZ/ZZXPH5ZZ), value objects `QuotaPeriod`, `QuotaDecision`, `QuotaKey`. The existing `Plan`, `PlanLimit`, `PlanCapability`, `SystemLimit` remain the source for tariff values.

**Contracts**: [contracts/quota-service-contract.md](contracts/quota-service-contract.md) describes service methods for plan assignment, quota check/consume, reset, override and user-facing block reasons; this is an internal application contract for `Portal` and future ZZXPH1Z runtime.

**Quickstart/checks**: [quickstart.md](Zquickstart.md) captures build/test commands, schema compare/sync, SQL-template verification, manual quota scenarios and no-UI/no-EF-migrations checks.

**Agent context**: `AGENTS.md` is updated between `<!-- SPECKIT START -->` and `<!-- SPECKIT END -->` on `specs/FB-004-tariffs-quotas/plan.md`.

## Post-Design Constitution Check

- **Architecture of MVC/Razor**: The PASS design uses existing monolith, EF Core runtime access and `Database`.
- **BRD Product.Name counted**: The PASS plan retains BRD-backed tariffs/quota and management flexibility from the base.
- **Feature Backlog item selected**: PASS - `FB-004`.
- **MVP/US market/out-of-scope checked**: billing/admin UIs remain outside the scope.
- **UI/navigation agreed to plan**: PASS: No new UI elements are available.
- **Visual style of INSPINIA/Bootstrap/Font Awesome saved**: PASS - UI doesn't change.
- **No accidental complication/distributed components**: PASS.
- **Security/config/data Rules Complied with**: PASS: Admin operations, no secrets, no file business rules.
- **Database Project: Source of Truth for Schema**: PASS.
- **Business settings/tariffs are stored in the database**: PASS.
- **Schema sync with remote target database planned**: PASS.
- **EF Core Models and Database Project aligned**: PASS.
- **Logging and error handling planned**: PASS.
- **Tests/tests added or scheduled**: PASS.
- **Documentation and specifications in Russian**: PASS.

## Complexity Tracking

> Complete only if there are violations of the Constitution Check that have been explicitly agreed upon.

| Violation | Why Needed | Simpler Alternative Rejected Because |
|-----------|------------|-------------------------------------|
| No. | Not applicable. | Not applicable. |
