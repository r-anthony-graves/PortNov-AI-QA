# FIX-084 Chat Template tour template tips

** Branch**: `FIX-084-chat-template-tour-template-tips` | **Date**: 2026-07-25 | ** Specification**: `specs/FIX-084-chat-template-tour-template-tips/spec.md`  
**Input data**: owner request to add system templates and user templates tour tips before current Save tour tip in Chat Templates.

## Summary

Add two resource-backed onboarding tour steps on the Chat Template Create page before the existing Save step. Reuse the current Bootstrap Tour implementation, existing form layout, and shown-step persistence; only add stable anchors, step definitions/resources and tests.

## Technical context

**Language/version**: C# / .NET 8  
**Basic dependencies**: ASP.NET Core MVC/Razor, EF Core, Identity, Bootstrap Tour, xUnit, Playwright  
**Warehouse**: existing MS SQL onboarding state; no schema changes  
**Testing**: focused `Portal.UiTests/FIX-084-chat-template-tour-template-tips.cs` plus focused `Portal.Tests` onboarding/resource tests  
**Target platform**: ASP.NET Core MVC Portal  
**Type of project**: modular monolith  
**Productivity objectives**: no special requirements; two extra in-memory step definitions/resources  
**Limitations**: no new UI framework/pipeline, no Database/env changes, preserve existing tour controls/styles  
**Scale/volume**: onboarding keys/resources, Chat Template editor anchors, focused tests/spec docs

## Constitutional review

- **Architecture of MVC/Razor**: PASS, existing Razor editor and onboarding service are extended.
- **BRD Product.Name counted**: PASS, guided Chat Template setup remains MVP onboarding.
- **Feature Backlog item selected**: PASS, related `FB-060` and `FB-067`.
- **Feature Backlog Closeout Planned**: NOT APPLICABLE.
- **Bug Backlog item selected for bugfix**: PASS, `docs/Bug-Backlog.md` item `FIX-084`.
- **Spec/branch naming complies with FB/FIX rule n**: PASS, `FIX-084-chat-template-tour-template-tips`.
- **Dedicated git branch created for bugfix**: PASS, current branch is `FIX-084-chat-template-tour-template-tips`.
- **Final commit for bugfix scheduled**: PASS, `fix(FIX-084): chat template tour template tips`.
- **MVP/US market/out-of-scope checked**: PASS.
- **UI/navigation agreed to plan**: PASS, owner requested exact insertion point before Save tip.
- **Visual style of INSPINIA/Bootstrap/Font Awesome saved**: PASS, existing tour popover and form layout are reused.
- **Portal UI Conventions Complied with**: PASS, no tabs/confirmation/notification changes.
- **UILib examples reviewed for UI/navigation**: PASS, `UILib/tour.html`.
- **UI tests for UI changes scheduled**: PASS, `Portal.UiTests/FIX-084-chat-template-tour-template-tips.cs`.
- **Pre-fix UI reproduction for bugfix executed/planned**: PASS, expected fail on missing template tips.
- **Post-fix UI regression scheduled for bugfix**: PASS, same focused UI test should pass.
- **Playwright browser-launch contract saved**: PASS, test uses `UiBrowserLauncher`.
- **No accidental complication/distributed components**: PASS.
- **Security/config/data Rules Complied with**: PASS.
- **`.env.example` Updated for New Connections/Integrations**: NOT APPLICABLE.
- **Database Project: Source of Truth for Schema**: NOT APPLICABLE, no schema change.
- **Database project does not include environment-specific SQL security bindings**: NOT APPLICABLE.
- **SSDT/MSBuild check selected correctly**: NOT APPLICABLE, app-only change.
- **Business settings/tariffs are stored in the database**: NOT APPLICABLE.
- **Schema sync with remote target database planned**: NOT APPLICABLE.
- **EF Core Models and Database Project aligned**: NOT APPLICABLE.
- **Logging and error handling planned**: PASS, existing missing-resource diagnostics remain sufficient.
- **Runtime service debug panel applied correctly**: NOT APPLICABLE.
- **Tests/tests added or scheduled**: PASS.
- **Documentation and specifications in Russian**: PASS.

## Structure of the project

```text
specs/FIX-084-chat-template-tour-template-tips/
├── spec.md
├── plan.md
├── quickstart.md
└── tasks.md
```

```text
Portal/Services/Onboarding/OnboardingTourKeys.cs
Portal/Resources/OnboardingTourResources.resx
Portal/Views/Chats/_Editor.cshtml
Portal.Tests/
Portal.UiTests/FIX-084-chat-template-tour-template-tips.cs
```

**Decision on structure**: keep the change in existing onboarding key/resource and Chat Template editor files; add focused UI coverage in the FIX-specific test file.

## Phase 0: Research

- Existing create-page tour steps are defined in `OnboardingTourKeys` as `title`, `bot-initiator`, `save-template`.
- Existing text is resource-backed through `OnboardingTourResources.resx`.
- Existing editor labels do not expose anchors for the system/prompt template and user template sections.
- Decision: add step keys `system-templates` and `user-templates`, anchor them to label rows in `_Editor.cshtml`, place both `bottom`, and keep Save tip unchanged.

## Phase 1: Design

**Data model**: no new persisted columns; existing step state stores additional step keys as strings.

**Contracts**:
- `ChatTemplateCreate` page pending steps appear in this order: `title`, `bot-initiator`, `system-templates`, `user-templates`, `save-template`.
- New resources must be present; missing resources remain fail-closed via existing service behavior.
- New anchors use existing `data-onboarding-tour-anchor` selector contract.

**Quick start/checkout**: see `quickstart.md`.

**Backlog closeout**: Bug Backlog `FIX-084` closes only after pre/post UI trace, focused tests, build/no-schema/no-env checks and final commit.

**Agent context**: update `AGENTS.md` to reference this plan while active.
