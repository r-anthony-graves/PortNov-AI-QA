# FIX-060 QR preview error message

** Branch**: `FIX-060-qr-preview-error-message` | **Date**: 2026-07-07 | ** Specification**: `specs/FIX-060-qr-preview-error-message/spec.md`
**Input data**: owner bug report after FB-062 implementation.

## Summary

Correct false visibility of `QR preview could not be loaded.` message in QR code modal: add pre-fix UI trace, replace QR modalHidden-state on Bootstrap 4-compatible behavior, clearly reset error state on successful image load and keep realimage failure behavior.

## Technical context

**Language/version**: C# / .NET 8, Razor, JavaScript  
**Basic dependencies**: ASP.NET Core MVC, Razor Views, Bootstrap 4/INSPINIA, Font Awesome, jQuery, Playwright UI tests  
**Warehouse**: MS SQL via EF Core for test seed only; schema does not change  
**Testing**: xUnit, Playwright through `Portal.UiTests/UiBrowserLauncher.cs`, adjacent `Portal.Tests` FB062 backend tests  
**Target platform**: ASP.NET Core web application  
**Type of project**: ASP.NET Core MVC modular monolith  
**Productivity objectives**: QR modal should render immediately after existing AJAX response; no additional network calls beyond existing image load  
**Limitations**: no new UI framework, no frontend build pipeline, preserve FB-062 routes/contracts and Portal notifications  
**Scale/volume**: one UI test, small Razor/JS state fix, docs/backlog closeout

## Constitutional review

- **Architecture of MVC/Razor**: PASS; fix stays in existing Razor partial and static JS.
- **BRD Product.Name counted**: PASS; improves owner-facing chat link management.
- **Feature Backlog item selected**: PASS; related item `FB-062`.
- **Feature Backlog Closeout Planned**: NOT APPLICABLE for bugfix.
- **Bug Backlog item selected for bugfix**: PASS; `docs/Bug-Backlog.md` item `FIX-060`.
- **Spec/branch naming complies with FB/FIX rule n**: PASS; `FIX-060-qr-preview-error-message`.
- **Dedicated git branch created for bugfix**: PASS; current branch `FIX-060-qr-preview-error-message`.
- **Final commit for bugfix scheduled**: PASS; `fix(FIX-060): qr preview error message`, stage only FIX-060 files.
- **MVP/US market/out-of-scope checked**: PASS; defect repair only.
- **UI/navigation agreed to plan**: PASS; no new UI choice, only existing error-state correction.
- **Visual style of INSPINIA/Bootstrap/Font Awesome saved**: PASS.
- **Portal UI Conventions Complied with**: PASS; notifications via Portal stack, no native alert/confirm.
- **UILib examples reviewed for UI/navigation**: PASS; `UILib/notifications.html`.
- **UI tests for UI changes scheduled**: PASS; `Portal.UiTests/FIX-060-qr-preview-error-message.cs`.
- **Pre-fix UI reproduction for bugfix executed/planned**: PASS; expected fail before production change.
- **Post-fix UI regression scheduled for bugfix**: PASS; same test passes after fix.
- **Playwright browser-launch contract saved**: PASS; test uses `UiBrowserLauncher`.
- **No accidental complication/distributed components**: PASS.
- **Security/config/data Rules Complied with**: PASS; no secret/config changes.
- **`.env.example` Updated for New Connections/Integrations**: NOT APPLICABLE.
- **Database Project: Source of Truth for Schema**: NOT APPLICABLE; no schema changes.
- **Database project does not include environment-specific SQL security bindings**: NOT APPLICABLE.
- **SSDT/MSBuild check selected correctly**: NOT APPLICABLE; `Database.sqlproj` not touched.
- **Business settings/tariffs are stored in the database**: NOT APPLICABLE.
- **Schema sync with remote target database planned**: NOT APPLICABLE.
- **EF Core Models and Database Project aligned**: NOT APPLICABLE.
- **Logging and error handling planned**: PASS; client error-state preserved, no new logs.
- **Runtime service debug panel applied correctly**: NOT APPLICABLE.
- **Tests/tests added or scheduled**: PASS.
- **Documentation and specifications in Russian**: PASS.

## Structure of the project

### Documentation of this feature

```text
specs/FIX-060-qr-preview-error-message/
├── spec.md
├── plan.md
├── quickstart.md
└── tasks.md
```

### Source code from the repository root

```text
Portal/
├── Views/Chats/_ChatLinkQrCodeModal.cshtml
└── wwwroot/js/chat-link-qr-code.js

Portal.UiTests/
└── FIX-060-qr-preview-error-message.cs
```

**Decision on structure**: Fix touches only QR modal UI state and a dedicated Playwright regression. No Database/EF/model changes.

## Phase 0: Research

- Bootstrap 4 has `.d-none` and `[hidden]`, while generic `.hide` is not a Bootstrap 4 utility. Use QR-specific hidden state without changing legacy `.hide` call sites.
- Existing Portal notification convention uses `window.Portal.notify`; retain current real-error notification.
- `UILib/notifications.html` confirms INSPINIA alert/notification style; no new pattern needed.

## Phase 1: Design

**Data model**: No data model changes.

**Contracts**: Existing FB-062 routes and modal contract remain unchanged. UI contract adds: successful image load hides `.chat-link-qr-image-error`; image error shows it.

**Quick start/checkout**: See `quickstart.md` for readiness, pre-fix UI fail, build, adjacent tests and post-fix UI pass.

**Backlog closeout**: Update `docs/Bug-Backlog.md` item `FIX-060` to `[x]` only after pre/post UI trace, build, adjacent tests and Database/env no-change checks.

**Agent context**: `AGENTS.md` points at this plan while the bugfix is active.

## Tracking complexity

No constitution violations.
