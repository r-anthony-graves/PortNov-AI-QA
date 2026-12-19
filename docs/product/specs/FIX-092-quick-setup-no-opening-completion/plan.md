# FIX-092 Quick Setup no opening/completion messages

** Branch**: `FIX-092-quick-setup-no-opening-completion` | **Date**: 2026-08-14 | ** Specification**: `specs/FIX-092-quick-setup-no-opening-completion/spec.md`  
**Input data**: specification from `specs/FIX-092-quick-setup-no-opening-completion/spec.md`

## Summary

Quick Setup must stop populating `ChatTemplate.OpeningMessage` and `ChatTemplate.CompletionMessage` for templates it creates with `DialogInitiator=Bot`. The fix will normalize selected-template drafts, parsed custom-description drafts and finalizer persistence while preserving the main Chat Templates editor and default public-link behavior.

## Technical context

**Language/version**: C# / .NET 8  
**Basic dependencies**: ASP.NET Core MVC, Razor Views, EF Core, Identity, Serilog, Bootstrap/INSPINIA, Font Awesome, Playwright UI tests  
**Warehouse**: MS SQL through EF Core; no schema change  
**Testing**: xUnit/FluentAssertions in `Portal.Tests`, Playwright in `Portal.UiTests`  
**Target platform**: ASP.NET Core web application  
**Type of project**: ASP.NET Core MVC modular monolith  
**Productivity objectives**: no special performance goals  
**Limitations**: preserve Quick Setup selected/custom flow, public link defaults, `Chat Templates` editor behavior, current Database-project workflow  
**Scale/volume**: small Quick Setup normalization and focused regression tests

## Constitutional review

- **Architecture of MVC/Razor**: PASS; service-layer normalization only, UI route unchanged.
- **BRD Product.Name counted**: PASS; fixes MVP Quick Setup generated template quality.
- **Feature Backlog item selected**: PASS; related `FB-071`.
- **Feature Backlog Closeout Planned**: NOT APPLICABLE for bugfix.
- **Bug Backlog item selected for bugfix**: PASS; `docs/Bug-Backlog.md` item `FIX-092`.
- **Spec/branch naming complies with FB/FIX rule n**: PASS; `FIX-092-quick-setup-no-opening-completion`.
- **Dedicated git branch created for bugfix**: PASS; current branch is `FIX-092-quick-setup-no-opening-completion`.
- **Final commit for bugfix scheduled**: PASS; `fix(FIX-092): quick setup no opening completion`.
- **MVP/US market/out-of-scope checked**: PASS; in-scope data-quality correction.
- **UI/navigation agreed to plan**: PASS; no visual/navigation change.
- **Visual style of INSPINIA/Bootstrap/Font Awesome saved**: PASS; no visual style change.
- **Portal UI Conventions Complied with**: NOT APPLICABLE; no tabs/modals/notifications change.
- **UILib examples reviewed for UI/navigation**: PASS; `UILib/chat_view.html` remains the existing Quick Setup reference, no UI delta.
- **UI tests for UI changes scheduled**: PASS; focused bugfix UI trace in `Portal.UiTests/FIX-092-quick-setup-no-opening-completion.cs`.
- **Pre-fix UI reproduction for bugfix executed/planned**: PASS; same test expected to fail before production fix.
- **Post-fix UI regression scheduled for bugfix**: PASS; rerun same focused test.
- **Playwright browser-launch contract saved**: PASS; new test uses `UiBrowserLauncher`.
- **No accidental complication/distributed components**: PASS; no new components.
- **Security/config/data Rules Complied with**: PASS; no auth/config changes.
- **`.env.example` Updated for New Connections/Integrations**: NOT APPLICABLE.
- **Database Project: Source of Truth for Schema**: NOT APPLICABLE; no schema change.
- **Database project does not include environment-specific SQL security bindings**: NOT APPLICABLE.
- **SSDT/MSBuild check selected correctly**: NOT APPLICABLE for schema; app/UI project builds are sufficient.
- **Business settings/tariffs are stored in the database**: NOT APPLICABLE.
- **Schema sync with remote target database planned**: NOT APPLICABLE.
- **EF Core Models and Database Project aligned**: NOT APPLICABLE.
- **Logging and error handling planned**: PASS; existing logs remain sufficient.
- **Runtime service debug panel applied correctly**: NOT APPLICABLE.
- **Tests/tests added or scheduled**: PASS.
- **Documentation and specifications in Russian**: PASS.

## Structure of the project

### Documentation of this feature

```text
specs/FIX-092-quick-setup-no-opening-completion/
├── spec.md
├── plan.md
├── quickstart.md
└── tasks.md
```

### Source code from the repository root

```text
Portal/
└── Services/QuickSetup/
    ├── QuickSetupAgentOrchestrator.cs
    ├── QuickSetupAgentResponseParser.cs
    └── QuickSetupArtifactFinalizer.cs

Portal.Tests/
└── QuickSetup/

Portal.UiTests/
└── FIX-092-quick-setup-no-opening-completion.cs
```

**Decision on structure**: reuse existing Quick Setup service boundaries and focused test projects.

## Phase 0: Research

- Existing selected-template flow creates generated strings in `BuildSelectedTemplateDraft`.
- Existing parser accepts model-provided `openingMessage`/`completionMessage` for custom-description drafts.
- Finalizer creates `ChatTemplate` from serialized draft; finalizer must normalize too to handle stale draft JSON.
- `LinkMessageTemplates` are email/SMS send-link templates and are out of scope.

## Phase 1: Design

**Data model**: no model/schema changes; normalize values before existing `ActiveChatTemplateCreateRequest`.

**Contracts**: Quick Setup-created Bot templates persist null opening/completion fields; main Chat Templates editor contract unchanged.

**Quick start/checkout**: see `quickstart.md` for pre/post UI trace, focused backend tests, builds, no-schema/no-env checks and browser-launch scan.

**Backlog closeout**: not applicable for `FB-071`; close `FIX-092` in Bug Backlog after successful checks.

**Agent context**: `AGENTS.md` pointer updated to this FIX plan.

## Tracking complexity

No constitutional violations.
