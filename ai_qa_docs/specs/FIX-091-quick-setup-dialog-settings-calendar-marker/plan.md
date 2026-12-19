# FIX-091 Quick Setup Dialog Settings calendar marker

** Branch**: `FIX-091-quick-setup-dialog-settings-calendar-marker` | **Date**: 2026-08-14 | ** Specification**: [spec.md](./spec.md)  
**Input data**: specification from `specs/FIX-091-quick-setup-dialog-settings-calendar-marker/spec.md`

## Summary

Add an explicit `### Dialog Settings ###` marker to prompt format and System Template seed, then make Quick Setup calendar-intent detection use `calendar_required` as authoritative before legacy keyword fallback.

## Technical context

**Language/version**: C# / .NET 8, SQL seed text  
**Basic dependencies**: ASP.NET Core MVC, EF Core, Identity, Bootstrap/INSPINIA, Playwright  
**Warehouse**: existing MS SQL tables; data seed text changes only  
**Testing**: xUnit/FluentAssertions in `Portal.Tests`; Playwright/xUnit in `Portal.UiTests`; focused app/UI builds  
**Target platform**: ASP.NET Core web application  
**Type of project**: ASP.NET Core MVC modular monolith  
**Productivity objectives**: detector remains in-memory string/JSON parsing over one prompt body  
**Limitations**: preserve existing Quick Setup artifact creation, quota behavior, public link defaults, transcript persistence and page reset behavior  
**Scale/volume**: Quick Setup detector/orchestrator/prompt builder, canonical System Template seed/default text, focused backend/UI tests, FIX docs/backlog

## Constitutional review

- **Architecture of MVC/Razor**: PASS. The fix stays in Quick Setup service layer and existing seed/default prompt files.
- **BRD Product.Name counted**: PASS. Supports MVP chat setup and public link creation.
- **Feature Backlog item selected**: NOT APPLICABLE for bugfix; related item `FB-071`.
- **Feature Backlog Closeout Planned**: NOT APPLICABLE.
- **Bug Backlog item selected for bugfix**: PASS. `docs/Bug-Backlog.md` item `FIX-091`, related `FB-071`.
- **Spec/branch naming complies with FB/FIX rule n**: PASS. `FIX-091-quick-setup-dialog-settings-calendar-marker`.
- **Dedicated git branch created for bugfix**: PASS. Current branch `FIX-091-quick-setup-dialog-settings-calendar-marker`.
- **Final commit for bugfix scheduled**: PASS. `fix(FIX-091): quick setup dialog settings calendar marker`.
- **MVP/US market/out-of-scope checked**: PASS.
- **UI/navigation agreed to plan**: PASS. Owner selected explicit marker approach.
- **Visual style of INSPINIA/Bootstrap/Font Awesome saved**: PASS. No style changes.
- **Portal UI Conventions Complied with**: PASS. No modal/tab/notification changes.
- **UILib examples reviewed for UI/navigation**: PASS. `UILib/chat_view.html`; existing chat-like Quick Setup interface remains.
- **UI tests for UI changes scheduled**: PASS. `Portal.UiTests/FIX-091-quick-setup-dialog-settings-calendar-marker.cs`.
- **Pre-fix UI reproduction for bugfix executed/planned**: PASS. Focused UI test expected to fail before production fix.
- **Post-fix UI regression scheduled for bugfix**: PASS. Same focused test must pass after fix.
- **Playwright browser-launch contract saved**: PASS. New test uses `UiBrowserLauncher`.
- **No accidental complication/distributed components**: PASS.
- **Security/config/data Rules Complied with**: PASS.
- **`.env.example` Updated for New Connections/Integrations**: NOT APPLICABLE.
- **Database Project: Source of Truth for Schema**: PASS. Only post-deploy seed content changes; no schema object expected.
- **Database project does not include environment-specific SQL security bindings**: PASS. No SQL security bindings.
- **SSDT/MSBuild check selected correctly**: NOT APPLICABLE unless a schema project file changes unexpectedly; run source/no-schema check.
- **Business settings/tariffs are stored in the database**: NOT APPLICABLE.
- **Schema sync with remote target database planned**: NOT APPLICABLE.
- **EF Core Models and Database Project aligned**: PASS. No EF/schema model change.
- **Logging and error handling planned**: PASS. Existing calendar intent logs keep a safe marker reason.
- **Runtime service debug panel applied correctly**: NOT APPLICABLE.
- **Tests/tests added or scheduled**: PASS.
- **Documentation and specifications in Russian**: PASS.

## Structure of the project

### Documentation of this feature

```text
specs/FIX-091-quick-setup-dialog-settings-calendar-marker/
├── spec.md
├── plan.md
├── quickstart.md
└── tasks.md
```

### Source code from the repository root

```text
Portal/
├── Services/
│   ├── Chats/ChatTemplateDefaults.cs
│   └── QuickSetup/
│       ├── IQuickSetupServices.cs
│       ├── QuickSetupAgentOrchestrator.cs
│       ├── QuickSetupCalendarIntentDetector.cs
│       └── QuickSetupPromptBuilder.cs
Database/
└── Scripts/SeedSystemPromptTemplates.sql
Portal.Tests/
├── Chats/ChatTemplateDefaultsTests.cs
└── QuickSetup/FIX091_DialogSettingsCalendarMarkerTests.cs
Portal.UiTests/
└── FIX-091-quick-setup-dialog-settings-calendar-marker.cs
```

**Decision on structure**: keep one deterministic detector path for selected System Templates and custom-generated templates; update canonical prompt examples so future generated templates inherit the marker.

## Phase 0: Research

- `QuickSetupCalendarIntentDetector` currently matches raw title/prompt/user messages with calendar keywords and ignores negation.
- Selected System Template flow evaluates `calendarIntentDetector.Detect(...)` after title entry and routes to Calendar name when `Detected=true`.
- Custom description flow combines the LLM's `calendarIntentDetected` with deterministic detection.
- Seeded System Templates and `ChatTemplateDefaults.SystemPrompt` do not currently include a machine-readable settings section.

## Phase 1: Design

**Data model**: no data model or schema change. The prompt body text gains:

```text
### Dialog Settings ###
{
  "calendar_required": false
}
```

**Contracts**: detector result includes an optional explicit marker value. If marker exists, it wins; otherwise legacy keyword fallback applies. Custom generated prompts are instructed to emit the same section.

**Quick start/checkout**: `quickstart.md` records pre-fix UI fail, backend/app/UI build results, post-fix UI pass, browser-launch scan, no-schema/no-env checks and final commit hash/blocker.

**Backlog closeout**: close `FIX-091` in `docs/Bug-Backlog.md` only after pre/post UI trace, backend tests, builds, no-schema/no-env checks and final commit.

**Agent context**: update `AGENTS.md` between `<!-- SPECKIT START -->` and `<!-- SPECKIT END -->`.
