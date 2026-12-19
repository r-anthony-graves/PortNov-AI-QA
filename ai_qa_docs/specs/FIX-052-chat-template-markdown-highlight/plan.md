# FIX-052 Chat Template Markdown highlight

** Branch**: `FIX-052-chat-template-markdown-highlight` | **Date**: 2026-06-29 | ** Specification**: `specs/FIX-052-chat-template-markdown-highlight/spec.md`
**Input data**: owner follow-up after FIX-051 Markdown preview review.

## Summary

Extend the FIX-051 System Prompt Markdown preview with local browser `highlight.js` syntax highlighting for JSON fenced code blocks and add 5px inner spacing to the editor textarea/preview while preserving existing Bootstrap-Markdown UI, markdown-it conversion, DOMPurify sanitization, default View mode and no runtime CDN dependency.

## Technical context

**Language/version**: C# / .NET 8, browser JavaScript
**Basic dependencies**: ASP.NET Core MVC, Razor Views, Bootstrap/INSPINIA, Font Awesome, Bootstrap-Markdown UI, local browser `markdown-it`, local browser DOMPurify, local browser `highlight.js`
**Warehouse**: existing MS SQL schema; no Database changes
**Testing**: Playwright in `Portal.UiTests` through `UiBrowserLauncher`; focused build with `dotnet build Portal/Portal.csproj --no-restore`
**Target platform**: ASP.NET Core MVC Portal
**Type of project**: modular monolith with static browser assets under `Portal/wwwroot`
**Productivity objectives**: client-side preview highlighting only when View mode renders current editor content
**Limitations**: no npm/build pipeline, no CDN runtime dependency, no Database/env changes, do not stage unrelated local `Database/Security/*` changes
**Scale/volume**: Chat Template editor views/scripts/static assets/CSS, focused UI test, Spec Kit docs

## Constitutional review

- **Architecture of MVC/Razor**: PASS - existing Razor partials and static JS/CSS assets.
- **BRD Product.Name counted**: PASS - owner prompt authoring for AI chat setup.
- **Feature Backlog item selected**: PASS - `ZFB-059: Markdown editor and prompt templates for Chat Templates'.
- **Feature Backlog Closeout Planned**: NOT APPLICABLE.
- **Bug Backlog item selected for bugfix**: PASS - `FIX-052` in `docs/Bug-Backlog.md`.
- **Spec/branch naming complies with FB/FIX rule n**: PASS - `FIX-052-chat-template-markdown-highlight`.
- **Dedicated git branch created for bugfix**: PASS - current branch `FIX-052-chat-template-markdown-highlight`.
- **Final commit for bugfix scheduled**: PASS - `fix(FIX-052): chat template markdown highlight`, stage only FIX-052 files.
- **MVP/US market/out-of-scope checked**: PASS.
- **UI/navigation agreed to plan**: PASS - owner requested `highlight.js` and 5px spacing.
- **Visual style of INSPINIA/Bootstrap/Font Awesome saved**: PASS.
- **Portal UI Conventions Complied with**: PASS - no new navigation/confirmation; existing notification fallback only.
- **UILib examples reviewed for UI/navigation**: PASS - `UILib/form_markdown.html`, `UILib/form_basic.html`, `UILib/notifications.html`.
- **UI tests for UI changes scheduled**: PASS - `Portal.UiTests/FIX-052-chat-template-markdown-highlight.cs`.
- **Pre-fix UI reproduction for bugfix executed/planned**: PASS - expected failing UI test before production fix.
- **Post-fix UI regression scheduled for bugfix**: PASS.
- **Playwright browser-launch contract saved**: PASS - use `UiBrowserLauncher`.
- **No accidental complication/distributed components**: PASS.
- **Security/config/data Rules Complied with**: PASS - highlighting is sanitized preview only.
- **`.env.example` Updated for New Connections/Integrations**: NOT APPLICABLE.
- **Database Project: Source of Truth for Schema**: NOT APPLICABLE - no schema changes.
- **Database project does not include environment-specific SQL security bindings**: PASS - FIX-052 will not stage DB security changes.
- **SSDT/MSBuild check selected correctly**: NOT APPLICABLE - Database project unchanged; Portal build is sufficient.
- **Business settings/tariffs are stored in the database**: NOT APPLICABLE.
- **Schema sync with remote target database planned**: NOT APPLICABLE.
- **EF Core Models and Database Project aligned**: NOT APPLICABLE.
- **Logging and error handling planned**: PASS - no prompt body logging; existing client warning only.
- **Runtime service debug panel applied correctly**: NOT APPLICABLE.
- **Tests/tests added or scheduled**: PASS.
- **Documentation and specifications in Russian**: PASS.

## Structure of the project

### Documentation of this feature

```text
specs/FIX-052-chat-template-markdown-highlight/
├── spec.md
├── plan.md
├── quickstart.md
└── tasks.md
```

### Source code from the repository root

```text
Portal/Views/Chats/Create.cshtml
Portal/Views/Chats/Edit.cshtml
Portal/Views/Chats/_EditorScripts.cshtml
Portal/wwwroot/css/style.css
Portal/wwwroot/js/chat-template-editor.js
Portal/wwwroot/lib/highlightjs/
Portal.UiTests/FIX-052-chat-template-markdown-highlight.cs
```

**Decision on structure**: keep Bootstrap-Markdown as the editor shell and markdown-it/DOMPurify as the preview renderer/sanitizer from FIX-051; add local highlight.js assets and a small CSS padding change.

## Phase 0: Research

- Current markdown-it integration has no `highlight` option, so fenced code renders escaped plain code without token spans.
- `highlight.js` browser common build provides JSON highlighting through `window.hljs`.
- Decision: vendor pinned static browser files under `Portal/wwwroot/lib/highlightjs`, load CSS in `Create/Edit` styles and JS before `chat-template-editor.js`.
- Decision: use markdown-it `highlight` callback with `hljs.getLanguage(language)` and escaped fallback for unsupported languages or errors.
- Decision: add `padding: 5px` to existing `.system-prompt-editor-root .md-editor > textarea, .system-prompt-editor-root .md-preview` block; existing `box-sizing: border-box` preserves the 300px contract.

## Phase 1: Design

**Data model**: no model changes.
**Contracts**: client-side preview HTML gains `hljs-*` classes; posted `SystemPrompt` source text remains unchanged.
**Quick start/checkout**: see `quickstart.md`.
**Backlog closeout**: update `docs/Bug-Backlog.md` to `[x]` after pre/post UI trace, adjacent regressions, build and no-schema/no-env checks.
**Agent context**: `AGENTS.md` points to this plan.

## Tracking complexity

| Violation | Why? | Why a simpler option was rejected |
|-----------|--------------|----------------------------------------|
| No. | No. | No. |
