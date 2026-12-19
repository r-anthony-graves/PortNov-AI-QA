# FIX-086 Empty Create System Prompt

** Branch**: `FIX-086-empty-create-system-prompt` | **Date**: 2026-07-26 | ** Specification**: `specs/FIX-086-empty-create-system-prompt/spec.md`
**Input data**: owner request to remove the default System Prompt from new Chat Template creation.

## Summary

Stop pre-filling `SystemPrompt` on `GET /Chats/Create`. Keep required POST validation, manual/save behavior, system/user template selectors, catalog seed, Database schema and UI layout unchanged. Add focused UI/backend coverage and update the superseded FIX-085 UI regression so the suite reflects the new empty-default decision.

## Technical context

**Language/version**: C# / .NET 8
**Basic dependencies**: ASP.NET Core MVC/Razor, EF Core, Identity, Bootstrap Markdown, xUnit, Playwright
**Warehouse**: existing MS SQL catalog seed; no schema changes
**Testing**: focused `Portal.UiTests/FIX-086-empty-create-system-prompt.cs` plus focused `Portal.Tests` create-default tests
**Target platform**: ASP.NET Core MVC Portal
**Type of project**: modular monolith
**Productivity objectives**: no special requirements; removes a static string assignment from create GET
**Limitations**: no new UI framework/pipeline, no Database/env changes, no prompt body logging
**Scale/volume**: create GET model initialization, focused UI/backend tests/spec docs

## Constitutional review

- **Architecture of MVC/Razor**: PASS, existing create controller/view flow is reused.
- **BRD Product.Name counted**: PASS, prompt-based chat setup remains MVP.
- **Feature Backlog item selected**: PASS, related `FB-005`, `FB-059`, `FB-060`.
- **Feature Backlog Closeout Planned**: NOT APPLICABLE.
- **Bug Backlog item selected for bugfix**: PASS, `docs/Bug-Backlog.md` item `FIX-086`.
- **Spec/branch naming complies with FB/FIX rule n**: PASS, `FIX-086-empty-create-system-prompt`.
- **Dedicated git branch created for bugfix**: PASS, current branch is `FIX-086-empty-create-system-prompt`.
- **Final commit for bugfix scheduled**: PASS, `fix(FIX-086): empty create system prompt`.
- **MVP/US market/out-of-scope checked**: PASS.
- **UI/navigation agreed to plan**: PASS, owner requested empty field.
- **Visual style of INSPINIA/Bootstrap/Font Awesome saved**: PASS, no visual/layout change.
- **Portal UI Conventions Complied with**: PASS, no tabs/confirmation/notification changes.
- **UILib examples reviewed for UI/navigation**: NOT APPLICABLE, no new UI pattern.
- **UI tests for UI changes scheduled**: PASS, `Portal.UiTests/FIX-086-empty-create-system-prompt.cs`.
- **Pre-fix UI reproduction for bugfix executed/planned**: PASS, expected fail on prefilled prompt.
- **Post-fix UI regression scheduled for bugfix**: PASS, same focused UI test should pass.
- **Playwright browser-launch contract saved**: PASS, test uses `UiBrowserLauncher`.
- **No accidental complication/distributed components**: PASS.
- **Security/config/data Rules Complied with**: PASS, no prompt body logging.
- **`.env.example` Updated for New Connections/Integrations**: NOT APPLICABLE.
- **Database Project: Source of Truth for Schema**: NOT APPLICABLE, no schema change.
- **Database project does not include environment-specific SQL security bindings**: NOT APPLICABLE.
- **SSDT/MSBuild check selected correctly**: NOT APPLICABLE, app-only change.
- **Business settings/tariffs are stored in the database**: NOT APPLICABLE.
- **Schema sync with remote target database planned**: NOT APPLICABLE.
- **EF Core Models and Database Project aligned**: NOT APPLICABLE.
- **Logging and error handling planned**: PASS, existing logs unchanged and prompt body not logged.
- **Runtime service debug panel applied correctly**: NOT APPLICABLE.
- **Tests/tests added or scheduled**: PASS.
- **Documentation and specifications in Russian**: PASS.

## Structure of the project

```text
specs/FIX-086-empty-create-system-prompt/
├── spec.md
├── plan.md
├── quickstart.md
└── tasks.md
```

```text
Portal/Controllers/ChatsController.cs
Portal.Tests/Chats/FB059_SystemPromptTemplateCatalogTests.cs
Portal.UiTests/FIX-086-empty-create-system-prompt.cs
Portal.UiTests/FIX-085-default-system-prompt-contact-request.cs
```

**Decision on structure**: remove the create GET assignment in the existing controller; keep template catalog data and prompt constants unchanged for other tests/runtime helpers.

## Phase 0: Research

- Existing create page initializes `ChatTemplateEditorViewModel.SystemPrompt` from `ChatTemplateDefaults.SystemPrompt`.
- `ChatTemplateEditorViewModel.SystemPrompt` defaults to `string.Empty` and remains `[Required]` for POST validation.
- Existing System Templates/User Templates selectors hydrate independently from the textarea default.
- Decision: create `new ChatTemplateEditorViewModel()` without setting `SystemPrompt` on GET Create.

## Phase 1: Design

**Data model**: no new persisted columns or EF model changes.

**Contracts**:
- `Chat Templates -> Create` shows empty `SystemPrompt`.
- POST validation still blocks empty `SystemPrompt`.
- Manual edits and loaded templates still persist as final prompt string.
- Catalog seed remains unchanged and `General - Contact request` remains selectable.

**Quick start/checkout**: see `quickstart.md`.

**Backlog closeout**: Bug Backlog `FIX-086` closes only after pre/post UI trace, focused tests, build/no-schema/no-env checks and final commit.

**Agent context**: `AGENTS.md` points to this plan while active.
