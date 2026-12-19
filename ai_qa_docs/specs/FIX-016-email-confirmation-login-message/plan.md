# Email confirmation login message cleanup

** Branch**: `FIX-016-email-confirmation-login-message` | **Date**: 2026-05-24 | ** Specification**: [spec.md](spec.md)  
**Input data**: specification from `specs/FIX-016-email-confirmation-login-message/spec.md`

## Summary

FIX-016 removes email confirmation success-copy from the first-login notification flow. Technically successful path `ConfirmEmail`You should write customer-facing text in TempData, and the Razor page should not render an empty success placeholder. Error/bootstrapZZFailure messages remain.

## Technical context

**Language/version**: C# / .NET 8  
**Basic dependencies**: ASP.NET Core MVC/Razor Pages, Identity, EF Core, Serilog, Bootstrap/INSPINIA, xUnit, Playwright  
**Warehouse**: MS SQL via EF Core; no schema changes required  
**Testing**: `Portal.Tests/Auth/ConfirmEmailBootstrapTests.cs`; `Portal.UiTests/FIX-016-email-confirmation-login-message.cs` via `UiBrowserLauncher`  
**Target platform**: ASP.NET Core MVC Portal  
**Type of project**: ASP.NET Core MVC/Razor Pages modular monolith  
**Productivity objectives**: No additional requests for login flow  
**Limitations**: save Identity confirmation, role/profile bootstrap, account layout, notification stack conventions; do not add a new UI framework or route  
**Scale/volume**: scoped auth UI copy/TempData fix, backend regression and UI trace

## Constitutional review

GATE: passed to Phase 0 research. Retest after Phase 1 design: PASS. *

- **Architecture of MVC/Razor**: The change remains in the existing Identity Razor Page.
- **BRD Product.Name counted**: PASS - corresponds to BRD registration/login flow and US-001/US-002.
- **Feature Backlog item selected**: PASS is associated with `FB-003`.
- **Feature Backlog Closeout Planned**: Not APPLICABLE is a bugfix.
- **Bug Backlog item selected for bugfix**: PASS - `docs/Bug-Backlog.md`, item `FIX-016`, open to pre/post trace and commit.
- **Spec/branch naming complies with FB/FIX rule n**: PASS - `FIX-016-email-confirmation-login-message`.
- **Dedicated git branch created for bugfix**: PASS is the current branch of `FIX-016-email-confirmation-login-message`.
- **Final commit for bugfix scheduled**: PASS - `fix(FIX-016): email-confirmation-login-message`, stage only fix files.
- **MVP/US market/out-of-scope checked**: PASS - Auth onboarding is included in MVP.
- **UI/navigation agreed to plan**: PASS - The owner requested that the specific message be removed.
- **Visual style of INSPINIA/Bootstrap/Font Awesome saved**: PASS - layout/style does not change.
- **Portal UI Conventions Complied with**: PASS - notification stack does not receive an unnecessary success message.
- **UILib examples reviewed for UI/navigation**: PASS - `UILib/notifications.html`.
- **UI tests for UI changes scheduled**: PASS - `Portal.UiTests/FIX-016-email-confirmation-login-message.cs`.
- **Pre-fix UI reproduction for bugfix executed/planned**: PASS - expected fail before production fix.
- **Post-fix UI regression scheduled for bugfix**: PASS - same filter expected pass after fix.
- **Playwright browser-launch contract saved**: PASS - test uses `UiBrowserLauncher`.
- **No accidental complication/distributed components**: PASS.
- **Security/config/data Rules Complied with**: PASS - no token/logging exposure.
- **`.env.example` Updated for New Connections/Integrations**: NOT APPLICABLE.
- **Database Project: Source of Truth for Schema**: NOT APPLICABLE - no schema changes.
- **Business settings/tariffs are stored in the database**: NOT APPLICABLE.
- **Schema sync with remote target database planned**: NOT APPLICABLE.
- **EF Core Models and Database Project aligned**: NOT APPLICABLE.
- **Logging and error handling planned**: PASS - existing logs preserved.
- **Runtime service debug panel applied correctly**: NOT APPLICABLE.
- **Tests/tests added or scheduled**: PASS.
- **Documentation and specifications in Russian**: PASS.

## Structure of the project

### Documentation of this feature

```text
specs/FIX-016-email-confirmation-login-message/
├── spec.md
├── plan.md
├── quickstart.md
└── tasks.md
```

### Source code from the repository root

```text
Portal/
└── Areas/Identity/Pages/Account/
    ├── ConfirmEmail.cshtml
    └── ConfirmEmail.cshtml.cs

Portal.Tests/
└── Auth/ConfirmEmailBootstrapTests.cs

Portal.UiTests/
└── FIX-016-email-confirmation-login-message.cs
```

**Decision on structure**: The fix stays in the Identity confirm page because it defines the `StatusMessage`; the tests remain in the auth/backend and feature-specific UI file.

## Phase 0: Research

- Success confirmation text is now set to `[TempData] StatusMessage`, which can survive confirm/login pages and get into shared notification stack after authorization.
- `Identity/Account/Login` uses account layout without notification stack, so TempData can be saved to the first authorized layout.
- Error/bootstrap failure messages must remain a request-local customer-facing copy.
- UI test requires valid confirmation token; for local trace test-generated token must use the same DataProtection key ring/application discriminator as the running Portal.
- Schema/config changes are not required.

## Phase 1: Design

**Data model**: unchanged; existing `IdentityUser`, `IdentityRole`, `UserProfile` are used.

**Contracts**: success email confirmation no longer emits a customer-facing `StatusMessage`; failure paths still expose safe message on confirmation page.

**Quick start/checkout**: [quickstart.md] (quickstart.md) records pre-fix fail, backend regression, build, post-fix UI pass and no-schema check.

**Backlog closeout: Bug Backlog is translated to `[x]` only after pre/post UI trace, backend/build checks and final commit.

**Agent context**: `AGENTS.md` is updated to `specs/FIX-016-email-confirmation-login-message/plan.md`.

## Tracking complexity

No violation of the constitution.
