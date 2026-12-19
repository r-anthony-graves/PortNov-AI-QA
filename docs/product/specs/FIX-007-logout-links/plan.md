# Implementation plan: Logout links

**Branch**: `FIX-007-logout-links` | **Date**: 2026-05-17 | **Spec**: [spec.md](spec.md)
**Input**: specification from `specs/FIX-007-logout-links/spec.md`

## Summary

Correct both Portal logout entry point: topbar `Log out` and sidebar dropdown `User settings -> Logout` must perform secure POSTsign-out via Identity and no longer generate the URL of the current MVC page like `/Chats/Edit?page=%2F`. Add to production correctionPlaywright diagnostic/reproduction, then enter the minimum MVC logout endpoint and switch shared partials to a stable route.

Completed 2026-05-17: added `AccountController.Logout` (`POST /Account/Logout`) with `[Authorize]`, antiforgery and `SignInManager.SignOutAsync()`. `_TopNavbar`, `_Navigation`, `_LoginPartial` andIdentity logout page is switched to MVC POST form. Pre-fix UI trace recorded broken topbar returnUrl and `href="#"`dropdown; post-fix UI regression and backend security regression pass.

## Technical Context

**Language/Version**: C# / .NET 8, Razor Views
**Primary Dependencies**: ASP.NET Core MVC, Identity, Razor Views, Bootstrap/INSPINIA, Font Awesome, Playwright in `Portal.UiTests`
**Storage**: Database project remains unchanged
**Testing**: `dotnet build Portal/Portal.csproj`; `dotnet test Portal.Tests/Portal.Tests.csproj --filter "FullyQualifiedName~Logout"`; `dotnet test Portal.UiTests/Portal.UiTests.csproj --settings Portal.UiTests/portal-ui.local.runsettings --filter FullyQualifiedName~FIX_007_logout_links`
**Target Platform**: Portal authorized layout/topbar/sidebar
**Project Type**: ASP.NET Core MVC/Razor modular monolith
*Performance Goals**: No additional DB queries; logout endpoint only invokes Identity sign-out.
**Constraints**: Save default route `{controller=Home}/{action=Main}/{id?}`, existing Identity login/register pages, shared layout/sidebar/topbar, no schema changes, no GET logout link.
**Scale/Scope**: `Portal/Controllers/AccountController.cs`, `Portal/Views/Shared/_TopNavbar.cshtml`, `Portal/Views/Shared/_Navigation.cshtml`, `Portal/Views/Shared/_LoginPartial.cshtml`, `Portal/Areas/Identity/Pages/Account/Logout.cshtml`, `Portal.Tests/Auth/*`, `Portal.UiTests/FIX-007-logout-links.cs`, Spec Kit docs.

## Constitution Check

- **Architecture of MVC/Razor**: PASS - The fix remains in the existing MVC/Razor Portal.
- **BRD Product.Name counted**: PASS - account authentication flow from ZZXPH0Z
- **Feature Backlog item selected**: PASS – “FB-003: Authentication and Account”
- **Bug Backlog item selected for bugfix**: PASS - `docs/Bug-Backlog.md`, `FIX-007`, closed 2026-05-17.
- **Spec/branch naming complies with FB/FIX rule n**: PASS - `FIX-007-logout-links`.
- **MVP/US market/out-of-scope checked**: PASS - secure account logout is MVP baseline.
- **UI/navigation agreed to plan**: PASS - External UI is saved, route/action is corrected.
- **Visual style of INSPINIA/Bootstrap/Font Awesome saved**: PASS.
- **Portal UI Conventions Complied with**: PASS - logout as state-changing POST form; tabs/confirmation/notifications not applicable.
- **UI tests for UI changes scheduled**: PASS - `Portal.UiTests/FIX-007-logout-links.cs`, readiness `GET http://localhost:64921/Chats`.
- **Pre-fix UI reproduction for bugfix executed/planned**: PASS - test captures broken topbar action/dropdown link before production fix.
- **Post-fix UI regression scheduled for bugfix**: PASS - same suite validates topbar and dropdown sign-out after fix.
- **Playwright browser-launch contract saved**: PASS - use `UiBrowserLauncher`, no direct `Chromium.LaunchAsync` in feature test.
- **No accidental complication/distributed components**: PASS - no new services or frontend dependencies.
- **Security/config/data Rules Complied with**: PASS - `[Authorize]`, POST, antiforgery, Identity API, no secrets.
- **`.env.example` Updated for New Connections/Integrations**: NOT APPLICABLE.
- **Database Project: Source of Truth for Schema**: NOT APPLICABLE.
- **Business settings/tariffs are stored in the database**: NOT APPLICABLE.
- **Schema sync with remote target database planned**: NOT APPLICABLE.
- **EF Core Models and Database Project aligned**: NOT APPLICABLE.
- **Logging and error handling planned**: PASS - single PII-free logout info log.
- **Tests/tests added or scheduled**: PASS.
- **Documentation and specifications in Russian**: PASS.

## Project Structure

```text
specs/FIX-007-logout-links/
├── spec.md
├── plan.md
├── research.md
├── data-model.md
├── quickstart.md
├── contracts/
│   └── logout-route-contract.md
└── tasks.md

Portal/
├── Controllers/AccountController.cs
├── Views/Shared/
    ├── _TopNavbar.cshtml
    ├── _Navigation.cshtml
    └── _LoginPartial.cshtml
└── Areas/Identity/Pages/Account/Logout.cshtml

Portal.Tests/
└── Auth/LogoutRouteSecurityTests.cs

Portal.UiTests/
└── FIX-007-logout-links.cs
```

**Structure Decision**: Add a small MVC `AccountController.Logout` only for Portal layout controls so that shared MVC partials do notIt is based on the Razor Pages link generation. Existing Identity Razor Page `/Identity/Account/Logout` remains in place for Identity UIcompatibility.

## Phase 0: Research

- Root cause -> resolve by inspecting rendered form action from `Chats/Edit`: Razor Pages `asp-page` in MVC shared partial can fall back to current route with query `page=/`.
- Security pattern -> logout remains POST-only with antiforgery and Identity `SignInManager`.
- UI evidence strategy -> seed/open owned chat template, inspect topbar form action, inspect sidebar dropdown item, then execute both logout paths post-fix.

## Phase 1: Design

**Data model**: [data-model.md](data-model.md) confirms no EF/Database schema changes.

**Contracts**: [logout-route-contract.md](contracts/logout-route-contract.md) defines POST `/Account/Logout`, antiforgery and safe redirect behavior.

**Quickstart/checks**: [quickstart.md](quickstart.md) records pre/post UI commands, backend security test, build and schema status.

**Agent context**: after closing FIX-007 `AGENTS.md` is left in the current `specs/FB-014-send-link-templates/plan.md` working context; details of the closed bugfix are in this directory.

## Complexity Tracking

| Violation | Why Needed | Simpler Alternative Rejected Because |
|-----------|------------|-------------------------------------|
| No. | Not applicable. | Not applicable. |
