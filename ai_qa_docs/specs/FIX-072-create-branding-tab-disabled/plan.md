# FIX-072 Create branding tab disabled

** Branch**: `FIX-072-create-branding-tab-disabled` | **Date**: 2026-07-22 | ** Specification**: [spec.md](./spec.md)  
**Input data**: specification from `specs/FIX-072-create-branding-tab-disabled/spec.md`

## Summary

Add `Branding` to an existing disabled-tab contract for unsaved chat template editor. Minimum implementation: UIregression first, then Razor-only editing in `_EditorTabs.cshtml`, without changing branding forms/controllers/schema.

## Technical context

**Language/version**: C# xUnit UI tests on .NET 8, Razor views.  
**Basic dependencies**: ASP.NET Core MVC/Razor, Bootstrap tabs, Microsoft.Playwright.  
**Warehouse**: existing MS SQL only for UI-test login/seed; schema unchanged.  
**Testing**: Playwright xUnit in `Portal.UiTests`, focused backend tests in `Portal.Tests`, app build.  
**Target platform**: authenticated Portal web UI.  
**Type of project**: ASP.NET Core MVC modular monolith.  
**Limitations**: preserve existing `_EditorScripts.cshtml` disabled guard and `FB-065` saved-template branding behavior.

## Constitutional review

- **Architecture of MVC/Razor**: PASS. Existing editor partial changes only.
- **BRD Product.Name counted**: PASS. Chat template setup remains self-service.
- **Feature Backlog item selected**: PASS. Related `FB-065`; prior guard `FIX-054`.
- **Bug Backlog item selected for bugfix**: PASS. `docs/Bug-Backlog.md` item `FIX-072`.
- **Spec/branch naming complies with FB/FIX rule n**: PASS. `FIX-072-create-branding-tab-disabled`.
- **Dedicated git branch created for bugfix**: PASS. Current branch `FIX-072-create-branding-tab-disabled`.
- **Final commit for bugfix scheduled**: PASS. `fix(FIX-072): create branding tab disabled`.
- **UI/navigation agreed to plan**: PASS. Owner requested existing disabled behavior.
- **Portal UI Conventions Complied with**: PASS. No new UI pattern.
- **UI tests for UI changes scheduled**: PASS.
- **Pre-fix UI reproduction for bugfix executed/planned**: PASS.
- **Post-fix UI regression scheduled for bugfix**: PASS.
- **Playwright browser-launch contract saved**: PASS. Test uses `UiBrowserLauncher`.
- **Security/config/data Rules Complied with**: PASS. No auth/config/data behavior change.
- **Database Project: Source of Truth for Schema**: NOT APPLICABLE.
- **Database project does not include environment-specific SQL security bindings**: PASS. None added.
- **Tests/tests added or scheduled**: PASS.
- **Documentation and specifications in Russian**: PASS.

## Structure of the project

```text
specs/FIX-072-create-branding-tab-disabled/
├── spec.md
├── plan.md
├── quickstart.md
└── tasks.md

Portal/Views/Chats/
└── _EditorTabs.cshtml

Portal.UiTests/
└── FIX-072-create-branding-tab-disabled.cs
```

## Phase 0: Research

- `_EditorTabs.cshtml` already calculates `templateSaved`, `additionalTabsDisabled`, `additionalTabsDisabledValue` and `additionalTabClass`.
- Links, Notifications, Events, Calendars and Webhooks use that disabled contract; Branding does not.
- `_EditorScripts.cshtml` already blocks tabs with `data-chat-template-tab-disabled=true`, including query-string activation through `showRequestedChatTemplateTab`.
- Therefore the production fix should only add the missing class/attributes to the Branding tab link.

## Phase 1: Design

**Data model**: no model/schema changes.

**Contracts**: UI contract only: unsaved Branding tab is disabled and cannot become active; saved Branding remains enabled.

**Quick start/checkout**: See [quickstart.md](./quickstart.md).

**Backlog closeout**: Close `FIX-072` only after pre/post UI trace, focused tests, app build, browser-launch scan, no-schema/no-env checks and final commit.

## Tracking complexity

| Violation | Why? | Why a simpler option was rejected |
|-----------|--------------|----------------------------------------|
| None | Not applicable | Not applicable |
