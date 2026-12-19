# FIX-087 Pro Message Limit Seed

** Branch**: `FIX-087-pro-message-limit-seed` | **Date**: 2026-07-26 | ** Specification**: `specs/FIX-087-pro-message-limit-seed/spec.md`
**Input data**: owner request to fix Pro monthly message limit drift, stop UI tests from overwriting canonical tariff data and clean local test tariffs.

## Summary

Add a Subscription UI diagnostic for Pro monthly messages, remove target-DB overwrites of canonical `Pro.MonthlyMessages` from Playwright seed helpers, add a source guard, update local DB to BRD values and remove accumulated non-canonical test tariff rows.

## Technical context

**Language/version**: C# / .NET 8
**Basic dependencies**: ASP.NET Core MVC/Razor, EF Core, Identity, xUnit, Playwright
**Warehouse**: existing MS SQL tariff tables; no schema change
**Testing**: focused `Portal.UiTests/FIX-087-pro-message-limit-seed.cs`, focused `Portal.Tests` source/seed checks
**Target platform**: ASP.NET Core MVC Portal
**Type of project**: modular monolith
**Productivity objectives**: no special requirements
**Limitations**: no new UI framework/pipeline, no Database schema change, no env change, keep DB-backed tariff source of truth
**Scale/volume**: UI-test seed helpers, local data cleanup, focused tests/spec docs

## Constitutional review

- **Architecture of MVC/Razor**: PASS, existing Subscription rendering remains unchanged.
- **BRD Product.Name counted**: PASS, BRD tariff matrix requires Free 250, Pro 3000, Business 25000 monthly messages.
- **Feature Backlog item selected**: PASS, related `FB-002`, `FB-004`, `FB-030`, `FB-032`, `FB-040`, `FB-042`.
- **Feature Backlog Closeout Planned**: NOT APPLICABLE.
- **Bug Backlog item selected for bugfix**: PASS, `docs/Bug-Backlog.md` item `FIX-087`.
- **Spec/branch naming complies with FB/FIX rule n**: PASS, `FIX-087-pro-message-limit-seed`.
- **Dedicated git branch created for bugfix**: PASS, current branch is `FIX-087-pro-message-limit-seed`.
- **Final commit for bugfix scheduled**: PASS, `fix(FIX-087): protect pro message limit seed`.
- **MVP/US market/out-of-scope checked**: PASS.
- **UI/navigation agreed to plan**: PASS, no UI design change.
- **Visual style of INSPINIA/Bootstrap/Font Awesome saved**: PASS.
- **Portal UI Conventions Complied with**: PASS, no tabs/confirmation/notification changes.
- **UILib examples reviewed for UI/navigation**: NOT APPLICABLE, no new UI pattern.
- **UI tests for UI changes scheduled**: PASS, `Portal.UiTests/FIX-087-pro-message-limit-seed.cs` captures user-visible Subscription card value.
- **Pre-fix UI reproduction for bugfix executed/planned**: PASS, expected fail on `Pro` card monthly messages.
- **Post-fix UI regression scheduled for bugfix**: PASS, same focused UI diagnostic should pass.
- **Playwright browser-launch contract saved**: PASS, new test uses `UiBrowserLauncher`.
- **No accidental complication/distributed components**: PASS.
- **Security/config/data Rules Complied with**: PASS, no secrets/PII in logs; SQL cleanup targets local test data.
- **`.env.example` Updated for New Connections/Integrations**: NOT APPLICABLE.
- **Database Project: Source of Truth for Schema**: PASS, no schema change; seed remains source of truth for canonical data.
- **Database project does not include environment-specific SQL security bindings**: NOT APPLICABLE.
- **SSDT/MSBuild check selected correctly**: NOT APPLICABLE, no `.sqlproj` schema change.
- **Business settings/tariffs are stored in the database**: PASS.
- **Schema sync with remote target database planned**: NOT APPLICABLE for local cleanup; remote sync not performed.
- **EF Core Models and Database Project aligned**: NOT APPLICABLE.
- **Logging and error handling planned**: PASS, existing quota logs sufficient.
- **Runtime service debug panel applied correctly**: NOT APPLICABLE.
- **Tests/tests added or scheduled**: PASS.
- **Documentation and specifications in Russian**: PASS.

## Structure of the project

```text
specs/FIX-087-pro-message-limit-seed/
├── spec.md
├── plan.md
├── quickstart.md
└── tasks.md
```

```text
Portal.UiTests/FIX-087-pro-message-limit-seed.cs
Portal.UiTests/FB-032-usage-limit-alerts.cs
Portal.UiTests/FIX-067-usage-summary-card-heights.cs
Portal.UiTests/FIX-069-usage-limit-descriptions.cs
Portal.Tests/Settings/PlanLimitReaderTests.cs
docs/Bug-Backlog.md
```

**Decision on structure**: keep app runtime code unchanged; fix test seed helpers and local DB data drift.

## Phase 0: Research

- Current canonical seed and settings tests expect `Pro.MonthlyMessages = 3000`.
- Local target DB currently has `Pro.MonthlyMessages = 50`.
- UI tests `FB-032`, `FIX-067` and `FIX-069` overwrite active `Pro.MonthlyMessages = 50` in target DB.
- Decision: UI tests may insert missing canonical rows but must not overwrite `MonthlyMessages` for canonical Pro.

## Phase 1: Design

**Data model**: no schema/model changes.

**Contracts**:
- Subscription card displays DB-backed Pro monthly messages as `3,000 messages Monthly Messages`.
- UI-test setup does not lower active Pro monthly messages.
- Local DB contains only canonical Free/Pro/Business plan rows after cleanup.

**Quick start/checkout**: see `quickstart.md`.

**Backlog closeout**: Bug Backlog `FIX-087` closes only after pre/post UI trace, focused tests, local DB cleanup verification, build/no-schema/no-env checks and final commit.

**Agent context**: `AGENTS.md` points to this plan while active.
