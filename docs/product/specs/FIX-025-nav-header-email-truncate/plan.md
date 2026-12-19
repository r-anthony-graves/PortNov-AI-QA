# Implementation plan: Long email in nav-header

** Branch**: `FIX-025-nav-header-email-truncate` | **Date**: 2026-05-25 | ** Specification**: [spec.md](spec.md)  
**Input data**: specification from `specs/FIX-025-nav-header-email-truncate/spec.md`

## Summary

Correct regression after `FB-039`: a long email in shared sidebar `nav-header` must be displayed according to the `Length > 29 => first 27 chars + "..."` rule.Identity source, dropdown routes or sidebar structure. Verification is performed via pre-fix and post-fixPlaywright UI regression `FIX025`.

## Technical context

**Language/version**: C# / .NET 8  
**Basic dependencies**: ASP.NET Core MVC, Razor Views, ASP.NET Core Identity, Bootstrap/INSPINIA, Playwright .NET  
**Warehouse**: Existing ASP.NET Core Identity data; schema changes not available  
**Testing**: `dotnet build Portal/Portal.csproj --no-restore -v minimal`; `dotnet test Portal.UiTests/Portal.UiTests.csproj --settings Portal.UiTests/portal-ui.local.runsettings --filter FIX025`  
**Target platform**: ASP.NET Core web application  
**Type of project**: ASP.NET Core MVC modular monolith  
**Productivity objectives**: No special requirements; truncation is performed in view at render.  
**Limitations**: Save layout/sidebar/topbar, Identity flow, dropdown contract, no Database/config/logging changes.  
**Scale/volume**: `Portal/Views/Shared/_Navigation.cshtml`, `Portal.UiTests/FIX-025-nav-header-email-truncate.cs`, Bug Backlog/spec artifacts.

## Constitutional review

- **Architecture of MVC/Razor**: The change remains in the shared Razor partial.
- **BRD Product.Name counted**: PASS - account identity cue remains part of the authorized Portal shell.
- **Feature Backlog item selected**: NOT APPLICABLE - bugfix.
- **Feature Backlog Closeout Planned**: NOT APPLICABLE.
- **Bug Backlog item selected for bugfix**: PASS - `FIX-025`, associated with `FB-039`.
- **Spec/branch naming complies with FB/FIX rule n**: PASS - `FIX-025-nav-header-email-truncate`.
- **Dedicated git branch created for bugfix**: PASS is the current branch of `FIX-025-nav-header-email-truncate`.
- **Final commit for bugfix scheduled**: PASS - `fix(FIX-025): nav-header-email-truncate`, only related files.
- **MVP/US market/out-of-scope checked**: PASS.
- **UI/navigation agreed to plan**: PASS - The owner set the exact truncation rule.
- **Visual style of INSPINIA/Bootstrap/Font Awesome saved**: PASS.
- **Portal UI Conventions Complied with**: PASS - existing `_Navigation`.
- **UILib examples reviewed for UI/navigation**: PASS - `UILib/layouts.html`, `UILib/profile.html`, `UILib/profile_2.html`.
- **UI tests for UI changes scheduled**: PASS - `Portal.UiTests/FIX-025-nav-header-email-truncate.cs`.
- **Pre-fix UI reproduction for bugfix executed/planned**: PASS - expected fail before production change.
- **Post-fix UI regression scheduled for bugfix**: PASS is the same filter as `FIX025`.
- **Playwright browser-launch contract saved**: PASS - use `UiBrowserLauncher`.
- **No accidental complication/distributed components**: PASS.
- **Security/config/data Rules Complied with**: PASS.
- **`.env.example` Updated for New Connections/Integrations**: NOT APPLICABLE.
- **Database Project: Source of Truth for Schema**: NOT APPLICABLE.
- **Business settings/tariffs are stored in the database**: NOT APPLICABLE.
- **Schema sync with remote target database planned**: NOT APPLICABLE.
- **EF Core Models and Database Project aligned**: NOT APPLICABLE.
- **Logging and error handling planned**: PASS - no new runtime logs.
- **Runtime service debug panel applied correctly**: NOT APPLICABLE.
- **Tests/tests added or scheduled**: PASS.
- **Documentation and specifications in Russian**: PASS.

## Structure of the project

```text
specs/FIX-025-nav-header-email-truncate/
├── spec.md
├── plan.md
├── quickstart.md
├── contracts/
│   └── nav-header-email-truncate-contract.md
└── tasks.md

Portal/
└── Views/
    └── Shared/
        └── _Navigation.cshtml

Portal.UiTests/
└── FIX-025-nav-header-email-truncate.cs
```

## Phase 0: Research

- Exact truncation rule -> owner-specified: if email length is greater than 29, display first 27 characters plus `...`.
- UI contract -> keep existing `nav-header`/`profile-element` from UILib references.
- Data/schema impact -> none; display-only transformation.

## Phase 1: Design

**Data model**: There are no new entities; existing `IdentityUser.Email` is used.

**Contracts**: [contracts/nav-header-email-truncate-contract.md](contracts/nav-header-email-truncate-contract.md).

**Quick start/checkout**: [quickstart.md] (quickstart.md) records pre/post UI trace, build, readiness and cleanup.

**Backlog closeout**: Bug Backlog `FIX-025` closes after successful checks.

**Agent context**: `AGENTS.md` indicates `specs/FIX-025-nav-header-email-truncate/plan.md`.

## Tracking complexity

There are no violations of the Constitution.
