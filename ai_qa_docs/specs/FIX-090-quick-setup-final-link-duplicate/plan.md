# FIX-090 Quick Setup final link duplicate

** Branch**: `FIX-090-quick-setup-final-link-duplicate` | **Date**: 2026-08-14 | ** Specification**: [spec.md](./spec.md)  
**Input data**: specification from `specs/FIX-090-quick-setup-final-link-duplicate/spec.md`

## Summary

Fix rendering of successful Quick Setup termination: when the backend response contains `FinalLink` message and `publicUrl`,frontend should show one Agent message with a clickable link, not add a second fallback message.

## Technical context

**Language/version**: C# / .NET 8, JavaScript  
**Basic dependencies**: ASP.NET Core MVC, Razor Views, EF Core, Identity, Bootstrap/INSPINIA, Font Awesome, Playwright  
**Warehouse**: existing MS SQL tables; no Database schema change planned  
**Testing**: Playwright/xUnit in `Portal.UiTests`; focused app/UI builds  
**Target platform**: ASP.NET Core web application  
**Type of project**: ASP.NET Core MVC modular monolith  
**Productivity objectives**: no special performance goals; client-side response application remains O(number of returned messages)  
**Limitations**: keep Quick Setup response contract, no new frontend pipeline, no backend artifact creation changes  
**Scale/volume**: Quick Setup JS rendering plus focused UI test and FIX docs/backlog

## Constitutional review

- **Architecture of MVC/Razor**: PASS. The fix stays in the existing Quick Setup vertical slice.
- **BRD Product.Name counted**: PASS. Supports MVP chat setup and public link creation.
- **Feature Backlog item selected**: NOT APPLICABLE for bugfix; related item `FB-071`.
- **Feature Backlog Closeout Planned**: NOT APPLICABLE.
- **Bug Backlog item selected for bugfix**: PASS. `docs/Bug-Backlog.md` item `FIX-090`, related `FB-071`.
- **Spec/branch naming complies with FB/FIX rule n**: PASS. `FIX-090-quick-setup-final-link-duplicate`.
- **Dedicated git branch created for bugfix**: PASS. Current branch `FIX-090-quick-setup-final-link-duplicate`.
- **Final commit for bugfix scheduled**: PASS. `fix(FIX-090): quick setup final link duplicate`, stage only FIX-090 files.
- **MVP/US market/out-of-scope checked**: PASS.
- **UI/navigation agreed to plan**: PASS. Owner reported exact duplicate-message defect; no alternative UI decision is needed.
- **Visual style of INSPINIA/Bootstrap/Font Awesome saved**: PASS.
- **Portal UI Conventions Complied with**: PASS. No shared modal/tab/notification pattern changes.
- **UILib examples reviewed for UI/navigation**: PASS. `UILib/chat_view.html` for chat transcript behavior; existing Quick Setup styling reused.
- **UI tests for UI changes scheduled**: PASS. `Portal.UiTests/FIX-090-quick-setup-final-link-duplicate.cs`.
- **Pre-fix UI reproduction for bugfix executed/planned**: PASS. Focused UI test expected to fail before production fix.
- **Post-fix UI regression scheduled for bugfix**: PASS. Same focused test must pass after fix.
- **Playwright browser-launch contract saved**: PASS. New test uses `UiBrowserLauncher`.
- **No accidental complication/distributed components**: PASS.
- **Security/config/data Rules Complied with**: PASS.
- **`.env.example` Updated for New Connections/Integrations**: NOT APPLICABLE.
- **Database Project: Source of Truth for Schema**: NOT APPLICABLE; no schema change.
- **Database project does not include environment-specific SQL security bindings**: NOT APPLICABLE; no DB project change planned.
- **SSDT/MSBuild check selected correctly**: NOT APPLICABLE unless implementation unexpectedly touches Database/full solution; use app build for app-only fix.
- **Business settings/tariffs are stored in the database**: NOT APPLICABLE.
- **Schema sync with remote target database planned**: NOT APPLICABLE.
- **EF Core Models and Database Project aligned**: NOT APPLICABLE; no schema change.
- **Logging and error handling planned**: PASS. Existing logging remains sufficient for client rendering fix.
- **Runtime service debug panel applied correctly**: NOT APPLICABLE.
- **Tests/tests added or scheduled**: PASS.
- **Documentation and specifications in Russian**: PASS.

## Structure of the project

### Documentation of this feature

```text
specs/FIX-090-quick-setup-final-link-duplicate/
├── spec.md
├── plan.md
├── quickstart.md
└── tasks.md
```

### Source code from the repository root

```text
Portal/
└── wwwroot/
    └── js/quick-setup.js

Portal.UiTests/
└── FIX-090-quick-setup-final-link-duplicate.cs
```

**Decision on structure**: keep backend response/finalizer untouched and fix only the Quick Setup client renderer; add one dedicated UI regression.

## Phase 0: Research

- `QuickSetupArtifactFinalizer.CompletedResponse` intentionally returns both `PublicUrl` and one `FinalLink` message.
- `quick-setup.js applyResponse` currently renders every `response.messages` item and then always calls `appendPublicUrl(response.publicUrl)`, which creates the duplicate visible Agent message.
- The smallest safe fix is to render `FinalLink` message bodies with a clickable URL and suppress `appendPublicUrl` when any final-link message was rendered.

## Phase 1: Design

**Data model**: no data model or schema change.

**Contracts**: frontend response handling changes only: `FinalLink` message wins; `publicUrl` remains a fallback when no `FinalLink` message exists.

**Quick start/checkout**: `quickstart.md` records pre-fix UI fail, app/UI test builds, post-fix UI pass, browser-launch scan, no-schema/no-env checks and final commit hash/blocker.

**Backlog closeout**: close `FIX-090` in `docs/Bug-Backlog.md` only after pre/post UI trace, app/UI builds, no-schema/no-env checks and final commit.

**Agent context**: update `AGENTS.md` between `<!-- SPECKIT START -->` and `<!-- SPECKIT END -->`.
