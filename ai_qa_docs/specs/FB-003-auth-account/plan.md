# Implementation Plan: Authentication and Account

**Branch**: `FB-003-auth-account` | **Date**: 2026-04-29 | **Spec**: [spec.md](spec.md)  
**Input**: specification from `/specs/FB-003-auth-account/spec.md`

**Note**: This plan was created by the `/speckit.plan` team after the FB-003 specification. The clarification of `/speckit.clarify` was started, but the user moved to planning; the controversial behavior of email delivery failure is recorded as a planning decision: if a confirmation email is unsuccessful, the newly created Identity user must be deleted so as not to leave a stuck unconfirmed account.

## Summary

FB-003 fixes the current email/password registration flow on the ASP.NET Core Identity, improves confirmation email to a full HTML template, makes email delivery errors diagnosable and plans Google OAuth/account linking on existing Identity Razor Pages. The database diagram does not change: existing Identity tables and `dbo.UserProfile` are used; EF migrations are not added.

## Technical Context

**Language/Version**: C# / .NET 8  
**Primary Dependencies**: ASP.NET Core MVC/Razor Pages, ASP.NET Core Identity, EF Core, MS SQL, Serilog, Bootstrap/INSPINIA for existing pages; Google OAuth will require ZZXPH0Z  
*Storage**: common MS SQL base; Identity schema source of truth remains `Database`; no new schema objects required for FB-003  
**Testing**: `dotnet test Portal.Tests/Portal.Tests.csproj --no-restore`, `dotnet build Portal/Portal.csproj --no-restore`; complete `dotnet build Portal.sln` is blocked by the local absence of SSDT targets for `Database.sqlproj` and must be verified via Visual Studio/MSBuild with SSDT  
**Target Platform**: Portal ASP.NET Core web app on.NET 8  
**Project Type**: ASP.NET Core MVC/Razor modular monolith in current Solution  
**Performance Goals**: confirmation email template generation is performed in-process; login/registration UI must remain interactive without additional step beyond SMTP/OAuth roundtrip  
**Constraints**: save route `{controller=Home}/{action=Main}/{id?}`, layout/sidebar/topbar, existing Identity flow, Database-project schema workflow; do not add custom password hashing, EF migrations, new plaintext secrets or new navigation entries  
**Scale/Scope**: email/password baseline, confirmation email template, delivery diagnostics, account bootstrap, Google OAuth sign-in/linking; SMS OTP, billing, tariff enforcement and full secret migration remain outside scope

## Constitution Check

GATE: must pass to Phase 0 research. Repeat after Phase 1 design. *

- **Architecture of MVC/Razor**: PASS uses existing Identity Razor Pages and current Portal boundaries.
- **BRD Product.Name counted**: PASS - implemented by `docs/Product.Name-BRD.md` Section 5.1 and user stories US-001/US-002.
- **Feature Backlog item selected**: PASS - `docs/Feature-Backlog.md` item `ZFB-003: Authentication and account'.
- **MVP/US market/out-of-scope checked**: PASS is an MVP foundation for the U.S. market; SMS OTP and billing are outside the current slice.
- **UI/navigation agreed to plan**: PASS spec captures the use of existing account pages without new navigation entries; Google button is placed on existing Login/Register pages.
- **Visual style of INSPINIA/Bootstrap/Font Awesome saved**: Web UI does not change layout; email HTML uses inline email-safe styles.
- **No accidental complication/distributed components**: PASS – No microservices, queues or separate auth services are added.
- **Security/config/data Rules Complied with**: PASS with known debt - no new secrets are added; existing tracked SMTP/Elastic/DB secrets are documented as FB-021 debt.
- **Database Project: Source of Truth for Schema**: PASS - schema diff is missing.
- **Business settings/tariffs are stored in the database**: NOT APPLICABLE - FB-003 does not add business settings; OAuth credentials are bootstrap/secret configuration.
- **Schema sync with remote target database planned**: NOT APPLICABLE - no new schema objects; no diff is checked.
- **EF Core Models and Database Project aligned**: PASS – Existing Identity Objects and `UserProfile` are used.
- **Logging and error handling planned**: PASS - delivery failures, auth events and OAuth failures logged without ZZXPH0Z
- **Tests/tests added or scheduled**: PASS template unit tests added; linking/auth branching tests scheduled
- **Documentation and specifications in Russian**: PASS.

## Project Structure

### Documentation (this feature)

```text
specs/FB-003-auth-account/
├── spec.md
├── plan.md
├── research.md
├── data-model.md
├── quickstart.md
├── contracts/
│   └── auth-account-contract.md
├── checklists/
│   └── requirements.md
└── tasks.md
```

### Source Code (repository root)

```text
Portal/
├── Areas/Identity/Pages/Account/
│   ├── Register.cshtml.cs
│   ├── Login.cshtml.cs
│   ├── Register.cshtml
│   └── Login.cshtml
├── Services/
│   ├── EmailService.cs
│   └── EmailTemplates/AccountEmailTemplates.cs
└── Data/ApplicationDbContext.cs

Portal.Tests/
└── EmailTemplates/AccountEmailTemplatesTests.cs
```

**Structure Decision**: FB-003 affects only Identity account pages, email service/template helper, tests and spec documentation. `Database/` does not change because the existing Identity schema already contains the necessary tables for local and external logins.

## Phase 0: Research

- Resolved: email/password and confirmation token flow remain on the standard ASP.NET Core Identity.
- Resolved: confirmation email template is generated by server helper class with inline CSS, full HTML document, CTA button, fallback URL and safety text.
- Resolved: confirmation URL must be HTML-encode before inserting into `href` and fallback text.
- Resolved: in case of email delivery failure, the new Identity user must be deleted through the Identity API, the error must be logged and the user must see the registration error, not the false "check your mailbox" page.
- Resolved: Google OAuth must use existing Identity external login schema; provider credentials are not stored in tracked files.
- Resolved: If Google returns a verified email matching an existing local account, the external login links to that Identity user; if the email is not verified or missing, the login is rejected.
- Resolved: Google-only account without local password when password login receives a neutral prompt to use Google sign-in.

## Phase 1: Design

**Data model**: `IdentityUser`, `AspNetUserLogins`, `AspNetRoles`, `AspNetUserRoles`, `UserProfile` are used; there are no new EF models and Database objects.

**Contracts**: internal user-facing contract is described in [contracts/auth-account-contract.md](Zcontracts/auth-account-contract.md): registration, confirmation email, password login, Google negative OAuth linking and flows.

**Quickstart/checks**: [quickstart.md](Zquickstart.md) captures `dotnet test`, `dotnet build Portal`, manual auth checks, no-navigation-change check, no-schema-change check and full Solution build blocker for SSDT.

**Agent context**: `AGENTS.md` already points to `specs/FB-003-auth-account/plan.md` between `<!-- SPECKIT START -->` and `<!-- SPECKIT END -->`.

## Post-Design Constitution Check

- **Architecture of MVC/Razor**: PASS design remains within existing Identity Razor Pages and services.
- **BRD Product.Name counted**: PASS registration, email confirmation, password login and Google OAuth cover BRD 5.1.
- **Feature Backlog item selected**: PASS - FB-003.
- **MVP/US market/out-of-scope checked**: PASS - SMS OTP, billing and full secret migration are not mixed with features.
- **UI/navigation agreed to plan**: There are no new pages/navigation entries.
- **Visual style of INSPINIA/Bootstrap/Font Awesome saved**: PASS.
- **No accidental complication/distributed components**: PASS.
- **Security/config/data Rules Complied with**: PASS with known debt FB-021.
- **Database Project: Source of Truth for Schema**: PASS - schema changes absent.
- **Business settings/tariffs are stored in the database**: NOT APPLICABLE.
- **Schema sync with remote target database planned**: NOT APPLICABLE.
- **EF Core Models and Database Project aligned**: PASS.
- **Logging and error handling planned**: PASS.
- **Tests/tests added or scheduled**: PASS.
- **Documentation and specifications in Russian**: PASS.

## Complexity Tracking

> Complete only if there are violations of the Constitution Check that have been explicitly agreed upon.

| Violation | Why Needed | Simpler Alternative Rejected Because |
|-----------|------------|-------------------------------------|
| No. | Not applicable. | Not applicable. |
