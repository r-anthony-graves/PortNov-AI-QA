# Gold event email capability fallback

** Branch**: `FIX-010-gold-event-email-capability` | **Date**: 2026-05-17 | ** Specification**: [spec.md](spec.md)
**Input data**: specification from `specs/FIX-010-gold-event-email-capability/spec.md`

## Summary

Gold account may see FB-012 as unavailable if the existing database has not yet received the new capacity row `EventEmailNotifications`.Fix: make a capability decision to a shared service for FB-012 that uses explicit active capability rowIf available, or if not, applies baseline fallback for known `Free/Basic/Gold` plans.

## Technical context

**Language/version**: C# / .NET 8
**Basic dependencies**: ASP.NET Core MVC, Razor Views, EF Core, Identity, Serilog, Bootstrap/INSPINIA, Font Awesome
**Warehouse**: MS SQL via EF Core; no schema changes required
**Testing**: xUnit `Portal.Tests`, Playwright `Portal.UiTests` via `UiBrowserLauncher`
**Target platform**: ASP.NET Core web application
**Type of project**: ASP.NET Core MVC modular monolith
**Productivity objectives**: Capacity lookup remains single active assignment + capability query
**Limitations**: Save Database-project workflow, do not add migrations, do not change Events UI/route
**Scale/volume**: small bugfix in event notification services + tests/docs

## Constitutional review

- **Architecture of MVC/Razor**: PASS is a service layer fix, the UI remains Razor.
- **BRD Product.Name counted**: PASS - paid plan access to Portal chat template features.
- **Feature Backlog item selected**: PASS - `FB-012`.
- **Bug Backlog item selected for bugfix**: PASS - `docs/Bug-Backlog.md` item `FIX-010`, closed status after pre/post verification.
- **Spec/branch naming complies with FB/FIX rule n**: PASS - `FIX-010-gold-event-email-capability`.
- **Dedicated git branch created for bugfix**: PASS is the current branch of `FIX-010-gold-event-email-capability`.
- **Final commit for bugfix scheduled**: PASS - `fix(FIX-010): gold-event-email-capability`.
- **MVP/US market/out-of-scope checked**: PASS is a paid-plan blocker fix.
- **UI/navigation agreed to plan**: PASS - UI doesn't change.
- **Visual style of INSPINIA/Bootstrap/Font Awesome saved**: PASS - Razor layout does not change.
- **Portal UI Conventions Complied with**: PASS - Existing Events tab/notifications are saved.
- **UI tests for UI changes scheduled**: PASS - `Portal.UiTests/FIX-010-gold-event-email-capability.cs`.
- **Pre-fix UI reproduction for bugfix executed/planned**: The new UI test must fail before production fix.
- **Post-fix UI regression scheduled for bugfix**: The same UI test must pass.
- **Playwright browser-launch contract saved**: PASS - use `UiBrowserLauncher`.
- **No accidental complication/distributed components**: PASS is one scoped service.
- **Security/config/data Rules Complied with**: PASS - no secrets/PII logs.
- **`.env.example` Updated for New Connections/Integrations**: NOT APPLICABLE.
- **Database Project: Source of Truth for Schema**: NOT APPLICABLE - schema diff is missing.
- **Business settings/tariffs are stored in the database**: PASS - explicit capability row retains priority.
- **Schema sync with remote target database planned**: NOT APPLICABLE - runtime fallback only; FB-012 seed remains recommended.
- **EF Core Models and Database Project aligned**: NOT APPLICABLE.
- **Logging and error handling planned**: PASS - optional fallback log without PII.
- **Tests/tests added or scheduled**: PASS.
- **Documentation and specifications in Russian**: PASS.

## Structure of the project

### Documentation of this feature

```text
specs/FIX-010-gold-event-email-capability/
├── spec.md
├── plan.md
├── quickstart.md
└── tasks.md
```

### Source code from the repository root

```text
Portal/Services/EventNotifications/
Portal.Tests/EventNotifications/
Portal.UiTests/
docs/Bug-Backlog.md
```

**Decision on structure**: Add general event capability service alongside FB-012 services; cover backend and UI regression with separate FIX tests.

## Phase 0: Research

- Solution: Explicit DB capability row takes precedence.
- Solution: missing row fallback applies only to known baseline plan codes from seed: `Free=false`, `Basic=true`, `Gold=true`.
- Solution: schema change is not needed; compatibility problem with legacy/unsynced data.

## Phase 1: Design

** Data model**: Existing `Plans`, `PlanCapabilities`, `UserPlanAssignments`; no new tables/models.

**Contracts**: New internal service contract `IEventNotificationCapabilityService.IsEmailEnabledAsync(ownerUserId)`.

**Fast start / checks**: pre-fix UI fail, backend `FIX010|FB012`, post-fix UI pass, `dotnet build Portal/Portal.csproj`, no schema diff.

**Agent context**: `AGENTS.md` indicates `specs/FIX-010-gold-event-email-capability/plan.md`.

## Tracking complexity

No violations.
