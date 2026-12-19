# Implementation plan: Permission checkbox for Send Link

** Branch**: `FB-069-send-link-permission` | **Date**: 2026-07-29 | ** Specification**: [spec.md](spec.md)  
**Input data**: specification from `/specs/FB-069-send-link-permission/spec.md`

## Summary

Add to the existing `Chat Templates -> Edit -> Links -> Send Link` modal mandatory checkbox `I have permission to contact this recipient`, limit preview template height 250px withscroll and reinforce backend: sending without acknowledgement is blocked up to provider/quota and up to saving recipient PII, and eachA valid sending attempt saves audit data to `LinkSendAttempts`.

## Technical context

**Language/version**: C# / .NET 8  
**Basic dependencies**: ASP.NET Core MVC, Razor Views, EF Core, Identity, Serilog, Bootstrap/INSPINIA, Font Awesome, existing jQuery modal handler `Portal/wwwroot/js/link-message-send.js`  
**Warehouse**: MS SQL via EF Core for business data; the schema is managed by the `Database` project, then synchronized withremote target database via schema compare/sync; not EF migrations; ZZXPH1ZZ/DACPAC is verified via Visual Studio MSBuild with SSDT  
**Testing**: `Portal.Tests` for service/controller/schema validation, `Portal.UiTests` feature-specific Playwright file for modal behavior, Visual Studio MSBuild/SSDT for Database/full-solution check  
**Target platform**: ASP.NET Core web application  
**Type of project**: ASP.NET Core MVC modular monolith  
**Productivity objectives**: no specific latency/throughput requirements; modal must retain current responsiveness, audit data is written in existing send attempt row without additional external calls  
**Limitations**: Save route `{controller=Home}/{action=Main}/{id?}`, current chat template tabs, layout/sidebar/topbar, Identity flow, Database-project schema workflow, existing email/SMS ZZXPH3Z flow  
**Scale/volume**: one existing modal, one request/view model, one delivery service path, additive nullable columns in `dbo.LinkSendAttempts`, CSS/JS locally for send-link modal, focused backend/UI/schema tests

## Constitutional review

GATE: must pass to Phase 0 research. Repeat after Phase 1 design. *

- **Architecture of MVC/Razor**: PASS changes remain in `ChatsController`, Razor partial `_SendLinkModal.cshtml`, existing JS/CSS and service layer.
- **BRD Product.Name counted**: PASS corresponds to `docs/Product.Name-BRD.md` sections 4, 5.7 and US-008; enhances PII/logging boundaries of 5.9.5.
- **Feature Backlog item selected**: PASS - `docs/Feature-Backlog.md`, `ZFB-069: Permission checkbox for Send Link'.
- **Feature Backlog Closeout Planned**: PASS - After successful implementation and validation, update only `FB-069` from `[ ]` to `[x]` to final commit.
- **Bug Backlog item selected for bugfix**: NOT APPLICABLE - backlog feature, not bugfix.
- **Spec/branch naming complies with FB/FIX rule n**: PASS - branch `FB-069-send-link-permission`, spec dir `specs/FB-069-send-link-permission`.
- **Dedicated git branch created for bugfix**: NOT APPLICABLE.
- **Final commit for bugfix scheduled**: NOT APPLICABLE.
- **MVP/US market/out-of-scope checked**: PASS - compliance hardening for US-market email/SMS link send, without campaigns/bulk/double opt-in.
- **UI/navigation agreed to plan**: PASS spec captures existing modal placement, no navigation changes.
- **Visual style of INSPINIA/Bootstrap/Font Awesome saved**: PASS uses Bootstrap modal/form/button patterns and existing Font Awesome send icon.
- **Portal UI Conventions Complied with**: PASS - tabs/navigation does not change, confirmation dialog is not needed, success/error remains through notification stack.
- **UILib examples reviewed for UI/navigation**: PASS - verified by `UILib/form_basic.html`, `UILib/modal_window.html`, `UILib/validation.html`, `UILib/buttons.html`.
- **UI tests for UI changes scheduled**: PASS - add `Portal.UiTests/FB-069-send-link-permission.cs`; readiness `GET http://localhost:64921/Chats`; if necessary, lift `docker compose -f Util/docker-compose.yml up --build -d`.
- **Pre-fix UI reproduction for bugfix executed/planned**: NOT APPLICABLE.
- **Post-fix UI regression scheduled for bugfix**: NOT APPLICABLE.
- **Playwright browser-launch contract saved**: The new UI test must use `Portal.UiTests/UiBrowserLauncher.cs`, without direct `playwright.Chromium.LaunchAsync(...)`.
- **No accidental complication/distributed components**: There are no new services, queues, frontend pipelines or external dependencies.
- **Security/config/data Rules Complied with**: PASS - server-side acknowledgement validation, antiforgery remains, audit text/version is stamped by the server, raw recipient/IP/User-Agent is not logged.
- **`.env.example` Updated for New Connections/Integrations**: NOT APPLICABLE – No new connections, secrets or runtime env vars.
- **Database Project: Source of Truth for Schema**: New audit columns are added to `Database/dbo/Tables/LinkSendAttempts.sql`.
- **Database project does not include environment-specific SQL security bindings**: PASS - SQL users/logins/role memberships are not changed or added.
- **SSDT/MSBuild check selected correctly**: PASS - DB schema change requires Visual Studio MSBuild with SSDT, such as `MSBuild.exe Portal.sln /restore:false`.
- **Business settings/tariffs are stored in the database**: NOT APPLICABLE - no new business settings; existing quotas/provider settings do not change.
- **Schema sync with remote target database planned**: PASS - additive nullable columns, schema compare/sync plan and post-sync smoke are described in quickstart.
- **EF Core Models and Database Project aligned**: `LinkSendAttempt` entity/ApplicationDbContext mapping must conform to SQL columns.
- **Logging and error handling planned**: PASS - missing acknowledgement, accepted acknowledgement and DB save failures are logged sanitized.
- **Runtime service debug panel applied correctly**: NOT APPLICABLE - Normal Serilog and UI validation are sufficient; debug panel is not used.
- **Tests/tests added or scheduled**: PASS - backend, schema, UI, build/SSDT checks scheduled.
- **Documentation and specifications in Russian**: PASS.

## Structure of the project

### Documentation of this feature

```text
specs/FB-069-send-link-permission/
├── spec.md
├── plan.md
├── research.md
├── data-model.md
├── quickstart.md
├── contracts/
│   └── send-link-permission-contract.md
└── tasks.md
```

### Source code from the repository root

```text
Portal/
├── Controllers/
│   └── ChatsController.cs
├── Views/
│   └── Chats/
│       └── _SendLinkModal.cshtml
├── wwwroot/
│   ├── js/link-message-send.js
│   └── css/style.css
├── Data/
│   └── ApplicationDbContext.cs
├── Models/
│   └── LinkMessages/
│       ├── LinkMessageTemplateModels.cs
│       └── LinkMessageViewModels.cs
└── Services/
    └── LinkMessages/
        ├── ILinkMessageDeliveryService.cs
        ├── LinkMessageDeliveryService.cs
        └── LinkMessageLogEvents.cs

Database/
└── dbo/Tables/LinkSendAttempts.sql

Portal.Tests/
└── LinkMessages/
    ├── FB014_LinkMessageDeliveryServiceTests.cs
    └── FB014_LinkMessageSchemaTests.cs

Portal.UiTests/
└── FB-069-send-link-permission.cs
```

**Decision on structure**: feature extends existing FB-014 send-link vertical slice; new audit fields addedIn existing `LinkSendAttempt`, the UI remains in the existing send modal, and feature-specific UI regression is placed in a separate file.`Portal.UiTests/FB-069-send-link-permission.cs`.

## Phase 0: Research

- Permission acknowledgement validation location -> research task: define the validation order so that no recipient PII is stored and no provider/quota is invoked without acknowledgement.
- Permission audit schema -> research task: select DB columns and server-stamped text/version/IP/User-Agent/email strategy.
- UI checkbox/preview behavior -> research task: check with existing modal JS and UILib references, delete field-dependent state tracking.
- Database/schema workflow -> research task: additive nullable schema, SSDT/MSBuild and schema sync checks.

## Phase 1: Design

**Data model**: `SendLinkRequestViewModel.ContactPermissionAcknowledged`; non-client audit context on request/service; `LinkSendAttempt` audit fields: `ContactPermissionConfirmedUtc`, `ContactPermissionText`, `ContactPermissionVersion`, `ContactPermissionUserEmail`, `ContactPermissionIpAddress`, `ContactPermissionUserAgent`; matching EF mapping and SQL columns.

**Contracts**: [contracts/send-link-permission-contract.md] (contracts/send-link-permission-contract.md) records UI modal behavior, POST request fields, validation order, audit fields, failure behavior and logging boundaries.

**Quick start/checkout**: [quickstart.md] (quickstart.md) captures app build, Portal.Tests filters, UI readiness and Playwright run, SSDT/MSBuild Database check, schema sync/post-sync smoke and backlog closeout.

**Backlog closeout**: After successful implementation and validation, update only item `FB-069` to `docs/Feature-Backlog.md` with `[ ]` on`[x]` until final commit; if closure is not possible, leave `[ ]` and fix the blocker/residual risk.

**Agent context**: `AGENTS.md` is updated between `<!-- SPECKIT START -->` and `<!-- SPECKIT END -->` on `specs/FB-069-send-link-permission/plan.md`.

## Constitutional review after Phase 1

- **Architecture of MVC/Razor**: PASS design remains in the existing MVC/Razor vertical slice.
- **UI/navigation agreed**: No new navigation decisions; UILib references are saved.
- **Database/EF consistency**: PASS - SQL columns, EF entity/configuration and schema tests planned together.
- **Security/privacy**: PASS - acknowledgement checked before PII persistence; audit text/version server-stamped; logs sanitized.
- **Testing/verification**: PASS - focused `Portal.Tests`, feature-specific `Portal.UiTests`, SSDT/MSBuild and schema sync checks planned.

## Tracking complexity

> There are no violations of the Constitution.

| Violation | Why? | Why a simpler option was rejected |
|-----------|--------------|----------------------------------------|
