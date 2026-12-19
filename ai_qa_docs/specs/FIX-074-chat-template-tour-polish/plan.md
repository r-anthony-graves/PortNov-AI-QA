# FIX-074 Chat Template edit and onboarding tour follow-up ups

** Branch**: `FIX-074-chat-template-tour-polish` | **Date**: 2026-07-23 | ** Specification**: `specs/FIX-074-chat-template-tour-polish/spec.md`  
**Input data**: specification from `specs/FIX-074-chat-template-tour-polish/spec.md`

## Summary

Fix first-run Chat Template flow with local Razor/JS/CSS/resource edits: Remove conditional required validation for Openingmessage, extend resource-backed onboarding steps/copy, make tour Escape-resistant, add unsaved-tab hover title, clickableLink URL, list Delete button, resource-backed inline help, and remove page-refresh wrapper animation from requestedSections.

## Technical context

**Language/version**: C# / .NET 8  
**Basic dependencies**: ASP.NET Core MVC, Razor Views, EF Core, Identity, Bootstrap/INSPINIA, Font Awesome, Bootstrap Tour local assets, Playwright  
**Warehouse**: existing MS SQL data only; no schema changes  
**Testing**: `dotnet test Portal.Tests`, `dotnet test Portal.UiTests` with `Portal.UiTests/UiBrowserLauncher.cs`  
**Target platform**: ASP.NET Core MVC web app  
**Type of project**: MVC/Razor modular monolith  
**Limitations**: preserve shared layout/sidebar/topbar, Identity, tabs contract, shared confirmation dialog, resource-backed inline help/tour content, no frontend pipeline or Database changes.

## Constitutional review

- **Architecture of MVC/Razor**: PASS - expected changes stay in models/controllers/views/resources/wwwroot/tests.
- **BRD Product.Name counted**: PASS - improves MVP first-chat setup.
- **Feature Backlog item selected**: PASS - related `FB-005`, `FB-006`, `FB-063`, `FB-067`.
- **Feature Backlog Closeout Planned**: NOT APPLICABLE.
- **Bug Backlog item selected for bugfix**: PASS - `docs/Bug-Backlog.md` item `FIX-074`.
- **Spec/branch naming complies with FB/FIX rule n**: PASS - `FIX-074-chat-template-tour-polish`.
- **Dedicated git branch created for bugfix**: PASS - current branch `FIX-074-chat-template-tour-polish`.
- **Final commit for bugfix scheduled**: PASS - `fix(FIX-074): chat template tour polish`.
- **MVP/US market/out-of-scope checked**: PASS.
- **UI/navigation agreed to plan**: PASS - owner supplied exact copy/behavior.
- **Visual style of INSPINIA/Bootstrap/Font Awesome saved**: PASS.
- **Portal UI Conventions Complied with**: PASS - tabs/delete/notifications follow shared patterns.
- **UILib examples reviewed for UI/navigation**: PASS - `UILib/tour.html`, `buttons.html`, `tabs.html`, `table_basic.html`, `modal_window.html`, `notifications.html`, `form_basic.html`.
- **UI tests for UI changes scheduled**: PASS - `Portal.UiTests/FIX-074-chat-template-tour-polish.cs`.
- **Pre-fix UI reproduction for bugfix executed/planned**: PASS - planned before production changes.
- **Post-fix UI regression scheduled for bugfix**: PASS.
- **Playwright browser-launch contract saved**: PASS - use `UiBrowserLauncher.LaunchAsync`.
- **No accidental complication/distributed components**: PASS.
- **Security/config/data Rules Complied with**: PASS.
- **`.env.example` Updated for New Connections/Integrations**: NOT APPLICABLE.
- **Database Project: Source of Truth for Schema**: NOT APPLICABLE - no schema.
- **Database project does not include environment-specific SQL security bindings**: PASS.
- **SSDT/MSBuild check selected correctly**: NOT APPLICABLE - no `.sqlproj` change.
- **Business settings/tariffs are stored in the database**: NOT APPLICABLE.
- **Schema sync with remote target database planned**: NOT APPLICABLE.
- **EF Core Models and Database Project aligned**: NOT APPLICABLE.
- **Logging and error handling planned**: PASS - no new logging needed; existing flows remain diagnostic.
- **Runtime service debug panel applied correctly**: NOT APPLICABLE.
- **Tests/tests added or scheduled**: PASS.
- **Documentation and specifications in Russian**: PASS.

## Structure of the project

```text
specs/FIX-074-chat-template-tour-polish/
├── spec.md
├── plan.md
├── quickstart.md
└── tasks.md

Portal/
├── Controllers/ChatsController.cs
├── Models/Chats/ChatTemplateViewModels.cs
├── Models/InlineHelp/InlineHelpModels.cs
├── Resources/InlineHelpResources.resx
├── Resources/OnboardingTourResources.resx
├── Services/Onboarding/OnboardingTourKeys.cs
├── Views/Chats/*.cshtml
├── Views/{Home,Contacts,Calendars,ChatSessions,DialogExport,Usage}/*.cshtml
├── wwwroot/js/portal-onboarding-tour.js
└── wwwroot/css/style.css

Portal.Tests/
└── focused Chat Template/InlineHelp/Onboarding tests

Portal.UiTests/
└── FIX-074-chat-template-tour-polish.cs
```

**Decision on structure**: make narrow local edits in existing feature files and tests; no new services unless needed by existing pattern.

## Phase 0: Research

- Validation: remove `IValidatableObject` Bot/Opening requirement and update tests/resource copy that mention required opening message.
- Tour: extend `OnboardingTourKeys` page/steps and resx copy; update JS to ignore Escape for tour popovers while preserving inline-help Escape behavior.
- Tabs: add `title`/tooltip-compatible hover copy to disabled tabs, preserving `aria-disabled` and blocked click/query-string behavior.
- Links/Delete: reuse existing `Delete` action, shared confirmation dialog, existing Chat Links URL model.
- Animation: remove `animated fadeInRight` from requested content wrappers, leaving profile dropdown animations alone.

## Phase 1: Design

**Data model**: no schema/model persistence changes.  
**Contracts**: Razor DOM contracts for tour anchors, inline help buttons, disabled-tab title, public link anchors, and delete confirmation.  
**Quick start/checkout**: see `quickstart.md`.  
**Backlog closeout**: close `FIX-074` in `docs/Bug-Backlog.md` only after pre/post evidence, tests, build and no-schema checks.  
**Agent context**: no AGENTS change required; existing instructions already point to FB-067 plan and inline-help guide.

## Tracking complexity

No constitution violations or owner-approved complexity exceptions.
