# Implementation plan: Branded email templates

** Branch**: `FB-043-brand-email-templates` | **Date**: 2026-06-05 | ** Specification**: `specs/FB-043-brand-email-templates/spec.md`
**Input data**: specification from `specs/FB-043-brand-email-templates/spec.md`

## Summary

All found system email communications Portal should use a single branded HTML template based on`UILib/email_templates/chatby.html`: registration/email confirmation, forgotten password, `Default email invitation`, email notifications from chats, confirmation code forEvent subscriptions and usage limit alerts. The implementation adds a common renderer/shell for branded writing, translatesCurrent inline/default bodies on this shell, updates system/default seed for email invitation without damaging overwriteIt stores existing SMTP/Identity/LinkMessages/EventNotifications/Usage delivery flows.

## Technical context

**Language/version**: C# / .NET 8
**Basic dependencies**: ASP.NET Core MVC/Razor Pages, EF Core, ASP.NET Core Identity, Serilog, existing EmailTemplates/LinkMessages/EventNotifications/Usage services, Database SQL project
**Warehouse**: MS SQL via EF Core for business data; schema is managed by the `Database` project; seed/default content is expected to change for this feature, not schema diff
**Testing**: xUnit in `Portal.Tests`; Playwright UI tests in `Portal.UiTests` via common `Portal.UiTests/UiBrowserLauncher.cs`; `dotnet build`
**Target platform**: ASP.NET Core web application and HTML email clients
**Type of project**: ASP.NET Core MVC modular monolith
**Productivity objectives**: Email render runs in memory without additional external requests, runtime repair of custom templates and expensive per-send scans
**Limitations**: save Identity flow, existing delivery providers, placeholder validation/sanitization, route/layout/sidebar/topbar; do not change ZZXPH2Z templates; do not overwrite custom email templates
**Scale/volume**: account confirmation, forgot password, system/default email invitation, generated/default chat event email notifications, recipient confirmation email, usage limit alert email

## Constitutional review

GATE: must pass to Phase 0 research. Repeat after Phase 1 design. *

- **Architecture of MVC/Razor**: PASS. The changes remain in existing Portal and Razor Page handler services for forgotten password; there are no new frontend pipelines.
- **BRD Product.Name counted**: PASS. Ficha enhances branded customer communication for Product.Name and does not change core chat/session flows.
- **Feature Backlog item selected**: PASS. Added item `ZFB-043: Branded email templates' in `docs/Feature-Backlog.md`.
- **Feature Backlog Closeout Planned**: PASS. After successful implementation and validation, item `FB-043` will be upgraded from `[ ]` to `[x]` to final commit.
- **Bug Backlog item selected for bugfix**: Not APPLICABLE. This is a backlog feature, not `FIX-XXX`.
- **Spec/branch naming complies with FB/FIX rule n**: PASS. Specification and branch use `FB-043-brand-email-templates`.
- **Dedicated git branch created for bugfix**: NOT APPLICABLE.
- **Final commit for bugfix scheduled**: NOT APPLICABLE.
- **MVP/US market/out-of-scope checked**: PASS. Scope is limited to system email communications; SMS and webhooks remain out of scope.
- **UI/navigation agreed to plan**: PASS. Owner listed `UILib/email_templates/chatby.html` as an example for email templates; in-app navigation does not change.
- **Visual style of INSPINIA/Bootstrap/Font Awesome saved**: PASS. The internal UI Portal does not change; the email shell uses HTML/email-safe inline styles.
- **Portal UI Conventions Complied with**: Not APPLICABLE. Tabs, confirmation dialogs and notifications are not added.
- **UILib examples reviewed for UI/navigation**: PASS. `UILib/email_templates/chatby.html` has been verified as a target email reference, as well as related email examples `UILib/email_template.html`, `UILib/mail_detail.html`, `UILib/mail_compose.html`; no navigation solution is required.
- **UI tests for UI changes scheduled**: PASS. Update/add `Portal.UiTests/FB-043-brand-email-templates.cs` for end-to-end flows where Portal already initiates registration/send-link/event/usage communication; check `GET http://localhost:64921/Chats` before launch and raise compose if necessary.
- **Pre-fix UI reproduction for bugfix executed/planned**: NOT APPLICABLE.
- **Post-fix UI regression scheduled for bugfix**: NOT APPLICABLE.
- **Playwright browser-launch contract saved**: PASS. Feature-specific UI tests should use `UiBrowserLauncher`, without direct `playwright.Chromium.LaunchAsync(...)`.
- **No accidental complication/distributed components**: PASS. Add one shared email renderer/helper, without new delivery services or distributed components.
- **Security/config/data Rules Complied with**: PASS. Dynamic values are encoded, reset/confirmation tokens are not logged, previews remain sanitized/truncated, secrets and new config keys are not added.
- **`.env.example` Updated for New Connections/Integrations**: Not APPLICABLE. There are no new connections, providers and env variables.
- **Database Project: Source of Truth for Schema**: PASS. Database project remains the source of truth; only seed content update is expected in `Database/Scripts/SeedLinkMessageTemplates.sql`.
- **Business settings/tariffs are stored in the database**: Not APPLICABLE. Ficha does not change rates or business settings.
- **Schema sync with remote target database planned**: Not APPLICABLE. Schema diff is not expected; quickstart includes checking that changes are only in seed/default content.
- **EF Core Models and Database Project aligned**: Not APPLICABLE. No new EF models and schema objects are planned.
- **Logging and error handling planned**: PASS. Delivery error handling remains in current services; the new render logic does not have to disclose tokens or PII.
- **Runtime service debug panel applied correctly**: Not APPLICABLE. Extended debug panel is not required.
- **Tests/tests added or scheduled**: PASS. unit/integration tests are planned for renderer and all communications affected, plus relevant UI flow checks.
- **Documentation and specifications in Russian**: PASS. Spec Kit artifacts are conducted in Russian.

## Structure of the project

### Documentation of this feature

```text
specs/FB-043-brand-email-templates/
├── spec.md
├── plan.md
├── research.md
├── data-model.md
├── quickstart.md
├── contracts/
│   └── email-rendering-contract.md
└── tasks.md
```

### Source code from the repository root

```text
Portal/
├── Areas/Identity/Pages/Account/ForgotPassword.cshtml.cs
├── Services/EmailTemplates/
│   └── AccountEmailTemplates.cs
├── Services/LinkMessages/
│   ├── LinkMessageTemplateService.cs
│   └── LinkMessageRenderer.cs
├── Services/EventNotifications/
│   ├── EventNotificationSettingsService.cs
│   ├── EventTemplateRenderer.cs
│   └── EventRecipientConfirmationService.cs
└── Services/Usage/
    └── UsageLimitEmailSender.cs

Database/
├── Scripts/SeedLinkMessageTemplates.sql
└── dbo/PostDeployment/SeedSettings.sql

Portal.Tests/
├── EmailTemplates/
├── LinkMessages/
├── EventNotifications/
└── Usage/

Portal.UiTests/
└── FB-043-brand-email-templates.cs
```

**Decision on structure**: A generic branded email shell is placed next to existing email template helpers in`Portal/Services/EmailTemplates`. Flow-specific services transmit heading/body/action/fallback/security content to it. LinkMessages and EventNotifications retain theirplaceholder renderers and validation rules; seed for `Default email invitation` is updated via Database script, without changing the schema.

## Phase 0: Research

- Shared branded email shell: confirm the transfer of visual structure from `UILib/email_templates/chatby.html` to email-safe C# renderer with inline styles/table layout and without external assets.
- Account flows: Define a common path for email confirmation and forgotten password so that both emails use the same branded helper and store Identity token handling.
- Link invitation defaults: design a branded HTML body that retains the mandatory `{{link_url}}` placeholder and supports ZZXPH1ZZ/ZZXPH2ZZ.
- Event notifications: determine which generated/default event templates are being updated and confirm that stored user custom bodies are not overwritten.
- Usage alerts: confirm the content model for the quota/plan/usage URL and save the existing preview/logging behavior.
- Database: confirm that you only need a seed update for system/default email template, without schema compare/sync.

## Phase 1: Design

**Data model**: no new EF/Core models and tables. Designed conceptual content model `BrandedEmailMessage` for renderer, flow-specific input models for account/link/event/usage letters and invariants for placeholder/body validation.

**Contracts**: see `specs/FB-043-brand-email-templates/contracts/email-rendering-contract.md`. The contract covers HTML output, required placeholders, security/PII rules, seed update for `Default email invitation` and verification expectations for each email flow.

**Quick start/checkout**: see `specs/FB-043-brand-email-templates/quickstart.md`. Minimum set: `dotnet build`, targeted `Portal.Tests`, readiness check `http://localhost:64921/Chats`, then `Portal.UiTests` with filter for `FB-043-brand-email-templates` through `Portal.UiTests/portal-ui.local.runsettings`.

**Backlog closeout**: after successful implementation and validation update exactly the `FB-043` string to `docs/Feature-Backlog.md` with `[ ]` on`[x]` until final commit. If implementation or verification is blocked, leave `[ ]` and specifyBlocker in the final report.

**Agent context**: Update `AGENTS.md` between `<!-- SPECKIT START -->` and `<!-- SPECKIT END -->` to reference `specs/FB-043-brand-email-templates/plan.md`.

## Tracking complexity

There are no violations of the Constitution or agreed complications.
