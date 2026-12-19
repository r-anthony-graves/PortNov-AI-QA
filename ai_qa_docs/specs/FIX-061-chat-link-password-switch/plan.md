# FIX-061 Chat link password switch

** Branch**: `FIX-061-chat-link-password-switch` | **Date**: 2026-07-07 | ** Specification**: `specs/FIX-061-chat-link-password-switch/spec.md`
**Input data**: owner request for `Chat Templates -> Edit Chat -> Links`.

## Summary

Replace the usual password protection checkboxes in Links tab with INSPINIA custom switch from `UILib/form_advanced.html`, maintaining existing MVC form binding and password-field behavior.

## Technical context

**Language/version**: C# / .NET 8, Razor, JavaScript  
**Basic dependencies**: ASP.NET Core MVC, Razor Views, Bootstrap 4/INSPINIA, Font Awesome, jQuery, Playwright UI tests  
**Warehouse**: MS SQL through existing test seed only; schema does not change  
**Testing**: xUnit, Playwright through `Portal.UiTests/UiBrowserLauncher.cs`; app build through `dotnet build Portal/Portal.csproj --no-restore`  
**Target platform**: ASP.NET Core web application  
**Type of project**: ASP.NET Core MVC modular monolith  
**Productivity objectives**: No measurable runtime impact; markup-only UI fix  
**Limitations**: no new UI framework, no frontend build pipeline, no CSS edit unless existing switch CSS is insufficient, preserve chat link create/update routes  
**Scale/volume**: one UI test, one Razor partial markup fix, docs/backlog closeout

## Constitutional review

- **Architecture of MVC/Razor**: PASS; fix stays in existing Razor partial.
- **BRD Product.Name counted**: PASS; improves owner-facing chat link management.
- **Feature Backlog item selected**: PASS; related item `FB-006`.
- **Feature Backlog Closeout Planned**: NOT APPLICABLE for bugfix.
- **Bug Backlog item selected for bugfix**: PASS; `docs/Bug-Backlog.md` item `FIX-061`.
- **Spec/branch naming complies with FB/FIX rule n**: PASS; `FIX-061-chat-link-password-switch`.
- **Dedicated git branch created for bugfix**: PASS; current branch `FIX-061-chat-link-password-switch`.
- **Final commit for bugfix scheduled**: PASS; `fix(FIX-061): chat link password switch`, stage only FIX-061 files.
- **MVP/US market/out-of-scope checked**: PASS; visual defect repair only.
- **UI/navigation agreed to plan**: PASS; owner explicitly selected `UILib/form_advanced.html` custom switch.
- **Visual style of INSPINIA/Bootstrap/Font Awesome saved**: PASS.
- **Portal UI Conventions Complied with**: PASS; existing tabs/forms retained, no native alert/confirm/notification changes.
- **UILib examples reviewed for UI/navigation**: PASS; `UILib/form_advanced.html`.
- **UI tests for UI changes scheduled**: PASS; `Portal.UiTests/FIX-061-chat-link-password-switch.cs`.
- **Pre-fix UI reproduction for bugfix executed/planned**: PASS; expected fail before production change on missing `.onoffswitch-inner`.
- **Post-fix UI regression scheduled for bugfix**: PASS; same test passes after fix.
- **Playwright browser-launch contract saved**: PASS; test uses `UiBrowserLauncher`.
- **No accidental complication/distributed components**: PASS.
- **Security/config/data Rules Complied with**: PASS; no secret/config/data changes.
- **`.env.example` Updated for New Connections/Integrations**: NOT APPLICABLE.
- **Database Project: Source of Truth for Schema**: NOT APPLICABLE; no schema changes.
- **Database project does not include environment-specific SQL security bindings**: NOT APPLICABLE.
- **SSDT/MSBuild check selected correctly**: NOT APPLICABLE; `Database.sqlproj` not touched.
- **Business settings/tariffs are stored in the database**: NOT APPLICABLE.
- **Schema sync with remote target database planned**: NOT APPLICABLE.
- **EF Core Models and Database Project aligned**: NOT APPLICABLE.
- **Logging and error handling planned**: PASS; no new logs, existing validation remains.
- **Runtime service debug panel applied correctly**: NOT APPLICABLE.
- **Tests/tests added or scheduled**: PASS.
- **Documentation and specifications in Russian**: PASS.

## Structure of the project

### Documentation of this feature

```text
specs/FIX-061-chat-link-password-switch/
├── spec.md
├── plan.md
├── quickstart.md
└── tasks.md
```

### Source code from the repository root

```text
Portal/
└── Views/Chats/_LinksTab.cshtml

Portal.UiTests/
└── FIX-061-chat-link-password-switch.cs
```

**Decision on structure**: Fix touches only Links tab password toggle markup and dedicated Playwright regression. Existing `Portal/wwwroot/css/style.css` already contains `onoffswitch` styles.

## Phase 0: Research

- `UILib/form_advanced.html` custom switch uses `<div class="onoffswitch">`, input `.onoffswitch-checkbox`, label `.onoffswitch-label`, and spans `.onoffswitch-inner`/`.onoffswitch-switch`.
- `Portal/wwwroot/css/style.css` already includes INSPINIA `onoffswitch` CSS; no dependency or CSS copy needed.
- `_LinksTab.cshtml` has two password toggle sites: create form `Password protected` and inline edit link `Password`.

## Phase 1: Design

**Data model**: No data model changes.

**Contracts**: Existing MVC form contract remains unchanged: checked checkbox submits `PasswordProtected=true`; unchecked checkbox submits no value; server-side validation remains in `ChatLinkService`.

**Quick start/checkout**: See `quickstart.md` for readiness, pre-fix UI fail, build, backend/no-op verification and post-fix UI pass.

**Backlog closeout**: Update `docs/Bug-Backlog.md` item `FIX-061` to `[x]` only after pre/post UI trace, build, relevant tests and Database/env no-change checks.

**Agent context**: `AGENTS.md` points at this plan while the bugfix is active.

## Tracking complexity

No constitution violations.
