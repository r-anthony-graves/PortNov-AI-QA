# FIX-051 Chat Template Markdown preview

** Branch**: `FIX-051-chat-template-markdown-preview` | **Date**: 2026-06-29 | ** Specification**: `specs/FIX-051-chat-template-markdown-preview/spec.md`  
**Input data**: owner report after FB-059 Markdown editor review.

## Summary

Replace the FB-059 System Prompt preview renderer internals with local browser `markdown-it` + DOMPurify assets so View mode supports fenced code blocks and soft line breaks while retaining Bootstrap-Markdown UI, restricted toolbar, preset replacement flow and XSS protections.

## Technical context

**Language/version**: C# / .NET 8, browser JavaScript  
**Basic dependencies**: ASP.NET Core MVC, Razor Views, Bootstrap/INSPINIA, Font Awesome, Bootstrap-Markdown UI, local browser `markdown-it`, local browser DOMPurify  
**Warehouse**: existing MS SQL schema; no Database changes  
**Testing**: Playwright in `Portal.UiTests` through `UiBrowserLauncher`; focused build with `dotnet build Portal/Portal.csproj --no-restore`  
**Target platform**: ASP.NET Core MVC Portal  
**Type of project**: modular monolith with static browser assets under `Portal/wwwroot`  
**Productivity objectives**: render preview client-side without server round-trip; bounded sanitizer work on current editor content only  
**Limitations**: no npm/build pipeline, no CDN runtime dependency, no Database/env changes, do not stage unrelated local `Database/Security/*` changes  
**Scale/volume**: Chat Template editor scripts/static assets, focused UI test, Spec Kit docs

## Constitutional review

- **Architecture of MVC/Razor**: PASS - existing Razor partials and static JS assets.
- **BRD Product.Name counted**: PASS - owner prompt authoring for AI chat setup.
- **Feature Backlog item selected**: PASS - `ZFB-059: Markdown editor and prompt templates for Chat Templates'.
- **Feature Backlog Closeout Planned**: NOT APPLICABLE.
- **Bug Backlog item selected for bugfix**: PASS - `FIX-051` in `docs/Bug-Backlog.md`.
- **Spec/branch naming complies with FB/FIX rule n**: PASS - `FIX-051-chat-template-markdown-preview`.
- **Dedicated git branch created for bugfix**: PASS - current branch `FIX-051-chat-template-markdown-preview`.
- **Final commit for bugfix scheduled**: PASS - `fix(FIX-051): chat template markdown preview`, stage only FIX-051 files.
- **MVP/US market/out-of-scope checked**: PASS.
- **UI/navigation agreed to plan**: PASS - owner selected `markdown-it` + DOMPurify option.
- **Visual style of INSPINIA/Bootstrap/Font Awesome saved**: PASS.
- **Portal UI Conventions Complied with**: PASS - existing notification pattern only; no navigation changes.
- **UILib examples reviewed for UI/navigation**: PASS - `UILib/form_markdown.html`, `UILib/form_basic.html`, `UILib/notifications.html`.
- **UI tests for UI changes scheduled**: PASS - `Portal.UiTests/FIX-051-chat-template-markdown-preview.cs`.
- **Pre-fix UI reproduction for bugfix executed/planned**: PASS - expected failing UI test before production fix.
- **Post-fix UI regression scheduled for bugfix**: PASS.
- **Playwright browser-launch contract saved**: PASS - use `UiBrowserLauncher`.
- **No accidental complication/distributed components**: PASS.
- **Security/config/data Rules Complied with**: PASS - sanitize preview and no server config change.
- **`.env.example` Updated for New Connections/Integrations**: NOT APPLICABLE.
- **Database Project: Source of Truth for Schema**: NOT APPLICABLE - no schema changes.
- **Database project does not include environment-specific SQL security bindings**: PASS - FIX-051 will not stage DB security changes.
- **SSDT/MSBuild check selected correctly**: NOT APPLICABLE - Database project unchanged; Portal build is sufficient.
- **Business settings/tariffs are stored in the database**: NOT APPLICABLE.
- **Schema sync with remote target database planned**: NOT APPLICABLE.
- **EF Core Models and Database Project aligned**: NOT APPLICABLE.
- **Logging and error handling planned**: PASS - client warning only, no prompt body logging.
- **Runtime service debug panel applied correctly**: NOT APPLICABLE.
- **Tests/tests added or scheduled**: PASS.
- **Documentation and specifications in Russian**: PASS.

## Structure of the project

### Documentation of this feature

```text
specs/FIX-051-chat-template-markdown-preview/
├── spec.md
├── plan.md
├── quickstart.md
└── tasks.md
```

### Source code from the repository root

```text
Portal/Views/Chats/_EditorScripts.cshtml
Portal/wwwroot/js/chat-template-editor.js
Portal/wwwroot/lib/markdown-it/
Portal/wwwroot/lib/dompurify/
Portal.UiTests/FIX-051-chat-template-markdown-preview.cs
Portal.UiTests/FB-059-chat-template-markdown-presets.cs
```

**Decision on structure**: keep Bootstrap-Markdown as the editor shell and replace only preview renderer/sanitizer dependencies in local static assets.

## Phase 0: Research

- Current `markdown.js` supports inline code and indented code block, but not GitHub-style fenced code blocks as a block rule.
- Current `markdown.js` treats soft line breaks according to classic Markdown paragraph rules; owner wants chat-style line breaks in this editor.
- Decision: use `markdown-it({ html: false, linkify: false, typographer: false, breaks: true })` for conversion and DOMPurify for sanitizer; retain existing defensive sanitizer as fallback.
- Decision: keep `bootstrap-markdown.js` for toolbar/View/Edit behavior to avoid replacing the whole editor UI.

## Phase 1: Design

**Data model**: no model changes.  
**Contracts**: client-side preview HTML changes only; posted `SystemPrompt` source text remains unchanged.  
**Quick start/checkout**: see `quickstart.md`.  
**Backlog closeout**: update `docs/Bug-Backlog.md` to `[x]` after pre/post UI trace, build, adjacent FB-059 UI regression and no-schema/no-env checks.  
**Agent context**: `AGENTS.md` points to this plan.

## Tracking complexity

| Violation | Why? | Why a simpler option was rejected |
|-----------|--------------|----------------------------------------|
| No. | No. | No. |
