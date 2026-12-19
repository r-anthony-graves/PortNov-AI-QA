# FIX-027 Chat Template Save Silent Failure

** Branch**: `FIX-027-chat-template-save-silent-failure` | **Date**: 2026-05-27 | ** Specification**: [spec.md](spec.md)  
**Input data**: specification from `/specs/FIX-027-chat-template-save-silent-failure/spec.md`

## Summary

Template Create/Edit silently returns the editor because MVC recursively validates hydrated tab view models that are not part of the template form. The fix is to preserve the existing tabbed UI and mark server-hydrated tab properties on `ChatTemplateEditorViewModel` as non-validating for the template save operation, while leaving standalone tab POST models validated by their own actions.

## Technical context

**Language/version**: C# / .NET 8  
**Basic dependencies**: ASP.NET Core MVC, Razor Views, EF Core, Identity, Bootstrap/INSPINIA, Font Awesome, Playwright  
**Warehouse**: MS SQL via EF Core; Database project changes not required  
**Testing**: `Portal.Tests` backend validation regression, `Portal.UiTests` Playwright flow via `UiBrowserLauncher`  
**Target platform**: ASP.NET Core MVC Portal  
**Type of project**: ASP.NET Core MVC modular monolith  
**Productivity objectives**: No special requirements  
**Limitations**: Do not change routes shared by layout/sidebar/topbar, do not add frontend/backend dependencies, do not disable validation for endpoint-specific POST models  
**Scale/volume**: view model validation metadata, backend validation test, UI Create regression, docs/evidence

## Constitutional review

- **Architecture of MVC/Razor**: The change remains in the MVC view model metadata and existing ZZXPH0Z
- **BRD Product.Name counted**: PASS restores the basic creation of the chat template.
- **Feature Backlog item selected**: PASS - bound by `FB-005`.
- **Feature Backlog Closeout Planned**: NOT APPLICABLE - bugfix.
- **Bug Backlog item selected for bugfix**: PASS - `docs/Bug-Backlog.md` item `FIX-027`.
- **Spec/branch naming complies with FB/FIX rule n**: PASS - `FIX-027-chat-template-save-silent-failure`.
- **Dedicated git branch created for bugfix**: PASS is the current branch of `FIX-027-chat-template-save-silent-failure`.
- **Final commit for bugfix scheduled**: PASS - `fix(FIX-027): chat template save silent failure`.
- **MVP/US market/out-of-scope checked**: PASS.
- **UI/navigation agreed to plan**: PASS - visible UI does not change.
- **Visual style of INSPINIA/Bootstrap/Font Awesome saved**: PASS.
- **Portal UI Conventions Complied with**: PASS - redirect notification contract is saved.
- **UILib examples reviewed for UI/navigation**: PASS - `UILib/form_basic.html`, `UILib/tabs.html`, `UILib/notifications.html`.
- **UI tests for UI changes scheduled**: PASS - `Portal.UiTests/FIX-027-chat-template-save-silent-failure.cs`.
- **Pre-fix UI reproduction for bugfix executed/planned**: Create flow must fail before production fix.
- **Post-fix UI regression scheduled for bugfix**: PASS - the same test must pass.
- **Playwright browser-launch contract saved**: The PASS feature test uses `UiBrowserLauncher`.
- **No accidental complication/distributed components**: PASS.
- **Security/config/data Rules Complied with**: PASS.
- **`.env.example` Updated for New Connections/Integrations**: NOT APPLICABLE.
- **Database Project: Source of Truth for Schema**: Not APPLICABLE - schema changes no.
- **Business settings/tariffs are stored in the database**: NOT APPLICABLE.
- **Schema sync with remote target database planned**: NOT APPLICABLE.
- **EF Core Models and Database Project aligned**: NOT APPLICABLE.
- **Logging and error handling planned**: PASS - existing successful save logs are verified by behavior; no new PII logging.
- **Runtime service debug panel applied correctly**: NOT APPLICABLE.
- **Tests/tests added or scheduled**: PASS.
- **Documentation and specifications in Russian**: PASS.

## Structure of the project

```text
specs/FIX-027-chat-template-save-silent-failure/
├── spec.md
├── plan.md
├── quickstart.md
└── tasks.md

Portal/
└── Models/Chats/ChatTemplateViewModels.cs

Portal.Tests/
└── Chats/ChatTemplateValidationTests.cs

Portal.UiTests/
└── FIX-027-chat-template-save-silent-failure.cs
```

**Decision on structure**: The fix is on the boundary editor view model validation; the controller and the Razor remain unchanged because the tab forms are already divided into separate actions.

## Phase 0: Research

- Resolved: cause silent return - nested MVC validation of non-submitted tab models, especially `WebhooksTab.EndpointInput`.
- Disabling validation only for tab properties on `ChatTemplateEditorViewModel` is narrower than removing `[Required]` from webhook endpoint input.
- Resolved: `SaveWebhookEndpoint` remains protected because it binds `EventWebhookEndpointInputModel` as top-level action model.
- Resolved: no Database/schema/config changes are needed.

## Phase 1: Design

**Data model**: database/domain models remain unchanged; view model metadata adds non-validation boundary for server-hydrated tabs.  
**Contracts**: Create/Edit template POST should validate template fields only and redirect on success; tab-specific POST actions keep their own validation.  
**Quick start/checkout**: [quickstart.md] (quickstart.md) fixes pre-fix UI fail, backend regression, build, post-fix UI pass.  
**Backlog closeout**: after successful pre/post trace and tests, update only `FIX-027` entry in `docs/Bug-Backlog.md` to `[x]`.

## Post-Design Constitution Check

All initial constitution check items remain PASS/NOT APPLICABLE; the implementation does not add new UI pattern, schema, config, dependencies or distributed components.

## Tracking complexity

| Violation | Why? | Why a simpler option was rejected |
|-----------|--------------|----------------------------------------|
| No. | Not applicable. | Not applicable. |
