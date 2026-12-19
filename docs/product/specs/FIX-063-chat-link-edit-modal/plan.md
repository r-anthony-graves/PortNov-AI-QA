# Implementation plan: FIX-063 Chat link edit modal

** Branch**: `FIX-063-chat-link-edit-modal` | **Date**: 2026-07-08 | ** Specification**: `specs/FIX-063-chat-link-edit-modal/spec.md`
**Input data**: specification from `specs/FIX-063-chat-link-edit-modal/spec.md`

## Summary

Translate the existing `Edit Link` flow to Bootstrap/INSPINIA modal dialog instead of inline `tr.collapse`, saving the existing form field names.POST route, antiforgery token, password switch behavior, button icon/color and the surrounding Actions grid.

## Technical context

**Language/version**: C# / .NET 8
**Basic dependencies**: ASP.NET Core MVC, Razor Views, EF Core, Identity, Bootstrap/INSPINIA, Font Awesome, Playwright
**Warehouse**: MS SQL via EF Core for existing chat link data; Database project unchanged
**Testing**: xUnit, `Portal.Tests`, `Portal.UiTests` with `UiBrowserLauncher`
**Target platform**: ASP.NET Core web application
**Type of project**: ASP.NET Core MVC modular monolith
**Productivity objectives**: no special runtime performance requirement; modal markup is bounded by number of rendered links
**Limitations**: preserve routes, POST validation, tabs, notification/confirmation conventions, no new frontend dependencies
**Scale/volume**: one Razor partial, one new UI regression, adjacent selector updates, spec/backlog trace

## Constitutional review

- **Architecture of MVC/Razor**: PASS; change stays in Razor partial and existing MVC route.
- **BRD Product.Name counted**: PASS; supports Portal chat link management.
- **Feature Backlog item selected**: PASS; related `FB-006`, already complete.
- **Feature Backlog Closeout Planned**: NOT APPLICABLE for bugfix.
- **Bug Backlog item selected for bugfix**: PASS; `docs/Bug-Backlog.md` item `FIX-063`, open.
- **Spec/branch naming complies with FB/FIX rule n**: PASS; `FIX-063-chat-link-edit-modal`.
- **Dedicated git branch created for bugfix**: PASS; current branch `FIX-063-chat-link-edit-modal`.
- **Final commit for bugfix scheduled**: PASS; `fix(FIX-063): chat-link-edit-modal`, stage only fix-related files.
- **MVP/US market/out-of-scope checked**: PASS; UI defect fix only.
- **UI/navigation agreed to plan**: PASS; owner requested modal dialog.
- **Visual style of INSPINIA/Bootstrap/Font Awesome saved**: PASS; use Bootstrap modal and existing Font Awesome icons.
- **Portal UI Conventions Complied with**: PASS; no native alert/confirm, confirmations unchanged, tabs/notifications unchanged.
- **UILib examples reviewed for UI/navigation**: PASS; `UILib/modal_window.html`, `UILib/form_basic.html`, `UILib/buttons.html`.
- **UI tests for UI changes scheduled**: PASS; `Portal.UiTests/FIX-063-chat-link-edit-modal.cs`.
- **Pre-fix UI reproduction for bugfix executed/planned**: PASS; expected fail before production Razor change.
- **Post-fix UI regression scheduled for bugfix**: PASS; same test plus relevant adjacent checks.
- **Playwright browser-launch contract saved**: PASS; test uses `UiBrowserLauncher`.
- **No accidental complication/distributed components**: PASS; no new controller/service/component.
- **Security/config/data Rules Complied with**: PASS; existing antiforgery and authorization.
- **`.env.example` Updated for New Connections/Integrations**: NOT APPLICABLE.
- **Database Project: Source of Truth for Schema**: NOT APPLICABLE; no schema change.
- **Database project does not include environment-specific SQL security bindings**: PASS; no Database files.
- **SSDT/MSBuild check selected correctly**: NOT APPLICABLE for Database; app-only `dotnet build Portal/Portal.csproj`.
- **Business settings/tariffs are stored in the database**: NOT APPLICABLE.
- **Schema sync with remote target database planned**: NOT APPLICABLE.
- **EF Core Models and Database Project aligned**: NOT APPLICABLE.
- **Logging and error handling planned**: PASS; no new logging required, existing diagnostics suffice.
- **Runtime service debug panel applied correctly**: NOT APPLICABLE.
- **Tests/tests added or scheduled**: PASS.
- **Documentation and specifications in Russian**: PASS.

## Structure of the project

### Documentation of this feature

```text
specs/FIX-063-chat-link-edit-modal/
├── spec.md
├── plan.md
├── quickstart.md
└── tasks.md
```

### Source code from the repository root

```text
Portal/
└── Views/
    └── Chats/
        └── _LinksTab.cshtml

Portal.UiTests/
└── FIX-063-chat-link-edit-modal.cs
```

**Decision on structure**: Razor-only UI change in existing partial; UI regression in Portal.UiTests; no controller/model/database changes.

## Phase 0: Research

- Existing `UpdateLink` form can move from table row into modal because form field names and route tag helpers remain the same.
- Existing `_EditorScripts.cshtml` calls `syncLinkForm($(this).closest('form'))`; modal form remains compatible.
- `UILib/modal_window.html` uses `.modal.inmodal.fade`, `.modal-dialog`, `.modal-content`, `.modal-header`, `.modal-body`, `.modal-footer`; adapt this pattern without demo assets/dependencies.

## Phase 1: Design

**Data model**: no EF/Core or Database changes.

**Contracts**: UI contract changes from `data-toggle="collapse"`/`#edit-link-{id}` to `data-toggle="modal"`/`#edit-link-modal-{id}`; POST contract for `UpdateLink` unchanged.

**Quick start/checkout**: readiness `http://localhost:64921/Chats`; pre/post `Portal.UiTests` filter `FullyQualifiedName~FIX_063_chat_link_edit_modal`; focused `Portal.Tests`; `dotnet build Portal/Portal.csproj --artifacts-path "$env:TEMP\Portal-FIX-063-build-artifacts"`; static checks for no direct `Chromium.LaunchAsync(...)`, no native alert/confirm, no Database/env changes.

**Backlog closeout**: update `docs/Bug-Backlog.md` item `FIX-063` to `[x]` only after pre/post UI trace, relevant tests, build and final commit.

**Agent context**: `AGENTS.md` points to this plan during work.

## Tracking complexity

No constitution violations.
