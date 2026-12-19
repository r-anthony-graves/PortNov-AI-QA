# Implementation plan: Technical support chat

** Branch**: `FB-045-support-chat-widget` | **Date**: 2026-06-06 | ** Specification**: `specs/FB-045-support-chat-widget/spec.md`
**Input data**: specification from `specs/FB-045-support-chat-widget/spec.md`

## Summary

In the authorized part of the Portal, a compact floating-widget technical support is added in the lower left corner. UIAdapts small-chat reference from `UILib/chat_view.html`, but uses production-safe namespace `support-chat-*`, so as not to depend on`#small-chat` demo selectors and the current right-corner CSS. Message sent via authenticated server-side endpoint/handlerwith antiforgery and server-side validation; endpoint does not write messages to the database and always returns support reply to `Message received`.The future bot with token streaming remains out of scope, but the response contract leaves a separate support-message state.

## Technical context

**Language/version**: C# / .NET 8
**Basic dependencies**: ASP.NET Core MVC, Razor Views/partials, ASP.NET Core Identity, Serilog, Bootstrap/INSPINIA, Font Awesome, jQuery, existing `script.js`
**Warehouse**: MS SQL/EF Core is not used for support chat messages; schema and Database project remain unchanged
**Testing**: xUnit/FluentAssertions in `Portal.Tests`; Playwright in `Portal.UiTests` via `Portal.UiTests/UiBrowserLauncher.cs`; `dotnet build`
**Target platform**: ASP.NET Core MVC web application, authorized part of Portal
**Type of project**: ASP.NET Core MVC modular monolith
**Productivity objectives**: Stub response must appear in UI within 1 second of local script; endpoint is executed without external requests and without DB round-trip
**Limitations**: Save route `{controller=Home}/{action=Main}/{id?}`, layout/sidebar/topbar/Identity flow; do not add frontend framework, icon package, SignalR/streaming, new env variables or Database schema
**Scale/volume**: shared partial in authorized layout, one POST endpoint/handler, view model/request/response DTO, local JS/CSS for widget, focused backend tests and feature-specific Playwright UI test

## Constitutional review

GATE: must pass to Phase 0 research. Repeat after Phase 1 design. *

- **Architecture of MVC/Razor**: PASS. The implementation remains in Portal MVC/Razor: shared partial, MVC endpoint/controller, existing static assets.
- **BRD Product.Name counted**: PASS. Spec refers to `docs/Product.Name-BRD.md` sections 1, 2, 3.1, 4, and 7 as UX-support enhancement for administrative Portal.
- **Feature Backlog item selected**: PASS. Implemented by `docs/Feature-Backlog.md`, `ZFB-045: Technical Support Chat'.
- **Feature Backlog Closeout Planned**: PASS. After successful implementation and validation, `FB-045` should be upgraded from `[ ]` to `[x]` until final commit; blocker item remains open.
- **Bug Backlog item selected for bugfix**: Not APPLICABLE. This is a backlog feature, not `FIX-XXX`.
- **Spec/branch naming complies with FB/FIX rule n**: PASS. Branch/spec directory: `FB-045-support-chat-widget`.
- **Dedicated git branch created for bugfix**: NOT APPLICABLE.
- **Final commit for bugfix scheduled**: NOT APPLICABLE.
- **MVP/US market/out-of-scope checked**: PASS. Feecha improves support for Portal MVP user and does not affect post-MVP team accounts, native mobile, SLA or direct billing.
- **UI/navigation agreed to plan**: PASS. Owner specified small-chat and low-left floating placement; spec captures no new sidebar/topbar/breadcrumb/search changes.
- **Visual style of INSPINIA/Bootstrap/Font Awesome saved**: PASS. Widget adapts `UILib/chat_view.html`, Bootstrap input group/buttons and Font Awesome comments icon.
- **Portal UI Conventions Complied with**: PASS. Shared layout/static assets are used; tabs/confirmation dialog is not applied; recoverable global error can use notification stack.
- **UILib examples reviewed for UI/navigation**: PASS. Checked `UILib/chat_view.html`, blocks `small-chat-box`, `#small-chat`, `.open-small-chat`, `.form-chat`; lower-left placement is owner override to demo right-corner placement.
- **UI tests for UI changes scheduled**: PASS. Add `Portal.UiTests/FB-045-support-chat-widget.cs`; readiness `GET http://localhost:64921/Chats`; run through compose if necessary.
- **Pre-fix UI reproduction for bugfix executed/planned**: NOT APPLICABLE.
- **Post-fix UI regression scheduled for bugfix**: NOT APPLICABLE.
- **Playwright browser-launch contract saved**: PASS. Feature-specific UI tests must use `UiBrowserLauncher` without direct calls to `playwright.Chromium.LaunchAsync(...)`.
- **No accidental complication/distributed components**: PASS. No SignalR, queues, external bot, microservice or persistence.
- **Security/config/data Rules Complied with**: PASS. Endpoint authenticated, antiforgery-protected, validates input, logs sanitized metadata only; secrets/config is not added.
- **`.env.example` Updated for New Connections/Integrations**: Not APPLICABLE. There are no new connections, provider settings and env variables.
- **Database Project: Source of Truth for Schema**: PASS. Schema does not change; the Database project does not change.
- **Business settings/tariffs are stored in the database**: Not APPLICABLE. Ficha does not add business-managed settings.
- **Schema sync with remote target database planned**: Not APPLICABLE. Schema diff is missing.
- **EF Core Models and Database Project aligned**: Not APPLICABLE. No new EF models/ApplicationDbContext changes are planned.
- **Logging and error handling planned**: PASS. Serilog records accepted/rejected/error outcomes without the full message.
- **Runtime service debug panel applied correctly**: Not APPLICABLE. Extended runtime debug panel is not used.
- **Tests/tests added or scheduled**: PASS. `Portal.Tests`, `Portal.UiTests`, build and Database no-change check are planned.
- **Documentation and specifications in Russian**: PASS. Spec/plan/research/data-model/quickstart is conducted in Russian.

## Structure of the project

### Documentation of this feature

```text
specs/FB-045-support-chat-widget/
├── spec.md
├── plan.md
├── research.md
├── data-model.md
├── quickstart.md
├── contracts/
│   └── support-chat-contract.md
└── tasks.md
```

### Source code from the repository root

```text
Portal/
├── Controllers/
│   └── SupportChatController.cs
├── Models/
│   └── SupportChat/
│       ├── SupportChatMessageFormViewModel.cs
│       └── SupportChatMessageResponseViewModel.cs
├── Views/
│   └── Shared/
│       ├── _Layout.cshtml
│       └── _SupportChatWidget.cshtml
└── wwwroot/
    ├── css/style.css
    └── js/script.js

Portal.Tests/
└── SupportChat/
    └── FB045_SupportChatControllerTests.cs

Portal.UiTests/
└── FB-045-support-chat-widget.cs
```

**Decision on structure**: shared partial connects from `_Layout.cshtml` to make widget global for authorizedPortal parts. Endpoint is held in a separate `SupportChatController` because it is a state-changing POST with the auth/antiforgery/validation. DTO lying in the middle.`Portal/Models/SupportChat`; persistence/service layer is not added because the MVP plug does not store messages and does not call external systems.The CSS/JS complements the existing ZZXPH3ZZ/ZZXPH4ZZ namespaced support selectors without changing demo small-chat behavior for other screens.

## Phase 0: Research

- Solve production namespace and placement for small-chat adaptation.
- Solve server-side endpoint contract for stub reply, validation and antiforgery.
- Solve logging/observability boundaries without PII and without runtime debug panel.
- Solve persistence/schema boundary and check for no Database project impact.
- Solve test strategy for backend and UI lower-left widget, including mobile/desktop no-overlap.

## Phase 1: Design

** Data model**: persistent data model not available. Runtime DTO/view models are designed: `SupportChatMessageFormViewModel`, `SupportChatMessageResponseViewModel`, UI-only message state `{role, text, createdAtUtc/status}`.

**Contracts**: see `specs/FB-045-support-chat-widget/contracts/support-chat-contract.md`. The contract describes POST `/SupportChat/Message`, form fields/headers, validation failures, JSON success and UI interaction states.

**Quick start/checkout: see `specs/FB-045-support-chat-widget/quickstart.md`. Minimum: `dotnet build Portal.sln`, targeted `Portal.Tests` on `FB045|SupportChat`, readiness `http://localhost:64921/Chats`, then `ZPortal.UiTestsZZXPH1ZZFullyQualifiedName~FB 045 support chat widget'.

**Backlog closeout**: after successful implementation and validation, update exactly item `FB-045` to `docs/Feature-Backlog.md` with `[ ]` on`[x]` until final commit. If build/tests/UI verification is blocked, leave `[ ]` and specify the blocker to quickstart/final.report.

**Agent context**: `AGENTS.md` is updated between `<!-- SPECKIT START -->` and `<!-- SPECKIT END -->` to refer to `specs/FB-045-support-chat-widget/plan.md`.

### Revising the Constitution after Phase 1

- **Architecture of MVC/Razor**: PASS. Design artifacts preserve MVC/Razor boundaries.
- **BRD/Backlog/MVP**: PASS. `FB-045` and BRD context recorded.
- **UI/UILib/Portal conventions**: PASS. `UILib/chat_view.html` reviewed; lower-left placement agreed; no new navigation elements.
- **Security/config/data**: PASS. Endpoint authenticated/antiforgery; no secrets/env; no Database schema.
- **Observability**: PASS. Serilog sanitized metadata; debug panel not used.
- **Verification**: PASS. Backend and Playwright tests planned with required launcher/readiness flow.

## Tracking complexity

There are no violations of the Constitution or agreed complications.
