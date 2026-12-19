# FIX-073 Onboarding tour popover polish

** Branch**: `FIX-073-onboarding-tour-popover-polish` | **Date**: 2026-07-23 | ** Specification**: [spec.md](./spec.md)  
**Input data**: specification from `specs/FIX-073-onboarding-tour-popover-polish/spec.md`

## Summary

Correct owner-reported visual/control defects in the existing onboarding tour without changing backend state semantics,including later owner updates to place ZZXPH0ZZ/ZZXPH1ZZ and `OK` on separate rows and spread ZZXPH3ZZ/left/right. left/right. Approach:add/extend Playwright regression that captures the Create-page tour contract, then update local Razor anchors, tourtemplate/click handling, resource-backed opt-out text and CSS.

## Technical context

**Language/version**: JavaScript, CSS, Razor, C# xUnit UI tests on .NET 8.  
**Basic dependencies**: ASP.NET Core MVC/Razor, Bootstrap/INSPINIA, vendored Bootstrap Tour, Microsoft.Playwright.  
**Warehouse**: existing MS SQL onboarding tour state; schema unchanged.  
**Testing**: Playwright xUnit tests in `Portal.UiTests`; focused onboarding backend tests in `Portal.Tests`; app build via `dotnet build Portal/Portal.csproj --no-restore`.  
**Target platform**: authenticated Portal web UI.  
**Type of project**: ASP.NET Core MVC modular monolith.  
**Productivity objectives**: no measurable impact; DOM changes are limited to one popover template and three label anchors.  
**Limitations**: preserve existing tour endpoints, shown-step persistence, resource-backed content and no new frontend pipeline or plugin upgrade.  
**Scale/volume**: `Portal/wwwroot/js/portal-onboarding-tour.js`, `Portal/wwwroot/css/style.css`, `Portal/Views/Chats/_Editor.cshtml`, onboarding resources/tests, Spec Kit docs/backlog.

## Constitutional review

- **Architecture of MVC/Razor**: PASS. Existing view/static tour adapter only.
- **BRD Product.Name counted**: PASS. Onboarding supports MVP self-service setup.
- **Feature Backlog item selected**: PASS. Related `FB-067`.
- **Feature Backlog Closeout Planned**: NOT APPLICABLE for bugfix.
- **Bug Backlog item selected for bugfix**: PASS. `docs/Bug-Backlog.md` item `FIX-073`.
- **Spec/branch naming complies with FB/FIX rule n**: PASS. `FIX-073-onboarding-tour-popover-polish`.
- **Dedicated git branch created for bugfix**: PASS. Current branch `FIX-073-onboarding-tour-popover-polish`.
- **Final commit for bugfix scheduled**: PASS. `fix(FIX-073): onboarding tour popover polish`.
- **MVP/US market/out-of-scope checked**: PASS. UI correctness for existing MVP tour only.
- **UI/navigation agreed to plan**: PASS. Owner explicitly listed five required changes.
- **Visual style of INSPINIA/Bootstrap/Font Awesome saved**: PASS. Existing warning color/link/button style adapted locally.
- **Portal UI Conventions Complied with**: PASS. No tabs/modal/confirmation/notification changes.
- **UILib examples reviewed for UI/navigation**: PASS. `UILib/tour.html`.
- **UI tests for UI changes scheduled**: PASS. `Portal.UiTests/FIX-073-onboarding-tour-popover-polish.cs`.
- **Pre-fix UI reproduction for bugfix executed/planned**: PASS. Expected fail before production fix.
- **Post-fix UI regression scheduled for bugfix**: PASS. Same filter plus adjacent onboarding UI tests.
- **Playwright browser-launch contract saved**: PASS. Test uses `UiBrowserLauncher`.
- **No accidental complication/distributed components**: PASS.
- **Security/config/data Rules Complied with**: PASS. No auth/config/data changes.
- **`.env.example` Updated for New Connections/Integrations**: NOT APPLICABLE.
- **Database Project: Source of Truth for Schema**: NOT APPLICABLE; no schema change.
- **Database project does not include environment-specific SQL security bindings**: PASS. None added.
- **SSDT/MSBuild check selected correctly**: PASS. App-only build; SSDT not required.
- **Business settings/tariffs are stored in the database**: NOT APPLICABLE.
- **Schema sync with remote target database planned**: NOT APPLICABLE.
- **EF Core Models and Database Project aligned**: NOT APPLICABLE.
- **Logging and error handling planned**: PASS. Existing client warnings remain sufficient.
- **Runtime service debug panel applied correctly**: NOT APPLICABLE.
- **Tests/tests added or scheduled**: PASS.
- **Documentation and specifications in Russian**: PASS.

## Structure of the project

```text
specs/FIX-073-onboarding-tour-popover-polish/
├── spec.md
├── plan.md
├── quickstart.md
└── tasks.md

Portal/Views/Chats/
└── _Editor.cshtml

Portal/wwwroot/js/
└── portal-onboarding-tour.js

Portal/wwwroot/css/
└── style.css

Portal/Resources/
└── OnboardingTourResources.resx

Portal.UiTests/
└── FIX-073-onboarding-tour-popover-polish.cs
```

**Decision on structure**: keep behavior in the existing onboarding tour adapter/static CSS and verify through one feature-specific Playwright regression plus adjacent onboarding tests.

## Phase 0: Research

- `UILib/tour.html` demonstrates Bootstrap Tour popovers with multi-step `Prev`/`Next`; Portal keeps this model.
- Current `body.tour-open .tour-backdrop { opacity: .62; }` explains the dark overlay.
- Current Create anchors are on `.form-group`, which positions tips against the full field/control block instead of the visible field title.
- Current popover template renders `End Tour` as a warning button and `OK` as a compact right-side button.
- Bootstrap Tour owns default `Next` click handling. On the last step this can hide the popover without calling Portal's `stopCurrentView()` cleanup path.

## Phase 1: Design

**Data model**: no model/schema changes.

**Contracts**: UI contract only: lighter visible modal backdrop, label anchors, warning opt-out link text from resources, `Prev`/`Next` spread left/right, centered wider `OK` on a separate row, and full cleanup on final `Next`. Existing POST contracts for shown step and end tour remain unchanged.

**Quick start/checkout**: See [quickstart.md](./quickstart.md).

**Backlog closeout**: Close `FIX-073` in `docs/Bug-Backlog.md` only after pre/post UI trace, adjacent tests, backend tests, app build, browser-launch scan, no-schema/no-env checks and final commit.

**Agent context**: not updated; repo-level guidance already covers onboarding/FIX process.

## Tracking complexity

| Violation | Why? | Why a simpler option was rejected |
|-----------|--------------|----------------------------------------|
| None | Not applicable | Not applicable |
