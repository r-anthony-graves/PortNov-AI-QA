# Usage limits and event template editor polish

** Branch**: `FIX-078-usage-template-editor-polish` | **Date**: 2026-07-24 | ** Specification**: `specs/FIX-078-usage-template-editor-polish/spec.md`
**Input data**: specification from `specs/FIX-078-usage-template-editor-polish/spec.md`

## Summary

Fix four related UI defects: unlimited Business chat-link sends display, remove noisy Notification column fromUsage limits list, reuse Summernote HTML editor for Events email body templates, and make confirmation email codecentered/bold/18px.Z

## Technical context

**Language/version**: C# / .NET 8  
**Basic dependencies**: ASP.NET Core MVC, Razor Views, EF Core, Identity, Serilog, Bootstrap/INSPINIA, Font Awesome, Summernote already loaded by Chat template editor  
**Warehouse**: existing MS SQL through EF Core; no Database project changes  
**Testing**: `dotnet test` for `Portal.Tests`; Playwright UI tests in `Portal.UiTests` through `UiBrowserLauncher.cs`  
**Target platform**: ASP.NET Core MVC web application  
**Type of project**: MVC/Razor modular monolith  
**Productivity objectives**: no new queries; display-only formatting and existing editor initialization  
**Limitations**: no new UI framework/build pipeline, no tariff/schema/accounting changes  
**Scale/volume**: one Usage view/model/service slice, one Chat Template editor modal script/markup slice, one branded email template style change, focused tests

## Constitutional review

- **Architecture of MVC/Razor**: PASS - changes stay in Razor, view models/services and tests.
- **BRD Product.Name counted**: PASS - improves MVP usage visibility and notification setup.
- **Feature Backlog item selected**: PASS - related `FB-032`, `FB-041`, `FB-012`, `FB-014`, `FB-043`.
- **Feature Backlog Closeout Planned**: NOT APPLICABLE.
- **Bug Backlog item selected for bugfix**: PASS - `docs/Bug-Backlog.md` item `FIX-078`.
- **Spec/branch naming complies with FB/FIX rule n**: PASS - `FIX-078-usage-template-editor-polish`.
- **Dedicated git branch created for bugfix**: PASS - current branch `FIX-078-usage-template-editor-polish`.
- **Final commit for bugfix scheduled**: PASS - `fix(FIX-078): usage-template-editor-polish`, stage only fix files.
- **MVP/US market/out-of-scope checked**: PASS.
- **UI/navigation agreed to plan**: PASS - owner specified exact UI changes.
- **Visual style of INSPINIA/Bootstrap/Font Awesome saved**: PASS.
- **Portal UI Conventions Complied with**: PASS - existing tabs/modals/notifications remain.
- **UILib examples reviewed for UI/navigation**: PASS - `UILib/table_basic.html`, `UILib/form_editors.html`, `UILib/modal_window.html`.
- **UI tests for UI changes scheduled**: PASS - `Portal.UiTests/FIX-078-usage-template-editor-polish.cs`.
- **Pre-fix UI reproduction for bugfix executed/planned**: PASS - same file/filter before production change.
- **Post-fix UI regression scheduled for bugfix**: PASS - same filter after implementation.
- **Playwright browser-launch contract saved**: PASS - use `UiBrowserLauncher.LaunchAsync`.
- **No accidental complication/distributed components**: PASS.
- **Security/config/data Rules Complied with**: PASS.
- **`.env.example` Updated for New Connections/Integrations**: NOT APPLICABLE.
- **Database Project: Source of Truth for Schema**: NOT APPLICABLE - no schema change.
- **Database project does not include environment-specific SQL security bindings**: NOT APPLICABLE.
- **SSDT/MSBuild check selected correctly**: NOT APPLICABLE - no `.sqlproj` change; app build is enough.
- **Business settings/tariffs are stored in the database**: PASS - existing DB sentinel remains.
- **Schema sync with remote target database planned**: NOT APPLICABLE.
- **EF Core Models and Database Project aligned**: NOT APPLICABLE.
- **Logging and error handling planned**: PASS - existing logs sufficient.
- **Runtime service debug panel applied correctly**: NOT APPLICABLE.
- **Tests/tests added or scheduled**: PASS.
- **Documentation and specifications in Russian**: PASS.

## Structure of the project

### Documentation of this feature

```text
specs/FIX-078-usage-template-editor-polish/
├── spec.md
├── plan.md
├── quickstart.md
└── tasks.md
```

### Source code from the repository root

```text
Portal/
├── Models/Usage/UsageLimitViewModels.cs
├── Services/Usage/UsageLimitOverviewService.cs
├── Services/EmailTemplates/BrandedEmailTemplates.cs
├── Views/Usage/Index.cshtml
└── Views/Chats/
    ├── _EventsTab.cshtml
    ├── _EditorScripts.cshtml
    └── _EditorTabs.cshtml

Portal.Tests/
├── Usage/UsageLimitOverviewServiceTests.cs
├── EventNotifications/FB012_EventRecipientConfirmationTests.cs
└── EmailTemplates/BrandedEmailTemplatesTests.cs

Portal.UiTests/
└── FIX-078-usage-template-editor-polish.cs
```

**Decision on structure**: keep formatting in usage view model/service; reuse existing editor JavaScript helpers; keep email style in shared branded template helper.

## Phase 0: Research

- Existing Subscription cards already format `value >= int.MaxValue` as `Unlimited`; replicate this presentation contract for Usage.
- Notifications tab uses Summernote through `_EditorScripts.cshtml`; generalize initializer to both client notification and event body editors.
- Confirmation email uses `BrandedEmailTemplates.BuildFallback`; adjust fallback value style for all branded fallback values to the requested readable format.

## Phase 1: Design

**Data model**: no new EF or Database model.

**Contracts**: UI contract: Usage row displays `Unlimited`; usage list omits `Notification`; Events modal has `.note-editor`; email fallback value has `font-size:18px`, `font-weight:700`, `text-align:center`.

**Quick start/checkout**: see `quickstart.md` for pre/post UI, focused backend tests, build/no-schema/no-env checks and commit trace.

**Backlog closeout**: Not applicable.

**Agent context**: no AGENTS update needed; current context already references Portal bugfix process.

## Tracking complexity

No constitution violations or owner-approved complexity exceptions.
