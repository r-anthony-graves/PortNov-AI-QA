# Implementation plan: Usage visibility and limit notifications

** Branch**: `FB-032-usage-limit-alerts` | **Date**: 2026-05-27 | ** Specification**: [spec.md](spec.md)
**Input data**: specification from `/specs/FB-032-usage-limit-alerts/spec.md`

**Note**: This plan was created by the `/speckit.plan` team for FB-032.

## Summary

FB-032 adds a secure `Usage & Limits` page to the Portal, accessible from the left menu after `Dialog Export`. Page showscurrent rate, visible limits/capabilities, purchased quota from existing ZZXPH5ZZ/subscription/delivery quota counters and email formThreshold subscription. Technical approach: do not create a second usage ledger, read usage from `QuotaUsageCounters`, add a separateDB-backed display metadata table for customer visibility, add subscription/delivery audit tables, call evaluator afterA successful `IQuotaService` consume and send email to a confirmed account email via an existing email stack.

## Technical context

**Language/version**: C# / .NET 8
**Basic dependencies**: ASP.NET Core MVC, Razor Views, EF Core, Identity, Serilog, MS SQL, Bootstrap/INSPINIA, Font Awesome, existing ZZXPH0ZZ/SMTP stack
**Warehouse**: MS SQL via EF Core for business data; schema and seed managed by `Database`; EF migrations not used
**Testing**: `dotnet test Portal.Tests/Portal.Tests.csproj` for backend/data/notification logic; feature-specific Playwright UI tests in `Portal.UiTests/FB-032-usage-limit-alerts.cs` via `Portal.UiTests/UiBrowserLauncher.cs`
**Target platform**: Portal ASP.NET Core MVC web application with common MS SQL base; `ChatWebApp` is affected only indirectly through existing quota consume runtime
**Type of project**: ASP.NET Core MVC modular monolith
**Productivity objectives**: page load usage overview must perform bounded set indexed queries and meet 2Seconds for a regular account; threshold evaluation after consume should not create repeat full scans and should notRemove usage in case of email failure
**Limitations**: save route `{controller=Home}/{action=Main}/{id?}`, general ZZXPH1ZZ/sidebar/topbar, Identity flow, Database-project schema workflow, nonew frontend dependencies, no queues/microservices; in-app notification UI remains outside scope
**Scale/volume**: new `UsageController`, Razor view/view models/services for usage overview and subscriptions, DB objects for displaysettings/subscriptions/delivery audit, integration point in quota service, email delivery wrapper, backend and UI tests, documentation artifacts

## Constitutional review

GATE: must pass to Phase 0 research. Repeat after Phase 1 design. *

- **Architecture of MVC/Razor**: PASS - new functionality remains in `Portal` MVC/Razor, EF Core and `Database`; distributed components are not added.
- **BRD Product.Name counted**: PASS spec refers to BRD US-020, US-021, US-022 and sections 5.9.4, 8, 9.
- **Feature Backlog item selected**: PASS is implemented by FB-032: Usage visibility and limit notifications from `docs/Feature-Backlog.md`.
- **Feature Backlog Closeout Planned**: PASS – After successful implementation and validation, the `FB-032` string must be updated from `[ ]` to `[x]` until final commit; blocker item remains open.
- **Bug Backlog item selected for bugfix**: NOT APPLICABLE is a backlog feature, not `FIX-XXX`.
- **Spec/branch naming complies with FB/FIX rule n**: The PASS branch and spec directory are called `FB-032-usage-limit-alerts`.
- **Dedicated git branch created for bugfix**: NOT APPLICABLE.
- **Final commit for bugfix scheduled**: NOT APPLICABLE.
- **MVP/US market/out-of-scope checked**: PASS - Transparency of usage and warnings to the limit are included in the MVP paid use experience.
- **UI/navigation agreed to plan**: PASS - selected top-level `Usage & Limits` after `Dialog Export`, icon `fa-pie-chart`.
- **Visual style of INSPINIA/Bootstrap/Font Awesome saved**: PASS - used by `wrapper wrapper-content`, `ibox`, Bootstrap tables/forms/progress and Font Awesome.
- **Portal UI Conventions Complied with**: PASS - result messages go through Portal notification stack; destructive/disable actions use conventional POST forms with antiforgery and, if necessary, shared confirmation dialog.
- **UILib examples reviewed for UI/navigation**: PASS - `UILib/metrics.html`, `UILib/table_basic.html`, `UILib/form_basic.html`, `UILib/notifications.html`, `UILib/toast_notifications.html`.
- **UI tests for UI changes scheduled**: PASS - add `Portal.UiTests/FB-032-usage-limit-alerts.cs` for sidebar entry, usage overview, threshold form, hidden rows, empty/error states; readiness `GET http://localhost:64921/Chats`.
- **Pre-fix UI reproduction for bugfix executed/planned**: NOT APPLICABLE.
- **Post-fix UI regression scheduled for bugfix**: NOT APPLICABLE.
- **Playwright browser-launch contract saved**: PASS feature-specific tests must use `Portal.UiTests/UiBrowserLauncher.cs` and not call `playwright.Chromium.LaunchAsync(...)` directly.
- **No accidental complication/distributed components**: PASS - threshold assessment is synchronously built into the existing quota runtime and protected by DB idempotency; queues / new services are not added.
- **Security/config/data Rules Complied with**: PASS - subscriptions and visibility in MS SQL, POST actions with CSRF/ownership, email only to confirmed account email, without transcript/attachment/SMS PII.
- **`.env.example` Updated for New Connections/Integrations**: NOT APPLICABLE - Uses the existing email/Smtp stack and existing ZZXPH0ZZ/environment settings; no new provider settings are added.
- **Database Project: Source of Truth for Schema**: The new tables/indexes/seed rows are planned at `Database`.
- **Business settings/tariffs are stored in the database**: PASS - visibility/display metadata, subscriptions and delivery audit are stored in MS SQL.
- **Schema sync with remote target database planned**: PASS - Quickstart requires schema compare/sync plan, backup/rollback confirmation and post-sync verification.
- **EF Core Models and Database Project aligned**: PASS - new models/DbSet/config must comply with the SQL project; EF migrations are not used.
- **Logging and error handling planned**: PASS - usage page failures, subscription changes, threshold evaluation, duplicate suppression and email failures logged sanitized.
- **Runtime service debug panel applied correctly**: NOT APPLICABLE - Extended runtime debug panel is not required; Serilog and persistent delivery audit are sufficient.
- **Tests/tests added or scheduled**: PASS - backend, schema and Playwright UI checks are described in quickstart.
- **Documentation and specifications in Russian**: PASS.

## Structure of the project

### Documentation of this feature

```text
specs/FB-032-usage-limit-alerts/
├── spec.md
├── plan.md
├── research.md
├── data-model.md
├── quickstart.md
├── contracts/
│   └── usage-visibility-contract.md
├── checklists/
│   └── requirements.md
└── tasks.md
```

### Source code from the repository root

```text
Portal/
├── Controllers/
│   └── UsageController.cs
├── Views/
│   ├── Usage/
│   │   └── Index.cshtml
│   └── Shared/
│       └── _Navigation.cshtml
├── Models/
│   ├── Usage/
│   ├── Settings/
│   └── Quotas/
├── Services/
│   ├── Usage/
│   └── Quotas/
├── Data/
│   └── ApplicationDbContext.cs
└── wwwroot/
    └── css/js only if a small existing-style helper is required

Database/
└── dbo/
    ├── Tables/
    └── PostDeployment/SeedSettings.sql

Portal.Tests/
├── Usage/
├── Quotas/
└── Database/

Portal.UiTests/
└── FB-032-usage-limit-alerts.cs
```

**Decision on structure**: usage UI and form handling go to a separate ZZXPH0ZZ/ZZXPH1ZZ to avoid mixing billing planselection with runtime usage visibility. Query/subscription/evaluator logic is transferred to `Portal/Services/Usage`; `QuotaService` receives minimal integration.point after successful consumption. Display settings, subscriptions and delivery audits are added via `Database` and mirrored.EF Core models.

## Phase 0: Research

- Resolved: Current usage read from existing `QuotaUsageCounters` for the current UTC period, rather than counting again from events and not entering a second counter.
- Resolved: customer visibility/display metadata is stored in a separate `UsageLimitDisplaySettings` table keyed by item type/key, because it covers both `PlanLimits` and `PlanCapabilities` without changing enforcement semantics.
- Resolved: threshold subscriptions are supported only for visible, positive, finite quantitative limits with tracked usage; capacity, zero-limit and unlimited/null rows are displayed, but not selectable.
- Resolved: each selected quota key creates/updates a separate active subscription row; active subscription unique by owner user + quota key.
- Resolved: delivery idempotency is provided with a unique key by owner user + quota key + threshold + period; only the process that inserted the delivery row sends an email.
- Resolved: email to confirmed Identity account email via existing email stack; missing/unconfirmed email or missing SMTP to fix audit/log without disclosing the address.
- Resolved: threshold evaluator to call after successful `QuotaService` consume; email failure does not roll back usage.

## Phase 1: Design

**Data model**: [data-model.md](Zdata-model.md) describes `UsageLimitDisplaySetting`, `UsageLimitNotificationSubscription`, `UsageLimitNotificationDelivery`, view models, status enums, DB constraints and state transitions.

**Contracts**: [contracts/usage-visibility-contract.md] (contracts/usage-visibility-contract.md) describes MVC routes, form contracts, service contracts, threshold evaluation contract and ZZXPH2Z behavior.

**Quick start/checkout**: [quickstart.md](Zquickstart.md) captures build/test commands, schema compare/sync, seed verification, backend tests, Playwright UI flow, readiness through ZZXPH0Z, `.env.example` check and closeout.

**Backlog closeout**: After successful implementation, backend/UI tests and Database verification update only the ZZXPH0Z stringin `docs/Feature-Backlog.md` on `[x]` until the final commit. If any blocker remains, the string remains `[ ]`.

**Agent context**: `AGENTS.md` is updated between `<!-- SPECKIT START -->` and `<!-- SPECKIT END -->` on `specs/FB-032-usage-limit-alerts/plan.md`.

## Post-Design Constitution Check

- **Architecture of MVC/Razor**: PASS design uses the existing MVC/Razor/EF Core approach.
- **BRD Product.Name counted**: PASS - usage visibility and threshold warning implemented by BRD US-021/US-022.
- **Feature Backlog item selected**: PASS - `FB-032`.
- **Feature Backlog Closeout Planned**: PASS.
- **Bug Backlog item selected for bugfix**: NOT APPLICABLE.
- **Spec/branch naming complies with FB/FIX rule n**: PASS.
- **Dedicated git branch created for bugfix**: NOT APPLICABLE.
- **Final commit for bugfix scheduled**: NOT APPLICABLE.
- **MVP/US market/out-of-scope checked**: PASS.
- **UI/navigation agreed to plan**: PASS.
- **Visual style of INSPINIA/Bootstrap/Font Awesome saved**: PASS.
- **Portal UI Conventions Complied with**: PASS.
- **UILib examples reviewed for UI/navigation**: PASS - references saved in spec/quickstart.
- **UI tests for UI changes scheduled**: PASS - `Portal.UiTests/FB-032-usage-limit-alerts.cs`.
- **Pre-fix UI reproduction for bugfix executed/planned**: NOT APPLICABLE.
- **Post-fix UI regression scheduled for bugfix**: NOT APPLICABLE.
- **Playwright browser-launch contract saved**: PASS.
- **No accidental complication/distributed components**: PASS.
- **Security/config/data Rules Complied with**: PASS.
- **`.env.example` Updated for New Connections/Integrations**: NOT APPLICABLE – No new settings are added.
- **Database Project: Source of Truth for Schema**: PASS.
- **Business settings/tariffs are stored in the database**: PASS.
- **Schema sync with remote target database planned**: PASS.
- **EF Core Models and Database Project aligned**: PASS.
- **Logging and error handling planned**: PASS.
- **Runtime service debug panel applied correctly**: NOT APPLICABLE.
- **Tests/tests added or scheduled**: PASS.
- **Documentation and specifications in Russian**: PASS.

## Tracking complexity

> Fill in only if there are violations of constitutional review that have been explicitly agreed upon.

| Violation | Why? | Why a simpler option was rejected |
|-----------|--------------|----------------------------------------|
| No. | Not applicable. | Not applicable. |
