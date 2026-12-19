# FIX-085 Default System Prompt from Contact Request

** Branch**: `FIX-085-default-system-prompt-contact-request` | **Date**: 2026-07-26 | ** Specification**: `specs/FIX-085-default-system-prompt-contact-request/spec.md`
**Input data**: owner request to use the current `General - Contact request` system template body as the default System Prompt.

## Summary

Replace the hardcoded default System Prompt with the body currently seeded for `General - Contact request`. Keep create/edit persistence, system template catalog, user templates, Database schema and UI layout unchanged. Add focused UI and backend coverage proving the create page default and seed stay aligned.

## Technical context

**Language/version**: C# / .NET 8
**Basic dependencies**: ASP.NET Core MVC/Razor, EF Core, Identity, Bootstrap Markdown, xUnit, Playwright
**Warehouse**: existing MS SQL catalog seed; no schema changes
**Testing**: focused `Portal.UiTests/FIX-085-default-system-prompt-contact-request.cs` plus focused `Portal.Tests` default/seed tests
**Target platform**: ASP.NET Core MVC Portal
**Type of project**: modular monolith
**Productivity objectives**: no special requirements; static default string only
**Limitations**: no runtime DB lookup for default, no new UI framework/pipeline, no Database/env changes
**Scale/volume**: default prompt constant, focused tests/spec docs

## Constitutional review

- **Architecture of MVC/Razor**: PASS, existing create controller/view flow is reused.
- **BRD Product.Name counted**: PASS, prompt-based chat setup remains MVP.
- **Feature Backlog item selected**: PASS, related `FB-005`, `FB-059`, `FB-060`.
- **Feature Backlog Closeout Planned**: NOT APPLICABLE.
- **Bug Backlog item selected for bugfix**: PASS, `docs/Bug-Backlog.md` item `FIX-085`.
- **Spec/branch naming complies with FB/FIX rule n**: PASS, `FIX-085-default-system-prompt-contact-request`.
- **Dedicated git branch created for bugfix**: PASS, current branch is `FIX-085-default-system-prompt-contact-request`.
- **Final commit for bugfix scheduled**: PASS, `fix(FIX-085): default system prompt contact request`.
- **MVP/US market/out-of-scope checked**: PASS.
- **UI/navigation agreed to plan**: PASS, owner requested exact default source.
- **Visual style of INSPINIA/Bootstrap/Font Awesome saved**: PASS, no visual/layout change.
- **Portal UI Conventions Complied with**: PASS, no tabs/confirmation/notification changes.
- **UILib examples reviewed for UI/navigation**: NOT APPLICABLE, no new UI pattern.
- **UI tests for UI changes scheduled**: PASS, `Portal.UiTests/FIX-085-default-system-prompt-contact-request.cs`.
- **Pre-fix UI reproduction for bugfix executed/planned**: PASS, expected fail on old hardcoded default.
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
specs/FIX-085-default-system-prompt-contact-request/
├── spec.md
├── plan.md
├── quickstart.md
└── tasks.md
```

```text
Portal/Services/Chats/ChatTemplateDefaults.cs
Portal.Tests/Chats/ChatTemplateDefaultsTests.cs
Portal.UiTests/FIX-085-default-system-prompt-contact-request.cs
```

**Decision on structure**: keep behavior in the existing default prompt constant; use tests to guard alignment with the SQL seed.

## Phase 0: Research

- Existing create page initializes `ChatTemplateEditorViewModel.SystemPrompt` from `ChatTemplateDefaults.SystemPrompt`.
- Existing `General - Contact request` body is seeded in `Database/Scripts/SeedSystemPromptTemplates.sql`.
- Existing create/edit POST flows persist the final prompt string and do not persist a selected system template id.
- Decision: update `ChatTemplateDefaults.SystemPrompt` to the exact `General - Contact request` body rather than adding a database lookup to the GET create path.

## Phase 1: Design

**Data model**: no new persisted columns or EF model changes.

**Contracts**:
- `Chat Templates -> Create` defaults to `General - Contact request` body.
- Manual edits still override and persist the final textarea value.
- Catalog seed remains unchanged; tests assert the code default and seed text match.

**Quick start/checkout**: see `quickstart.md`.

**Backlog closeout**: Bug Backlog `FIX-085` closes only after pre/post UI trace, focused tests, build/no-schema/no-env checks and final commit.

**Agent context**: `AGENTS.md` points to this plan while active.
