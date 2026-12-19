# Implementation plan: Email confirmation registration toast

** Branch**: `FIX-019-email-confirmation-registration-toast` | **Date**: 2026-05-24 | ** Specification**: [spec.md](spec.md)
**Input data**: specification from `specs/FIX-019-email-confirmation-registration-toast/spec.md`

## Summary

FIX-019 returns the success message on the email confirmation page for the new user, but leaves the protectionFIX-016: The message is not stored in TempData and is not displayed after login in Portal notification stack.

## Technical context

**Language/version**: C# / .NET 8
**Basic dependencies**: ASP.NET Core Razor Pages, Identity, EF Core, Bootstrap/INSPINIA, Playwright
**Warehouse**: MS SQL via EF Core; no schema changes required
**Testing**: `Portal.Tests/Auth/ConfirmEmailBootstrapTests.cs`; `Portal.UiTests/FIX-019-email-confirmation-registration-toast.cs` via `UiBrowserLauncher`
**Target platform**: ASP.NET Core MVC/Razor Portal
**Type of project**: ASP.NET Core MVC modular monolith
**Productivity objectives**: No additional DB roundtrips; only page model message assignment
**Limitations**: Save `ConfirmEmail` anonymous flow, Identity confirmation, profile/role bootstrap, no TempData success notification after login
**Scale/volume**: scoped Razor Page model/test update, no schema/config/UI framework changes

## Constitutional review

GATE: passed to Phase 0 research. Retest after Phase 1 design: PASS. *

- **Architecture of MVC/Razor**: PASS - The change remains in the existing Razor Page.
- **BRD Product.Name counted**: PASS - auth onboarding from the registration and login section.
- **Feature Backlog item selected**: PASS is associated with `FB-003`.
- **Feature Backlog Closeout Planned**: NOT APPLICABLE - bugfix.
- **Bug Backlog item selected for bugfix**: PASS - `docs/Bug-Backlog.md`, item `FIX-019`, open to evidence/checks/commit.
- **Spec/branch naming complies with FB/FIX rule n**: PASS - `FIX-019-email-confirmation-registration-toast`.
- **Dedicated git branch created for bugfix**: PASS is the current branch of `FIX-019-email-confirmation-registration-toast`.
- **Final commit for bugfix scheduled**: PASS - `fix(FIX-019): email-confirmation-registration-toast`, stage only fix files.
- **MVP/US market/out-of-scope checked**: PASS - Auth onboarding is included in MVP.
- **UI/navigation agreed to plan**: PASS - owner specified exact behavioral split.
- **Visual style of INSPINIA/Bootstrap/Font Awesome saved**: PASS - existing account page card remains.
- **Portal UI Conventions Complied with**: PASS - no TempData notification after login; existing notifications contract preserved.
- **UILib examples reviewed for UI/navigation**: PASS - `UILib/notifications.html`, `UILib/toast_notifications.html`.
- **UI tests for UI changes scheduled**: PASS - `Portal.UiTests/FIX-019-email-confirmation-registration-toast.cs`.
- **Pre-fix UI reproduction for bugfix executed/planned**: PASS - expected fail before production fix on missing confirmation success text.
- **Post-fix UI regression scheduled for bugfix**: PASS - same filter expected pass.
- **Playwright browser-launch contract saved**: PASS - UI test uses `UiBrowserLauncher`.
- **No accidental complication/distributed components**: PASS - no new notification framework or auth abstraction.
- **Security/config/data Rules Complied with**: PASS - no secrets/config/data changes.
- **`.env.example` Updated for New Connections/Integrations**: NOT APPLICABLE.
- **Database Project: Source of Truth for Schema**: NOT APPLICABLE - no schema changes.
- **Business settings/tariffs are stored in the database**: NOT APPLICABLE.
- **Schema sync with remote target database planned**: NOT APPLICABLE.
- **EF Core Models and Database Project aligned**: NOT APPLICABLE.
- **Logging and error handling planned**: PASS - existing logs preserved; no token logging.
- **Runtime service debug panel applied correctly**: NOT APPLICABLE.
- **Tests/tests added or scheduled**: PASS.
- **Documentation and specifications in Russian**: PASS.

## Structure of the project

### Documentation of this feature

```text
specs/FIX-019-email-confirmation-registration-toast/
├── spec.md
├── plan.md
├── quickstart.md
└── tasks.md
```

### Source code from the repository root

```text
Portal/
└── Areas/Identity/Pages/Account/ConfirmEmail.cshtml.cs

Portal.Tests/
└── Auth/ConfirmEmailBootstrapTests.cs

Portal.UiTests/
└── FIX-019-email-confirmation-registration-toast.cs
```

**Decision on structure**: success copy belongs to `ConfirmEmailModel` as page-local state; `ConfirmEmail.cshtml` already renders `Model.StatusMessage`, so Razor markup should not need behavioral changes.

## Phase 0: Research

- FIX-016 removed the success `StatusMessage` from `ConfirmEmailModel` to prevent a TempData notification after login.
- `ConfirmEmailModel.StatusMessage` is currently a plain property, not `[TempData]`, so setting it on the success branch is page-local and will not survive the Login navigation.
- `ConfirmEmail.cshtml` already renders `Model.StatusMessage` above the Login button.
- `_NotificationStack.cshtml` only reads TempData keys; page-local Razor Page properties do not appear in Portal notifications after login.
- Existing error/bootstrap failure messages must remain page-local and safe.
- Schema/config changes are not needed.

## Phase 1: Design

**Data model**: no database changes. Keep using `IdentityUser`, `UserProfile`, and `IdentityRole`.

**Contracts**:
- Successful `ConfirmEmail` sets page-local `StatusMessage = "Email address confirmed."`.
- `ConfirmEmailModel.StatusMessage` remains without `[TempData]`.
- Login after confirmation does not render `Email address confirmed.` or the FIX-016 legacy text in `.portal-notification-message`.
- Invalid token and bootstrap failure messages remain unchanged.

**Quick start/checkout**: [quickstart.md](quickstart.md) records pre-fix UI fail, backend regression, build, post-fix UI pass, no-schema/security checks and final commit hash/blocker.

**Backlog closeout**: Bug Backlog moves to `[x]` only after pre/post UI trace, backend/build checks, no-schema check and final commit.

**Agent context**: `AGENTS.md` updated between Spec Kit markers to this plan.

## Tracking complexity

No violation of the constitution.
