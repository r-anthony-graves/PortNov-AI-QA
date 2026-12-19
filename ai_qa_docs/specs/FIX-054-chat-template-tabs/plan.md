# FIX-054 Chat Template unsaved tabs

** Branch**: `FIX-054-chat-template-tabs` | **Date**: 2026-07-03 | ** Specification**: `specs/FIX-054-chat-template-tabs/spec.md`
**Input data**: owner review of Create/Edit chat template tabs after FB-060 UI work.

## Summary

Consolidate unsaved-template guidance into a single Template-tab alert, disable non-Template tab navigation until the template is saved, and move the main Save/Cancel action row outside the tab pane so it remains visible on every tab.

## Technical context

**Language/version**: C# / .NET 8, Razor Views, browser JavaScript/CSS
**Basic dependencies**: ASP.NET Core MVC, Bootstrap/INSPINIA, Font Awesome, jQuery/Bootstrap tabs already present
**Warehouse**: existing MS SQL schema; no Database changes
**Testing**: Playwright in `Portal.UiTests` through `UiBrowserLauncher`; focused build with `dotnet build Portal/Portal.csproj --no-restore`; relevant `Portal.Tests` filters for Chat Templates
**Target platform**: ASP.NET Core MVC Portal
**Type of project**: modular monolith with Razor views under `Portal/Views`
**Productivity objectives**: no special performance requirements
**Limitations**: no new frontend pipeline, no library changes, no Database/env changes, do not stage unrelated local worktree changes
**Scale/volume**: shared chat template editor tabs partial, editor partial action placement, scoped tab script, tab guard alerts, focused UI test, Spec Kit docs

## Constitutional review

- **Architecture of MVC/Razor**: PASS - changes stay in existing Razor partials and local script.
- **BRD Product.Name counted**: PASS - improves chat template setup UX.
- **Feature Backlog item selected**: PASS - related `FB-060`, base editor `FB-005`.
- **Feature Backlog Closeout Planned**: NOT APPLICABLE.
- **Bug Backlog item selected for bugfix**: PASS - `FIX-054` in `docs/Bug-Backlog.md`.
- **Spec/branch naming complies with FB/FIX rule n**: PASS - `FIX-054-chat-template-tabs`.
- **Dedicated git branch created for bugfix**: PASS - current branch `FIX-054-chat-template-tabs`.
- **Final commit for bugfix scheduled**: PASS - `fix(FIX-054): chat template tabs`, stage only FIX-054 files.
- **MVP/US market/out-of-scope checked**: PASS.
- **UI/navigation agreed to plan**: PASS - owner requested exact copy/behavior.
- **Visual style of INSPINIA/Bootstrap/Font Awesome saved**: PASS.
- **Portal UI Conventions Complied with**: PASS - stable tab hrefs/panes, disabled pre-entity tabs, aligned content, actions use existing button styles.
- **UILib examples reviewed for UI/navigation**: PASS - `UILib/tabs.html`, `UILib/tabs_panels.html`, `UILib/buttons.html`.
- **UI tests for UI changes scheduled**: PASS - `Portal.UiTests/FIX-054-chat-template-tabs.cs`.
- **Pre-fix UI reproduction for bugfix executed/planned**: PASS - expected failing UI test before production fix.
- **Post-fix UI regression scheduled for bugfix**: PASS.
- **Playwright browser-launch contract saved**: PASS - use `UiBrowserLauncher`.
- **No accidental complication/distributed components**: PASS.
- **Security/config/data Rules Complied with**: PASS - global Save uses the existing antiforgery-protected form.
- **`.env.example` Updated for New Connections/Integrations**: NOT APPLICABLE.
- **Database Project: Source of Truth for Schema**: NOT APPLICABLE - no schema changes.
- **Database project does not include environment-specific SQL security bindings**: PASS - FIX-054 will not stage DB security changes.
- **SSDT/MSBuild check selected correctly**: NOT APPLICABLE - Database project unchanged; Portal build is sufficient.
- **Business settings/tariffs are stored in the database**: NOT APPLICABLE.
- **Schema sync with remote target database planned**: NOT APPLICABLE.
- **EF Core Models and Database Project aligned**: NOT APPLICABLE.
- **Logging and error handling planned**: PASS - no logging changes.
- **Runtime service debug panel applied correctly**: NOT APPLICABLE.
- **Tests/tests added or scheduled**: PASS.
- **Documentation and specifications in Russian**: PASS.

## Structure of the project

### Documentation of this feature

```text
specs/FIX-054-chat-template-tabs/
├── spec.md
├── plan.md
├── quickstart.md
└── tasks.md
```

### Source code from the repository root

```text
Portal/Views/Chats/_EditorTabs.cshtml
Portal/Views/Chats/_Editor.cshtml
Portal/Views/Chats/_EditorScripts.cshtml
Portal/Views/Chats/_LinksTab.cshtml
Portal/Views/Chats/_ClientNotificationTemplatesTab.cshtml
Portal/Views/Chats/_EventsTab.cshtml
Portal/Views/Chats/_CalendarsTab.cshtml
Portal/Views/Chats/_WebhooksTab.cshtml
Portal.UiTests/FIX-054-chat-template-tabs.cs
```

**Decision on structure**: keep the tab shell in `_EditorTabs`, keep the main editor form in `_Editor`, and put the shared Save/Cancel action row in `_EditorTabs` with HTML `form` attribute targeting the same template form.

## Phase 0: Research

- `UILib/tabs.html` keeps simple top tabs with stable `href`/pane ids and Bootstrap tab behavior.
- `docs/Portal-UI-Conventions.md` says pre-entity tabs may remain visible while protected controls are disabled; owner request is stricter for this surface: non-Template tab navigation is disabled before save.
- `UILib/buttons.html` supports existing `btn btn-primary` and `btn btn-white` action buttons with Font Awesome icons.

## Phase 1: Design

**Data model**: no model changes.
**Contracts**: markup/behavior only; tab ids/hrefs and query-string names remain unchanged.
**Quick start/checkout**: see `quickstart.md`.
**Backlog closeout**: update `docs/Bug-Backlog.md` to `[x]` after pre/post UI trace, adjacent regression, build/tests and no-schema/no-env checks.
**Agent context**: existing AGENTS instructions remain valid.

## Tracking complexity

| Violation | Why? | Why a simpler option was rejected |
|-----------|--------------|----------------------------------------|
| No. | No. | No. |
