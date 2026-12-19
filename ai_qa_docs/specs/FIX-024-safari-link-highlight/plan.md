# Safari link highlight in sidebar profile header

** Branch**: `FIX-024-safari-link-highlight` | **Date**: 2026-05-25 | ** Specification**: `specs/FIX-024-safari-link-highlight/spec.md`
**Input data**: specification from `specs/FIX-024-safari-link-highlight/spec.md`

## Summary

Remove Safari/WebKit blue link-like highlight from logo/brand/ZZXPH0ZZ in sidebar profile header without changing the dropdown structure and existing navigation shell.

## Technical context

**Language/version**: C# / .NET 8  
**Basic dependencies**: ASP.NET Core MVC, Razor Views, Bootstrap/INSPINIA, Font Awesome, Playwright UI tests  
**Warehouse**: MS SQL not affected  
**Testing**: Playwright `Portal.UiTests` via `UiBrowserLauncher`; build ZZXPH2Z  
**Target platform**: ASP.NET Core web application  
**Type of project**: ASP.NET Core MVC modular monolith  
**Productivity objectives**: No special requirements  
**Limitations**: auth/logout/profile/subscription routes, sidebar items, branding assets or frontend pipeline  
**Scale/volume**: scoped CSS fix + UI diagnostic test + Spec Kit tracking docs

## Constitutional review

- **Architecture of MVC/Razor**: PASS is a shared static CSS and UI test.
- **BRD Product.Name counted**: PASS - shared authorized Portal shell.
- **Feature Backlog item selected**: PASS - `FB-035` and shared navigation shell.
- **Feature Backlog Closeout Planned**: NOT APPLICABLE - bugfix.
- **Bug Backlog item selected for bugfix**: PASS - `docs/Bug-Backlog.md` item `FIX-024`.
- **Spec/branch naming complies with FB/FIX rule n**: PASS - `FIX-024-safari-link-highlight`.
- **Dedicated git branch created for bugfix**: PASS - branch created before backlog/spec/tests/code changes.
- **Final commit for bugfix scheduled**: PASS - `fix(FIX-024): safari-link-highlight`.
- **MVP/US market/out-of-scope checked**: PASS - visual polish in MVP Portal.
- **UI/navigation agreed to plan**: PASS - no new navigation; existing profile dropdown preserved.
- **Visual style of INSPINIA/Bootstrap/Font Awesome saved**: PASS.
- **Portal UI Conventions Complied with**: PASS - shared layout/sidebar convention; tabs/dialogs/notifications not applicable.
- **UILib examples reviewed for UI/navigation**: PASS - `UILib/layouts.html`, `UILib/profile.html`, `UILib/profile_2.html`.
- **UI tests for UI changes scheduled**: PASS - `Portal.UiTests/FIX-024-safari-link-highlight.cs`.
- **Pre-fix UI reproduction for bugfix executed/planned**: PASS - deterministic computed-style diagnostic before production CSS.
- **Post-fix UI regression scheduled for bugfix**: PASS.
- **Playwright browser-launch contract saved**: PASS - use `UiBrowserLauncher`.
- **No accidental complication/distributed components**: PASS.
- **Security/config/data Rules Complied with**: PASS - no secrets/config/schema.
- **`.env.example` Updated for New Connections/Integrations**: NOT APPLICABLE.
- **Database Project: Source of Truth for Schema**: NOT APPLICABLE.
- **Business settings/tariffs are stored in the database**: NOT APPLICABLE.
- **Schema sync with remote target database planned**: NOT APPLICABLE.
- **EF Core Models and Database Project aligned**: NOT APPLICABLE.
- **Logging and error handling planned**: PASS - no runtime logging required; UI diagnostic artifact only.
- **Runtime service debug panel applied correctly**: NOT APPLICABLE.
- **Tests/tests added or scheduled**: PASS.
- **Documentation and specifications in Russian**: PASS.

## Structure of the project

### Documentation of this feature

```text
specs/FIX-024-safari-link-highlight/
├── spec.md
├── plan.md
├── quickstart.md
└── tasks.md
```

### Source code from the repository root

```text
Portal/wwwroot/css/style.css
Portal.UiTests/FIX-024-safari-link-highlight.cs
docs/Bug-Backlog.md
AGENTS.md
```

**Decision on structure**: CSS-only production fix in existing global stylesheet because the defect belongs to shared navigation shell; no Razor markup changes expected.

## Phase 0: Research

- Confirm sidebar profile trigger markup in `Portal/Views/Shared/_Navigation.cshtml`.
- Confirm active skin is `skin-2` in `_Layout.cshtml`.
- Review INSPINIA references `UILib/layouts.html`, `UILib/profile.html`, `UILib/profile_2.html`.
- Confirm no Database/config/backend changes are required.

## Phase 1: Design

**Data model**: none.

**Contracts**: Existing sidebar profile dropdown trigger must keep Bootstrap dropdown behavior.

**Quick start/checkout**: see `quickstart.md`; mandatory pre/post UI trace through `Portal.UiTests/FIX-024-safari-link-highlight.cs`.

**Backlog closeout**: Update `docs/Bug-Backlog.md` to `[x]` only after pre/post UI trace and build.

**Agent context**: update `AGENTS.md` plan path to `specs/FIX-024-safari-link-highlight/plan.md`.

## Tracking complexity

No constitution violations.
