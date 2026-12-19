# Implementation plan: FB-062 QR code for chat

** Branch**: `FB-062-chat-link-qr-code` | **Date**: 2026-07-06 | ** Specification**: `specs/FB-062-chat-link-qr-code/spec.md`
**Input data**: specification from `specs/FB-062-chat-link-qr-code/spec.md`

## Summary

Add to `Chat Templates -> Edit -> Links` read-only QR action for existing chat links. Consistent UX: button in the `Actions` columnOpens modal preview with QR code, read-only URL, copy-link action and download PNG action. QR code is built on the fly fromcurrent `PublicUrl` after owner-scope verification; link status, open count, send attempts, quotas and database notchange.

## Technical context

**Language/version**: C# / .NET 8, Razor Views, browser JavaScript/CSS
**Basic dependencies**: ASP.NET Core MVC, Razor Views, EF Core, Identity, Serilog, Bootstrap/INSPINIA, Font Awesome; new small server-side QR generation dependency `QRCoder` for PNG/image payload without external service
**Warehouse**: MS SQL via EF Core to read existing `ChatTemplate`, `ChatLink`, `ChatLinkServer`; no new tables/columns; schema remains under project management `Database`
**Testing**: `Portal.Tests` for owner-scope, payload, disabled link states and no-mutation checks; `Portal.UiTests/FB-062-chat-link-qr-code.cs` for Playwright UI script via `Portal.UiTests/UiBrowserLauncher.cs`; app-only build `dotnet build Portal/Portal.csproj --no-restore`
**Target platform**: ASP.NET Core MVC web application
**Type of project**: ASP.NET Core MVC modular monolith
**Productivity objectives**: QR modal/image for normal chat link URLs must be opened without appreciable delay to the user; QR generation must not make DB writes or network calls to external services.
**Limitations**: Save route `{controller=Home}/{action=Main}/{id?}`, layout/sidebar/topbar, Identity flow, existing Chat Template tabs, Database-project schema workflow, existing frontend pipeline; do not log the full public URL, password or PII
**Scale/volume**: additive controller actions/service/view model/partial/JS for QR preview, one package reference, focused backend tests, focused Playwright UI test, no ChatWebApp runtime changes

## Constitutional review

GATE: passed to Phase 0 research. Retest after Phase 1 design below also PASS/NA. *

- **Architecture of MVC/Razor**: PASS implementation remains in `Portal/Controllers`, `Portal/Views/Chats`, `Portal/Models/ChatLinks`, `Portal/Services/ChatLinks` and `Portal/wwwroot`.
- **BRD Product.Name counted**: PASS - `docs/Product.Name-BRD.md`, sections 4, 5.2.2, 5.7, US-006, US-008, US-009.
- **Feature Backlog item selected**: PASS - `docs/Feature-Backlog.md`, item `FB-062: QR code for chat link'.
- **Feature Backlog Closeout Planned**: PASS - After successful implementation and validation, update `FB-062` from `[ ]` to `[x]` to final commit.
- **Bug Backlog item selected for bugfix**: NOT APPLICABLE is a backlog feature, not a bugfix.
- **Spec/branch naming complies with FB/FIX rule n**: PASS - `specs/FB-062-chat-link-qr-code`, branch `FB-062-chat-link-qr-code`.
- **Dedicated git branch created for bugfix**: NOT APPLICABLE.
- **Final commit for bugfix scheduled**: NOT APPLICABLE.
- **MVP/US market/out-of-scope checked**: PASS improves the distribution of MVP chat links without new out-of-scope integrations.
- **UI/navigation agreed to plan**: PASS - Owner chose the modal preview after comparing the modal/direct-download/inline variants.
- **Visual style of INSPINIA/Bootstrap/Font Awesome saved**: PASS - action button, modal, table and notification patterns reuse Bootstrap/INSPINIA and Font Awesome.
- **Portal UI Conventions Complied with**: PASS - existing tabs are saved; confirmation dialog is not applicable to read-only QR action; recoverable errors use Portal notification stack.
- **UILib examples reviewed for UI/navigation**: PASS - `UILib/buttons.html`, `UILib/table_basic.html`, `UILib/tabs.html`, `UILib/modal_window.html`, `UILib/notifications.html`, `UILib/toast_notifications.html`.
- **UI tests for UI changes scheduled**: PASS - add `Portal.UiTests/FB-062-chat-link-qr-code.cs`; readiness `GET http://localhost:64921/Chats`; compose startup if needed.
- **Pre-fix UI reproduction for bugfix executed/planned**: NOT APPLICABLE.
- **Post-fix UI regression scheduled for bugfix**: NOT APPLICABLE.
- **Playwright browser-launch contract saved**: PASS - UI tests use `Portal.UiTests/UiBrowserLauncher.cs`, no direct `playwright.Chromium.LaunchAsync(...)` in feature-specific tests.
- **No accidental complication/distributed components**: PASS - no new service boundary, queue, workflow engine, external QR service, or frontend framework.
- **Security/config/data Rules Complied with**: PASS - owner-scope read-only access, no secrets, no password in QR payload/logs.
- **`.env.example` Updated for New Connections/Integrations**: NOT APPLICABLE - no new connection, external service, secret or bootstrap variable.
- **Database Project: Source of Truth for Schema**: NOT APPLICABLE - schema changes absent.
- **Database project does not include environment-specific SQL security bindings**: PASS - no SQL users/logins/server principals/role memberships are added.
- **SSDT/MSBuild check selected correctly**: PASS - app-only check uses `dotnet build Portal/Portal.csproj --no-restore`; DB/full-solution SSDT check only if Database project is unexpectedly touched.
- **Business settings/tariffs are stored in the database**: NOT APPLICABLE - no new business-managed settings.
- **Schema sync with remote target database planned**: NOT APPLICABLE - no schema diff.
- **EF Core Models and Database Project aligned**: NOT APPLICABLE - no persisted entity/model change expected.
- **Logging and error handling planned**: PASS - log denied/missing/failure technical events without full URL/password/PII; user sees recoverable notification/message.
- **Runtime service debug panel applied correctly**: NOT APPLICABLE - Extended runtime debug panel is not used.
- **Tests/tests added or scheduled**: PASS - backend, UI, app build and no-DB-change checks planned.
- **Documentation and specifications in Russian**: PASS - Spec Kit artifacts are Russian, code identifiers remain English.

## Structure of the project

### Documentation of this feature

```text
specs/FB-062-chat-link-qr-code/
├── spec.md
├── plan.md
├── research.md
├── data-model.md
├── quickstart.md
├── contracts/
│   ├── chat-link-qr-routes.md
│   └── chat-link-qr-ui.md
└── tasks.md
```

### Source code from the repository root

```text
Portal/
├── Controllers/
│   └── ChatsController.cs
├── Models/
│   └── ChatLinks/
│       └── ChatLinkViewModels.cs or ChatLinkQrCodeViewModels.cs
├── Services/
│   └── ChatLinks/
│       ├── IChatLinkQrCodeService.cs
│       └── ChatLinkQrCodeService.cs
├── Views/
│   └── Chats/
│       ├── _LinksTab.cshtml
│       ├── _ChatLinkQrCodeModal.cshtml
│       └── _EditorScripts.cshtml
└── wwwroot/
    └── js/
        └── chat-link-qr-code.js

Portal.Tests/
└── ChatLinks/
    └── FB062_ChatLinkQrCodeTests.cs

Portal.UiTests/
└── FB-062-chat-link-qr-code.cs
```

**Decision on structure**: QR capability belongs to existing `ChatLinks` vertical slice. The modal follows the existing `Send link` pattern instead of adding navigation. No Database project files are expected.

## Phase 0: Research

The study was completed at `specs/FB-062-chat-link-qr-code/research.md`.

- QR generation is server-side via `QRCoder`, not external service/client-only plugin.
- Modal preview is the selected UX, reusing existing Portal modal/AJAX patterns.
- QR payload is exact current `PublicUrl`, generated after owner-scope lookup.
- Inactive and limit-reached links keep disabled QR action and server-side rejection.
- QR artifact is transient; no Database schema or EF persistence changes.

## Phase 1: Design

**Data model**: no persistent data model. Add transient DTO/view model for `ChatLinkQrCodeModalViewModel` and QR image result with `ChatTemplateId`, `ChatLinkId`, `DisplayName`, `PublicUrl`, image URL, download filename and availability flags.

**Contracts**: `contracts/chat-link-qr-routes.md` documents read-only GET endpoints for modal and PNG image; `contracts/chat-link-qr-ui.md` documents action button, modal structure, copy/download behavior, disabled states and accessibility expectations.

**Quick start/checkout**: see `specs/FB-062-chat-link-qr-code/quickstart.md` for implementation order and validation commands, including `dotnet build Portal/Portal.csproj --no-restore`, focused `Portal.Tests`, focused `Portal.UiTests`, readiness check for `http://localhost:64921/Chats`, compose startup if needed, and verification that Database project remains unchanged.

**Backlog closeout**: after successful implementation and checks, update only `docs/Feature-Backlog.md` item `FB-062` from `[ ]` to `[x]` before the final commit. If blocked, keep `[ ]` and document blocker/residual risk.

**Agent context**: update `AGENTS.md` between `<!-- SPECKIT START -->` and `<!-- SPECKIT END -->` to reference `specs/FB-062-chat-link-qr-code/plan.md`.

## Revising the Constitution after Phase 1

- **MVC/Razor/EF/Core Database workflow**: PASS - design uses existing MVC/Razor layers and read-only EF access; no schema workflow is introduced.
- **UI/UILib/Portal UI Conventions**: PASS - modal preview is owner-approved and backed by `UILib/modal_window.html`; actions follow existing table/button patterns; notification stack handles recoverable failures.
- **Security/config/data**: PASS - owner-scope enforced server-side; no password/full URL logging; no env vars; no persistent QR storage.
- **Testing and verification**: PASS - backend service/controller tests, feature-specific Playwright tests through `UiBrowserLauncher`, app-only build, and no-Database-change check are planned.
- **Open constitution violations**: none.

## Tracking complexity

There are no agreed violations of the Constitution.
