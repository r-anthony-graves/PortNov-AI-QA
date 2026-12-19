# FIX-069 Usage limit descriptions

** Branch**: `FIX-069-usage-limit-descriptions` | **Date**: 2026-07-22 | ** Specification**: [spec.md](./spec.md)  
**Input data**: specification from `specs/FIX-069-usage-limit-descriptions/spec.md`

## Summary

Align table `Limits` on the `Usage & Limits` page: each line should show a customer-facing name and a briefdescription without a visible technical key. Remove rendering `row.Key` from `Portal/Views/Usage/Index.cshtml`, add canonicalfallback display metadata in `UsageLimitMetadata`, apply fallback descriptions in `UsageLimitOverviewService`, update post-deploy/test display seedd copyand cover with focused backend/UI tests.

## Technical context

**Language/version**: C# / .NET 8, Razor, SQL post-deploy seed.  
**Basic dependencies**: ASP.NET Core MVC, EF Core, Bootstrap/INSPINIA, Font Awesome, Microsoft.Playwright.  
**Warehouse**: MS SQL existing `UsageLimitDisplaySettings`; schema unchanged, post-deploy copy seed updated.  
**Testing**: xUnit backend tests in `Portal.Tests`; Playwright xUnit tests in `Portal.UiTests`; app build via `dotnet build Portal/Portal.csproj --no-restore`.  
**Target platform**: ASP.NET Core Portal.  
**Type of project**: ASP.NET Core MVC modular monolith.  
**Productivity objectives**: no measurable runtime impact; small dictionary lookups for display copy.  
**Limitations**: preserve `/Usage` route, table layout, data attributes, usage/quota calculations, threshold form, active subscriptions, Database schema workflow, no new frontend pipeline.  
**Scale/volume**: `Portal/Views/Usage/Index.cshtml`, `Portal/Services/Usage/UsageLimitMetadata.cs`, `Portal/Services/Usage/UsageLimitOverviewService.cs`, `Database/dbo/PostDeployment/SeedSettings.sql`, focused tests and Spec Kit docs/backlog.

## Constitutional review

- **Architecture of MVC/Razor**: PASS. Existing Razor/service boundaries are preserved.
- **BRD Product.Name counted**: PASS. Usage visibility remains customer-facing MVP account transparency.
- **Feature Backlog item selected**: PASS. Related `FB-032`, with quota semantics from `FB-004` and `FB-040`.
- **Feature Backlog Closeout Planned**: NOT APPLICABLE.
- **Bug Backlog item selected for bugfix**: PASS. `docs/Bug-Backlog.md` item `FIX-069`.
- **Spec/branch naming complies with FB/FIX rule n**: PASS. `FIX-069-usage-limit-descriptions`.
- **Dedicated git branch created for bugfix**: PASS. Current branch `FIX-069-usage-limit-descriptions`.
- **Final commit for bugfix scheduled**: PASS. `fix(FIX-069): usage limit descriptions`.
- **MVP/US market/out-of-scope checked**: PASS. Copy clarity for existing MVP page only.
- **UI/navigation agreed to plan**: PASS. Owner approved the description list before implementation.
- **Visual style of INSPINIA/Bootstrap/Font Awesome saved**: PASS.
- **Portal UI Conventions Complied with**: PASS. Existing forms/notifications unchanged.
- **UILib examples reviewed for UI/navigation**: PASS. `UILib/table_basic.html`, `UILib/metrics.html`.
- **UI tests for UI changes scheduled**: PASS. `Portal.UiTests/FIX-069-usage-limit-descriptions.cs`.
- **Pre-fix UI reproduction for bugfix executed/planned**: PASS. Expected fail before view/metadata production fix.
- **Post-fix UI regression scheduled for bugfix**: PASS. Same filter must pass.
- **Playwright browser-launch contract saved**: PASS. Test will use `UiBrowserLauncher`.
- **No accidental complication/distributed components**: PASS.
- **Security/config/data Rules Complied with**: PASS. No auth/config/PII changes.
- **`.env.example` Updated for New Connections/Integrations**: NOT APPLICABLE.
- **Database Project: Source of Truth for Schema**: PASS. Only post-deploy business copy seed changes; no schema change.
- **Database project does not include environment-specific SQL security bindings**: PASS. None added.
- **SSDT/MSBuild check selected correctly**: PASS. App-only build; Database schema unchanged, SSDT not required.
- **Business settings/tariffs are stored in the database**: PASS. Display metadata remains DB-backed via `UsageLimitDisplaySettings`.
- **Schema sync with remote target database planned**: NOT APPLICABLE.
- **EF Core Models and Database Project aligned**: NOT APPLICABLE; no model/schema changes.
- **Logging and error handling planned**: PASS. Existing diagnostics remain enough.
- **Runtime service debug panel applied correctly**: NOT APPLICABLE.
- **Tests/tests added or scheduled**: PASS.
- **Documentation and specifications in Russian**: PASS.

## Structure of the project

```text
specs/FIX-069-usage-limit-descriptions/
├── spec.md
├── plan.md
├── quickstart.md
└── tasks.md

Portal/Views/Usage/
└── Index.cshtml

Portal/Services/Usage/
├── UsageLimitMetadata.cs
└── UsageLimitOverviewService.cs

Database/dbo/PostDeployment/
└── SeedSettings.sql

Portal.Tests/Usage/
├── UsageLimitOverviewServiceTests.cs
└── UsageLimitTestData.cs

Portal.UiTests/
└── FIX-069-usage-limit-descriptions.cs
```

**Decision on structure**: keep display copy near existing Usage metadata/service logic; keep schema unchanged and update only post-deploy display seed rows.

## Phase 0: Research

- Current `/Usage` Razor view always renders `row.Key` under the display name, which exposes technical quota/capability names to users.
- `UsageLimitDisplaySettings.Description` is optional; `UsageLimitOverviewService` currently leaves `Description` null when the DB setting is absent or lacks a description.
- Post-deploy seed currently includes customer-facing descriptions only for the first six Usage rows (`MonthlyMessages`, `MonthlyChatLinkSends`, `MonthlySmsMessages`, `ActiveChats`, `Attachments`, `SmsSending`).
- Current plan capability seed includes additional keys (`WebhookExport`, `DialogExport`, `EventEmailNotifications`, `EventWebhooks`, `ChatHistory`, `CustomLink`, `ChatBranding`) that can appear on `/Usage` through fallback metadata.
- `UILib/table_basic.html` confirms current striped-table layout remains a good fit; no new UI component is needed.

## Phase 1: Design

**Data model**: no schema/model changes. Existing `UsageLimitDisplaySetting.Description` is used when present; code fallback supplies approved display name/description for known keys and a generic safe description for unknown future keys.

**Contracts**: UI contract only: the `Limit` column shows `DisplayName` and `Description`; technical key remains in `data-quota-key` and is not visible text. Usage calculations, status labels and notification eligibility remain unchanged.

**Quick start/checkout**: See [quickstart.md](./quickstart.md).

**Backlog closeout**: Close `FIX-069` in `docs/Bug-Backlog.md` only after pre/post UI trace, focused backend tests, app build, browser-launch scan, no-schema/no-env checks and final commit.

**Agent context**: `AGENTS.md` points to this plan.

## Tracking complexity

| Violation | Why? | Why a simpler option was rejected |
|-----------|--------------|----------------------------------------|
| None | Not applicable | Not applicable |
