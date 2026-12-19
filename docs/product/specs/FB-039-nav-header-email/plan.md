# Implementation plan: Email of the current user in nav-header

** Branch**: `FB-039-nav-header-email` | **Date**: 2026-05-25 | ** Specification**: [spec.md](spec.md)  
**Input data**: specification from `specs/FB-039-nav-header-email/spec.md`

**Note**: This plan was completed by the `/speckit.plan` team.

## Summary

Replace the literal placeholder `Username` in the shared sidebar `nav-header` with the current authorized ASP.NET Core emailIdentity user. The change is limited to the existing Razor partial `_Navigation.cshtml`: layout, dropdown trigger, points ZZXPH3ZZ/ZZXPH4ZZ/ASP.NET.CSS, routes and profile data are not changed. This is done through a feature-specific Playwright UI test.enters under the test user, checks rendered email, the absence of `Username` and retention of dropdown behavior.

## Technical context

**Language/version**: C# / .NET 8  
**Basic dependencies**: ASP.NET Core MVC, Razor Views, ASP.NET Core Identity, Bootstrap/INSPINIA, Font Awesome, Playwright .NET  
**Warehouse**: existing ASP.NET Core Identity data; no new business data, Database schema changes or EF migrations  
**Testing**: Playwright.NET in `Portal.UiTests` via common `UiBrowserLauncher`; `dotnet build Portal/Portal.csproj --no-restore -v minimal`; focused `dotnet test` for `Portal.UiTests`Z  
**Target platform**: ASP.NET Core web application  
**Type of project**: ASP.NET Core MVC modular monolith  
**Productivity objectives**: No special requirements; rendering shared navigation should not add a noticeable delay to a regular page load  
**Limitations**: Save route `{controller=Home}/{action=Main}/{id?}`, layout/sidebar/topbar, Bootstrap dropdown contract, Identity flow, existing profile/subscription/logout routes, no Database project changes, no new env/config variables  
**Scale/volume**: One shared Razor partial, one feature-specific Playwright UI test, Feature Backlog closeout

## Constitutional review

GATE: must pass to Phase 0 research. Repeat after Phase 1 design. *

- **Architecture of MVC/Razor**: PASS - the change remains in `Portal/Views/Shared/_Navigation.cshtml`.
- **BRD Product.Name counted**: PASS spec refers to BRD 4, 5.1 and 6.1 for an authorized Portal account shell.
- **Feature Backlog item selected**: PASS - `docs/Feature-Backlog.md`, `ZFB-039: Email of the current user in nav-header'.
- **Feature Backlog Closeout Planned**: PASS – After successful implementation, `FB-039` should be upgraded from `[ ]` to `[x]` to final commit.
- **Bug Backlog item selected for bugfix**: NOT APPLICABLE - backlog feature, not `FIX-XXX`.
- **Spec/branch naming complies with FB/FIX rule n**: PASS - branch and spec directory: `FB-039-nav-header-email`.
- **Dedicated git branch created for bugfix**: NOT APPLICABLE.
- **Final commit for bugfix scheduled**: NOT APPLICABLE.
- **MVP/US market/out-of-scope checked**: PASS is fixed by account identity cue in MVP Portal; team accounts, email change flow and profile page changes out of scope.
- **UI/navigation agreed to plan**: PASS spec captures the existing sidebar profile header, without new navigation alternatives.
- **Visual style of INSPINIA/Bootstrap/Font Awesome saved**: PASS - existing ZZXPH0ZZ/ZZXPH1ZZ markup is saved.
- **Portal UI Conventions Complied with**: PASS - used by shared `_Navigation`; tabs/confirmation dialog/notifications is not applicable.
- **UILib examples reviewed for UI/navigation**: PASS - `UILib/layouts.html`, `UILib/profile.html`, `UILib/profile_2.html`.
- **UI tests for UI changes scheduled**: PASS - add `Portal.UiTests/FB-039-nav-header-email.cs`; readiness check `GET http://localhost:64921/Chats`; run through compose if necessary.
- **Pre-fix UI reproduction for bugfix executed/planned**: NOT APPLICABLE.
- **Post-fix UI regression scheduled for bugfix**: NOT APPLICABLE.
- **Playwright browser-launch contract saved**: PASS test features must use `Portal.UiTests/UiBrowserLauncher.cs`, without direct `playwright.Chromium.LaunchAsync(...)`.
- **No accidental complication/distributed components**: There are no services, APIs, queues, provider integration or new storage layers.
- **Security/config/data Rules Complied with**: PASS - email is taken only from the current authenticated Identity context; other accounts are not displayed.
- **`.env.example` Updated for New Connections/Integrations**: NOT APPLICABLE – No new connections, secrets or env variables.
- **Database Project: Source of Truth for Schema**: NOT APPLICABLE - schema changes are missing.
- **Business settings/tariffs are stored in the database**: NOT APPLICABLE – No new business settings.
- **Schema sync with remote target database planned**: NOT APPLICABLE - schema diff is missing.
- **EF Core Models and Database Project aligned**: NOT APPLICABLE - EF models do not change.
- **Logging and error handling planned**: Runtime logging is not required; UI-test diagnostics should avoid unnecessary PII.
- **Runtime service debug panel applied correctly**: NOT APPLICABLE - Extended runtime debug/logging is not used.
- **Tests/tests added or scheduled**: PASS - build and focused Playwright UI test scheduled.
- **Documentation and specifications in Russian**: PASS - feature docs in Russian, technical identifiers in English.

## Structure of the project

### Documentation of this feature

```text
specs/FB-039-nav-header-email/
├── spec.md
├── plan.md
├── research.md
├── data-model.md
├── quickstart.md
├── contracts/
│   └── nav-header-email-contract.md
└── tasks.md
```

### Source code from the repository root

```text
Portal/
└── Views/
    └── Shared/
        └── _Navigation.cshtml

Portal.UiTests/
└── FB-039-nav-header-email.cs

docs/
└── Feature-Backlog.md
```

**Decision on structure**: production change is limited to shared Razor partial because the identity label is located insidebar. New controller/service/model is not needed: the displayed value already belongs to the current ASP.NET Core Identity principal/user.`Portal.UiTests/FB-039-nav-header-email.cs` is a feature-specific UI regression for shared navigation shell. `docs/Feature-Backlog.md` is updated only at closeout.after implementation and inspections.

## Phase 0: Research

- Identity email source for shared Razor navigation -> solution is fixed in [research.md] (research.md).
- Sidebar UI/navigation contract -> the solution is fixed in [research.md] (research.md).
- UI-test strategy and browser launch contract -> the solution is fixed in [research.md] (research.md).
- Data/schema impact -> solution is fixed in [research.md] (research.md).

## Phase 1: Design

**Data model**: [data-model.md](Zdata-model.md) captures that there are no new entities; the existing `IdentityUser.Email` of the current authenticated user with fallback on authenticated identity name is used.

**Contracts**: [contracts/nav-header-email-contract.md] (contracts/nav-header-email-contract.md) describes a UI contract for sidebar profile header: rendered email, no `Username`, saved dropdown behavior and routes.

**Quick start/checkout**: [quickstart.md](Zquickstart.md) describes build, focused UI test `FB039`, readiness check on `http://localhost:64921/Chats`, compose startup fallback, absence of `.env.example` and Database checks.

**Backlog closeout**: After successful implementation and validation, update ZZXPH0Z item `FB-039` with `[ ]` on `[x]` to `[x]`If closing is not possible, leave `[ ]` and fix the blocker/residual risk.

**Agent context**: `AGENTS.md` is updated between `<!-- SPECKIT START -->` and `<!-- SPECKIT END -->` to indicate `specs/FB-039-nav-header-email/plan.md`.

## Review of the Constitution after Design

- **Architecture of MVC/Razor**: PASS design holds the change to shared Razor navigation.
- **BRD Product.Name counted**: PASS - account identity cue does not extend the BRD scope.
- **Feature Backlog item selected**: PASS - `FB-039`.
- **Feature Backlog Closeout Planned**: PASS - Closeout gate locked.
- **Bug Backlog item selected for bugfix**: NOT APPLICABLE.
- **Spec/branch naming complies with FB/FIX rule n**: PASS - `FB-039-nav-header-email`.
- **Dedicated git branch created for bugfix**: NOT APPLICABLE.
- **Final commit for bugfix scheduled**: NOT APPLICABLE.
- **MVP/US market/out-of-scope checked**: PASS.
- **UI/navigation agreed to plan**: PASS - no unresolved UI alternatives.
- **Visual style of INSPINIA/Bootstrap/Font Awesome saved**: PASS.
- **Portal UI Conventions Complied with**: PASS.
- **UILib examples reviewed for UI/navigation**: PASS - `UILib/layouts.html`, `UILib/profile.html`, `UILib/profile_2.html`.
- **UI tests for UI changes scheduled**: PASS - `Portal.UiTests/FB-039-nav-header-email.cs`.
- **Pre-fix UI reproduction for bugfix executed/planned**: NOT APPLICABLE.
- **Post-fix UI regression scheduled for bugfix**: NOT APPLICABLE.
- **Playwright browser-launch contract saved**: PASS.
- **No accidental complication/distributed components**: PASS.
- **Security/config/data Rules Complied with**: PASS.
- **`.env.example` Updated for New Connections/Integrations**: NOT APPLICABLE.
- **Database Project: Source of Truth for Schema**: NOT APPLICABLE.
- **Business settings/tariffs are stored in the database**: NOT APPLICABLE.
- **Schema sync with remote target database planned**: NOT APPLICABLE.
- **EF Core Models and Database Project aligned**: NOT APPLICABLE.
- **Logging and error handling planned**: PASS.
- **Runtime service debug panel applied correctly**: NOT APPLICABLE.
- **Tests/tests added or scheduled**: PASS.
- **Documentation and specifications in Russian**: PASS.

## Tracking complexity

There are no violations of the Constitution.

| Violation | Why? | Why a simpler option was rejected |
|-----------|--------------|----------------------------------------|
