# Debug Panel copy all messages

** Branch**: `FIX-015-debug-panel-copy-messages` | **Date**: 2026-05-24 | ** Specification**: [spec.md](spec.md)
**Input data**: specification from `specs/FIX-015-debug-panel-copy-messages/spec.md`

## Summary

Add a compact `Copy all messages to clipboard` button to the existing footer Runtime Debug Panel, rename footer toggle to `Debug Panel`,Cover the behavior of pre/post Playwright UI trace and maintain existing access/runtime-only/debug boundaries.

## Technical context

**Language/version**: C# / .NET 8, Razor, JavaScript  
**Basic dependencies**: ASP.NET Core MVC, Razor Views, Bootstrap/INSPINIA, Font Awesome, jQuery, existing Portal notification API  
**Warehouse**: existing in-memory `ServiceDebugMessageStore`; no DB changes  
**Testing**: `Portal.UiTests` with Playwright via `UiBrowserLauncher`; `dotnet build Portal/Portal.csproj`  
**Target platform**: ASP.NET Core MVC Portal  
**Type of project**: shared Razor component + static JS/CSS  
**Productivity objectives**: copy operation is bounded by already-rendered panel messages  
**Limitations**: keep footer collapse, SignalR live updates, login-pattern gate, no new frontend package  
**Scale/volume**: one shared component, one shared JS section, optional CSS layout, one UI test file and FIX docs

## Constitutional review

- **Architecture of MVC/Razor**: PASS - change stays in shared Razor component and existing static JS.
- **BRD Product.Name counted**: PASS - supports observability/debuggability for MVP.
- **Feature Backlog item selected**: PASS - related `FB-038`.
- **Feature Backlog Closeout Planned**: NOT APPLICABLE - bugfix.
- **Bug Backlog item selected for bugfix**: PASS - `docs/Bug-Backlog.md` item `FIX-015`, linked to `FB-038`.
- **Spec/branch naming complies with FB/FIX rule n**: PASS - `FIX-015-debug-panel-copy-messages`.
- **Dedicated git branch created for bugfix**: PASS - current branch `FIX-015-debug-panel-copy-messages`.
- **Final commit for bugfix scheduled**: PASS - `fix(FIX-015): debug-panel-copy-messages`, stage only fix files.
- **MVP/US market/out-of-scope checked**: PASS - operational UX improvement for existing MVP debug panel.
- **UI/navigation agreed to plan**: PASS - owner requested exact label/action; no new navigation.
- **Visual style of INSPINIA/Bootstrap/Font Awesome saved**: PASS - `btn btn-white btn-xs`, `fa fa-copy`.
- **Portal UI Conventions Complied with**: PASS - existing notification stack for copy result; tabs/confirmation not applicable.
- **UILib examples reviewed for UI/navigation**: PASS - `UILib/clipboard.html`, `UILib/buttons.html`.
- **UI tests for UI changes scheduled**: PASS - `Portal.UiTests/FIX-015-debug-panel-copy-messages.cs`.
- **Pre-fix UI reproduction for bugfix executed/planned**: PASS - run filter `FullyQualifiedName~FIX_015_debug_panel_copy_messages` before production edits.
- **Post-fix UI regression scheduled for bugfix**: PASS - same filter after implementation.
- **Playwright browser-launch contract saved**: PASS - test uses `UiBrowserLauncher`.
- **No accidental complication/distributed components**: PASS - no endpoint/export/storage added.
- **Security/config/data Rules Complied with**: PASS - no new secrets/config; client copies already-visible sanitized data.
- **`.env.example` Updated for New Connections/Integrations**: NOT APPLICABLE.
- **Database Project: Source of Truth for Schema**: NOT APPLICABLE - no schema changes.
- **Business settings/tariffs are stored in the database**: NOT APPLICABLE.
- **Schema sync with remote target database planned**: NOT APPLICABLE.
- **EF Core Models and Database Project aligned**: NOT APPLICABLE.
- **Logging and error handling planned**: PASS - browser notification for copy failures; no server logs.
- **Runtime service debug panel applied correctly**: PASS - existing panel retained, copy reads rendered messages only.
- **Tests/tests added or scheduled**: PASS.
- **Documentation and specifications in Russian**: PASS.

## Structure of the project

### Documentation of this feature

```text
specs/FIX-015-debug-panel-copy-messages/
├── spec.md
├── plan.md
├── research.md
├── data-model.md
├── quickstart.md
├── contracts/
│   └── debug-panel-copy-contract.md
└── tasks.md
```

### Source code from the repository root

```text
Portal/
├── Views/Shared/Components/ServiceDebugPanel/Default.cshtml
└── wwwroot/
    ├── js/script.js
    └── css/style.css

Portal.UiTests/
└── FIX-015-debug-panel-copy-messages.cs
```

**Decision on structure**: shared component owns markup; shared `script.js` already owns debug-panel SignalR/live rendering; CSS only if heading/action wrapping needs stable responsive layout.

## Phase 0: Research

- Clipboard button pattern: use `UILib/clipboard.html` reference shape without adding its clipboard.js dependency.
- Compact button sizing/icon: use `UILib/buttons.html` and existing Font Awesome.
- Clipboard API fallback: use `navigator.clipboard.writeText` first, fallback to hidden textarea + `document.execCommand('copy')`.
- UI-test message source: use existing `/Billing/Plans` subscription debug diagnostics from `FIX-014` for a real rendered message path.

## Phase 1: Design

**Data model**: no model/schema changes; copy reads DOM rendered from `ServiceDebugMessage`.

**Contracts**: see `contracts/debug-panel-copy-contract.md` for DOM test ids, button state and copied text format.

**Quick start/checkout**: `quickstart.md` records readiness check, pre-fix fail, build, post-fix pass, no-schema/config checks and final commit trace.

**Backlog closeout**: bugfix closeout in `docs/Bug-Backlog.md` after pre/post UI trace and build/checks pass.

**Agent context**: current AGENTS instruction already points to FIX-014 context; `FIX-015` remains a small follow-up in the same Debug Panel area and does not require changing project-wide agent context.

## Tracking complexity

| Violation | Why? | Why a simpler option was rejected |
|-----------|--------------|----------------------------------------|
