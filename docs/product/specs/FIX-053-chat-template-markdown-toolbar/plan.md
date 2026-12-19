# FIX-053 Chat Template Markdown toolbar

** Branch**: `FIX-053-chat-template-markdown-toolbar` | **Date**: 2026-06-29 | ** Specification**: `specs/FIX-053-chat-template-markdown-toolbar/spec.md`
**Input data**: owner follow-up after FIX-051/FIX-052 Markdown editor review.

## Summary

Allow the existing Bootstrap-Markdown `Code` command in the System Prompt editor and visually split the toolbar so formatting buttons stay left and `View/Edit` is right-aligned. Keep links/images/quote blocked and preserve markdown-it/DOMPurify/highlight.js preview behavior.

## Technical context

**Language/version**: C# / .NET 8, browser JavaScript/CSS
**Basic dependencies**: ASP.NET Core MVC, Razor Views, Bootstrap/INSPINIA, Font Awesome, Bootstrap-Markdown UI, local markdown-it/DOMPurify/highlight.js from prior fixes
**Warehouse**: existing MS SQL schema; no Database changes
**Testing**: Playwright in `Portal.UiTests` through `UiBrowserLauncher`; focused build with `dotnet build Portal/Portal.csproj --no-restore`
**Target platform**: ASP.NET Core MVC Portal
**Type of project**: modular monolith with static browser assets under `Portal/wwwroot`
**Productivity objectives**: no special performance requirements
**Limitations**: no new frontend pipeline, no library changes, no Database/env changes, do not stage unrelated local `Database/Security/*` changes
**Scale/volume**: Chat Template editor JS/CSS, focused UI test, Spec Kit docs

## Constitutional review

- **Architecture of MVC/Razor**: PASS - existing Razor editor partials and scoped JS/CSS assets.
- **BRD Product.Name counted**: PASS - owner prompt authoring for AI chat setup.
- **Feature Backlog item selected**: PASS - `ZFB-059: Markdown editor and prompt templates for Chat Templates'.
- **Feature Backlog Closeout Planned**: NOT APPLICABLE.
- **Bug Backlog item selected for bugfix**: PASS - `FIX-053` in `docs/Bug-Backlog.md`.
- **Spec/branch naming complies with FB/FIX rule n**: PASS - `FIX-053-chat-template-markdown-toolbar`.
- **Dedicated git branch created for bugfix**: PASS - current branch `FIX-053-chat-template-markdown-toolbar`.
- **Final commit for bugfix scheduled**: PASS - `fix(FIX-053): chat template markdown toolbar`, stage only FIX-053 files.
- **MVP/US market/out-of-scope checked**: PASS.
- **UI/navigation agreed to plan**: PASS - owner requested `Code` button and left/right toolbar alignment.
- **Visual style of INSPINIA/Bootstrap/Font Awesome saved**: PASS.
- **Portal UI Conventions Complied with**: PASS - no new navigation/confirmation/notification pattern.
- **UILib examples reviewed for UI/navigation**: PASS - `UILib/form_markdown.html`, `UILib/form_basic.html`, `UILib/notifications.html`.
- **UI tests for UI changes scheduled**: PASS - `Portal.UiTests/FIX-053-chat-template-markdown-toolbar.cs`.
- **Pre-fix UI reproduction for bugfix executed/planned**: PASS - expected failing UI test before production fix.
- **Post-fix UI regression scheduled for bugfix**: PASS.
- **Playwright browser-launch contract saved**: PASS - use `UiBrowserLauncher`.
- **No accidental complication/distributed components**: PASS.
- **Security/config/data Rules Complied with**: PASS - toolbar-only UI change.
- **`.env.example` Updated for New Connections/Integrations**: NOT APPLICABLE.
- **Database Project: Source of Truth for Schema**: NOT APPLICABLE - no schema changes.
- **Database project does not include environment-specific SQL security bindings**: PASS - FIX-053 will not stage DB security changes.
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
specs/FIX-053-chat-template-markdown-toolbar/
├── spec.md
├── plan.md
├── quickstart.md
└── tasks.md
```

### Source code from the repository root

```text
Portal/wwwroot/js/chat-template-editor.js
Portal/wwwroot/css/style.css
Portal.UiTests/FIX-053-chat-template-markdown-toolbar.cs
```

**Decision on structure**: keep Bootstrap-Markdown as the editor shell; change only local editor initialization and scoped Portal CSS.

## Phase 0: Research

- Bootstrap-Markdown already provides `cmdCode` with `fa fa-code` and `Ctrl+K`.
- Current Portal editor hides `cmdCode` through `blockedButtons` and blocks `Ctrl+K` through `blockedShortcutKeys`.
- Decision: remove only `cmdCode`/`k` from the block lists; keep `cmdUrl`, `cmdImage`, `cmdQuote` and their shortcuts blocked.
- Decision: add a CSS marker class to the `cmdPreview` button's `.btn-group` and right-align that group in `.system-prompt-editor-root .md-header`.

## Phase 1: Design

**Data model**: no model changes.
**Contracts**: client-side toolbar commands only; posted `SystemPrompt` source text remains unchanged.
**Quick start/checkout**: see `quickstart.md`.
**Backlog closeout**: update `docs/Bug-Backlog.md` to `[x]` after pre/post UI trace, adjacent regressions, build and no-schema/no-env checks.
**Agent context**: `AGENTS.md` points to this plan.

## Tracking complexity

| Violation | Why? | Why a simpler option was rejected |
|-----------|--------------|----------------------------------------|
| No. | No. | No. |
