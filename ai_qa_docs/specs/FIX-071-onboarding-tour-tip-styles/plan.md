# FIX-071 Onboarding tour tip styles

** Branch**: `FIX-071-onboarding-tour-tip-styles` | **Date**: 2026-07-22 | ** Specification**: [spec.md](./spec.md)  
**Input data**: specification from `specs/FIX-071-onboarding-tour-tip-styles/spec.md`

## Summary

Remove from onboarding tour Bootstrap Tour progress UI and target highlight/backdrop. Approach minimum: add FIX UIregression then explicitly disable `showProgressBar`, `showProgressText` and `backdrop` in `Portal/wwwroot/js/portal-onboarding-tour.js`, with a CSS guard in `Portal/wwwroot/css/style.css` only fordefensive suppression/cleanup.Z

## Technical context

**Language/version**: JavaScript, CSS, C# xUnit UI tests on .NET 8.  
**Basic dependencies**: ASP.NET Core MVC/Razor, Bootstrap/INSPINIA, vendored Bootstrap Tour, Microsoft.Playwright.  
**Warehouse**: existing MS SQL onboarding tour state; schema unchanged.  
**Testing**: Playwright xUnit tests in `Portal.UiTests`; focused onboarding backend tests in `Portal.Tests`; app build via `dotnet build Portal/Portal.csproj --no-restore`.  
**Target platform**: authenticated Portal web UI.  
**Type of project**: ASP.NET Core MVC modular monolith.  
**Productivity objectives**: no measurable impact; fewer plugin overlay/progress DOM elements.  
**Limitations**: preserve current tour anchors/content/buttons/state APIs/resources; no new frontend pipeline or plugin upgrade.  
**Scale/volume**: `Portal/wwwroot/js/portal-onboarding-tour.js`, `Portal/wwwroot/css/style.css`, `Portal.UiTests/FIX-071-onboarding-tour-tip-styles.cs`, Spec Kit docs/backlog.

## Constitutional review

- **Architecture of MVC/Razor**: PASS. Only existing static tour adapter/assets and UI tests change.
- **BRD Product.Name counted**: PASS. Onboarding remains part of MVP self-service setup.
- **Feature Backlog item selected**: PASS. Related `FB-067`.
- **Feature Backlog Closeout Planned**: NOT APPLICABLE.
- **Bug Backlog item selected for bugfix**: PASS. `docs/Bug-Backlog.md` item `FIX-071`.
- **Spec/branch naming complies with FB/FIX rule n**: PASS. `FIX-071-onboarding-tour-tip-styles`.
- **Dedicated git branch created for bugfix**: PASS. Current branch `FIX-071-onboarding-tour-tip-styles`.
- **Final commit for bugfix scheduled**: PASS. `fix(FIX-071): onboarding tour tip styles`.
- **MVP/US market/out-of-scope checked**: PASS. Visual polish for existing MVP tour only.
- **UI/navigation agreed to plan**: PASS. Owner explicitly requested no progress bar and no highlighted target.
- **Visual style of INSPINIA/Bootstrap/Font Awesome saved**: PASS. Existing popover/buttons remain.
- **Portal UI Conventions Complied with**: PASS. No tabs/modal/confirmation/notification changes.
- **UILib examples reviewed for UI/navigation**: PASS. `UILib/tour.html`.
- **UI tests for UI changes scheduled**: PASS. `Portal.UiTests/FIX-071-onboarding-tour-tip-styles.cs`.
- **Pre-fix UI reproduction for bugfix executed/planned**: PASS. Expected fail before JS/CSS production fix.
- **Post-fix UI regression scheduled for bugfix**: PASS. Same filter plus adjacent FB-067.
- **Playwright browser-launch contract saved**: PASS. Test will use `UiBrowserLauncher`.
- **No accidental complication/distributed components**: PASS.
- **Security/config/data Rules Complied with**: PASS. No auth/config/data changes.
- **`.env.example` Updated for New Connections/Integrations**: NOT APPLICABLE.
- **Database Project: Source of Truth for Schema**: NOT APPLICABLE; no schema change.
- **Database project does not include environment-specific SQL security bindings**: PASS. None added.
- **SSDT/MSBuild check selected correctly**: PASS. App-only build; SSDT not required.
- **Business settings/tariffs are stored in the database**: NOT APPLICABLE.
- **Schema sync with remote target database planned**: NOT APPLICABLE.
- **EF Core Models and Database Project aligned**: NOT APPLICABLE.
- **Logging and error handling planned**: PASS. Existing logs remain sufficient.
- **Runtime service debug panel applied correctly**: NOT APPLICABLE.
- **Tests/tests added or scheduled**: PASS.
- **Documentation and specifications in Russian**: PASS.

## Structure of the project

```text
specs/FIX-071-onboarding-tour-tip-styles/
├── spec.md
├── plan.md
├── quickstart.md
└── tasks.md

Portal/wwwroot/js/
└── portal-onboarding-tour.js

Portal/wwwroot/css/
└── style.css

Portal.UiTests/
└── FIX-071-onboarding-tour-tip-styles.cs
```

**Decision on structure**: keep visual behavior inside the existing onboarding tour adapter/static CSS and verify through a feature-specific Playwright regression.

## Phase 0: Research

- `UILib/tour.html` uses Bootstrap Tour popovers and per-step `backdrop: true`; Portal copied this pattern for onboarding.
- Vendored Bootstrap Tour defaults include `showProgressBar: true` and `showProgressText: true`, which explains the green progress bar/text unless explicitly disabled.
- Current `portal-onboarding-tour.js` sets `backdrop: true` globally and per step, creating the white highlight/background layer behind the target.
- Existing `FB-067` UI tests already verify button order, state persistence and mobile cleanup; new test should focus on progress/highlight absence without weakening those checks.

## Phase 1: Design

**Data model**: no model/schema changes.

**Contracts**: UI contract only: every onboarding tour popover has no progress UI, and the page has no visible Bootstrap Tour target highlight/background layer while popover is shown. Existing controls and state requests remain unchanged.

**Quick start/checkout**: See [quickstart.md](./quickstart.md).

**Backlog closeout**: Close `FIX-071` in `docs/Bug-Backlog.md` only after pre/post UI trace, focused tests, app build, browser-launch scan, no-schema/no-env checks and final commit.

**Agent context**: not updated; current bugfix is self-contained and the repo-level context remains broader Portal guidance.

## Tracking complexity

| Violation | Why? | Why a simpler option was rejected |
|-----------|--------------|----------------------------------------|
| None | Not applicable | Not applicable |
