# Implementation plan: Sending links to customers

**Branch**: `FB-014-send-link-templates` | **Date**: 2026-05-15 | **Spec**: [spec.md](./spec.md)
**Input**: specification from `specs/FB-014-send-link-templates/spec.md`

**Note**: This plan was created by the `/speckit.plan` team for FB-014.

## Summary

Implement sending an existing chat link to one recipient from `Chats/Edit -> Links -> Actions -> Send` via modal with the choice of email/SMS transport andTemplate dropdown with automatic default template selection. Add sidebar to `Templates` for owner-scoped HTMLemail templates and plain text SMS templates, system fallback defaults, prohibition of deleting current user default withoutReplacement, safe HTML allowlist sanitization on save, real email delivery via SMTP-backed provider abstractionSMS via Twilio-backed abstraction and secure local/test delivery adapter. Accounting for successful provider-accepted shipmentsExecuted through existing `QuotaService` over `QuotaKeys.MonthlyMessages`; provider settings and transport limits remain database-backedthrough ZZXPH4ZZ/ZZXPH5ZZ, and bootstrap secrets only enter `.env.example` placeholders.

## Technical Context

**Language/Version**: C# / .NET 8  
**Primary Dependencies**: ASP.NET Core MVC, Razor Views, EF Core, Identity, Serilog, Bootstrap/INSPINIA, Font Awesome, `System.Net.Mail`/SMTP abstraction, Twilio-backed SMS abstraction, existing `IQuotaService`, existing `ISettingsReader`/`ProviderSettings`  
**Storage**: MS SQL via EF Core for link templates, send attempts, provider/business settings and quota usage scheme;managed by the `Database` project, then synchronized with the remote target database via schema compare/sync; EF migrationsforbidden  
**Testing**: `dotnet build Portal.sln`; `dotnet test Portal.Tests/Portal.Tests.csproj --filter FB014`; feature-specific Playwright tests in `Portal.UiTests/FB-014-send-link-templates.cs` via `Portal.UiTests/portal-ui.local.runsettings` after readiness check `GET http://localhost:64921/Chats`; UI browser launch only through `Portal.UiTests/UiBrowserLauncher.cs`  
**Target Platform**: ASP.NET Core MVC web application `Portal`; `ChatWebApp` does not receive new runtime UI changes in FB-014, but compose/env examples remain verifiable  
**Project Type**: ASP.NET Core MVC modular monolith with Database-project schema source of truth  
**Performance Goals**: `Templates` list and send modal open should be rendered in less than 1 second with available database andMVP templates; provider call may take longer, but user-facing submit must return accepted/failedstatus without silent failure; template rendering/sanitization is executed synchronously in request flow for one recipient  
**Constraints**: save route `{controller=Home}/{action=Main}/{id?}`, existing layout/sidebar/topbar/Identity flow, Database-project schema workflow, no EF migrations,no queues/background workers in FB-014, no new frontend framework/build pipeline, no raw provider secrets in code/logs.recipient values in logs  
**Scale/Scope**: one-recipient send flow only; new `Templates` management page; link row send modal/action; system/user templates; delivery provider abstractions; quota check/consume; send attempt history; backend/UI/schema/env verification; no campaigns, no scheduled/bulk send, no delivery receipts/retries beyond initial provider acceptance/failure

## Constitution Check

GATE: must pass to Phase 0 research. Repeat after Phase 1 design. *

- **Architecture of MVC/Razor**: PASS - feature stays inside `Portal` MVC/Razor controllers/views/services; no new backend app or frontend stack.
- **BRD Product.Name counted**: PASS - implements `docs/Product.Name-BRD.md` 5.7, 6.2 US-008, 5.0 and tariff/quota expectations from section 8.
- **Feature Backlog item selected**: PASS - `docs/Feature-Backlog.md`, `FB-014: Sending links to customers.
- **Bug Backlog item selected for bugfix**: NOT APPLICABLE - backlog feature, not `FIX-XXX`.
- **Spec/branch naming complies with FB/FIX rule n**: PASS - branch and spec dir are `FB-014-send-link-templates`.
- **MVP/US market/out-of-scope checked**: PASS - one-recipient email/SMS link send is MVP; campaigns/bulk/scheduled/retries/delivery receipts/team templates remain out of scope.
- **UI/navigation agreed to plan**: PASS - spec fixes `Chats/Edit -> Links -> Actions -> Send` modal and sidebar `Templates` page.
- **Visual style of INSPINIA/Bootstrap/Font Awesome saved**: PASS - use `_Layout`, `_Navigation`, `_TopNavbar`, `wrapper wrapper-content`, `ibox`, Bootstrap forms/tables/modal, Font Awesome icons.
- **Portal UI Conventions Complied with**: PASS - existing tabs pattern remains; delete template uses shared confirmation dialog; save/send outcomes use notification stack; no native `alert`/`confirm`.
- **UI tests for UI changes scheduled**: PASS - add `Portal.UiTests/FB-014-send-link-templates.cs`, readiness `GET http://localhost:64921/Chats`, compose startup if needed.
- **Pre-fix UI reproduction for bugfix executed/planned**: NOT APPLICABLE.
- **Post-fix UI regression scheduled for bugfix**: NOT APPLICABLE.
- **Playwright browser-launch contract saved**: PASS - feature-specific tests use `Portal.UiTests/UiBrowserLauncher.cs` and do not call `playwright.Chromium.LaunchAsync(...)` directly.
- **No accidental complication/distributed components**: PASS - no queues/background worker/microservice; provider calls are behind local services and limited to one-recipient request flow with local/test adapter.
- **Security/config/data Rules Complied with**: PASS - Identity owner checks, antiforgery POSTs, HTML sanitization, PII logging boundaries, provider secrets via secret references/environment placeholders.
- **`.env.example` Updated for New Connections/Integrations**: PASS - planned canonical placeholders for `LinkDelivery__Mode`, `LinkDelivery__Smtp__Host`, `LinkDelivery__Smtp__Port`, `LinkDelivery__Smtp__UseSsl`, `LinkDelivery__Smtp__FromEmail`, `LinkDelivery__Smtp__Username`, `LinkDelivery__Smtp__Password`, `LinkDelivery__Twilio__AccountSid`, `LinkDelivery__Twilio__AuthToken` and `LinkDelivery__Twilio__FromPhoneNumber` in `Portal/.env.example` and `Util/.env.portal.example`; `ChatWebApp` examples need only verification/no change unless implementation introduces shared variables.
- **Database Project: Source of Truth for Schema**: PASS - new template/send attempt/provider setting objects planned in `Database/dbo/Tables`, no EF migrations.
- **Business settings/tariffs are stored in the database**: PASS - transport enabled flags, provider setting references, SMS capability, `MonthlyMessages` quota and transport limits are DB-backed.
- **Schema sync with remote target database planned**: PASS - development/test MS SQL target via controlled schema compare/sync and post-sync smoke checks.
- **EF Core Models and Database Project aligned**: PASS - `ApplicationDbContext` DbSets/config and SQL objects updated together.
- **Logging and error handling planned**: PASS - Serilog events for template lifecycle, send attempts, quota/provider/rendering failures without secrets or raw recipient logs.
- **Tests/tests added or scheduled**: PASS - backend service/schema/config tests and Playwright UI flow planned.
- **Documentation and specifications in Russian**: PASS.

## Project Structure

### Documentation (this feature)

```text
specs/FB-014-send-link-templates/
├── spec.md
├── plan.md
├── research.md
├── data-model.md
├── quickstart.md
├── contracts/
│   ├── templates-ui-contract.md
│   ├── send-link-modal-contract.md
│   └── delivery-provider-contract.md
├── checklists/
│   └── requirements.md
└── tasks.md
```

### Source Code (repository root)

```text
Portal/
├── Controllers/
│   ├── ChatsController.cs                    # add send link modal/POST route in Links tab context
│   └── LinkMessageTemplatesController.cs     # new sidebar Templates CRUD/default/delete flows
├── Data/
│   └── ApplicationDbContext.cs               # DbSets/config for templates and send attempts
├── Models/
│   ├── ChatLinks/
│   │   └── ChatLinkViewModels.cs             # add send modal view model references if kept with links
│   └── LinkMessages/
│       ├── LinkMessageTemplateModels.cs      # EF models/enums
│       └── LinkMessageViewModels.cs          # Templates page and send modal view models
├── Services/
│   ├── LinkMessages/
│   │   ├── ILinkMessageTemplateService.cs
│   │   ├── LinkMessageTemplateService.cs
│   │   ├── ILinkMessageRenderer.cs
│   │   ├── LinkMessageRenderer.cs
│   │   ├── ILinkMessageDeliveryService.cs
│   │   ├── LinkMessageDeliveryService.cs
│   │   ├── IRecipientNormalizer.cs
│   │   ├── RecipientNormalizer.cs
│   │   ├── IHtmlTemplateSanitizer.cs
│   │   └── HtmlTemplateSanitizer.cs
│   ├── Delivery/
│   │   ├── ILinkDeliveryProvider.cs
│   │   ├── SmtpLinkDeliveryProvider.cs
│   │   ├── TwilioSmsLinkDeliveryProvider.cs
│   │   └── LocalTestLinkDeliveryProvider.cs
│   ├── Quotas/
│   │   └── QuotaContracts.cs                 # may add LinkSend source constants if needed
│   └── Settings/
│       └── SettingsReader.cs                 # read SMTP/Twilio/provider settings if needed
├── Views/
│   ├── Chats/
│   │   └── _LinksTab.cshtml                  # add Send action/modal trigger and modal host
│   ├── LinkMessageTemplates/
│   │   ├── Index.cshtml
│   │   ├── Create.cshtml
│   │   ├── Edit.cshtml
│   │   └── _Form.cshtml
│   └── Shared/
│       └── _Navigation.cshtml                # sidebar Templates item
└── wwwroot/
    └── js/
        └── link-message-send.js              # modal transport/template switching and preview hooks

Database/
└── dbo/Tables/
    ├── LinkMessageTemplates.sql
    ├── LinkSendAttempts.sql
    └── ProviderSettings.sql                  # seed/update SMTP/Twilio setting keys if not already present

Portal.Tests/
├── LinkMessages/
│   ├── LinkMessageTemplateServiceTests.cs
│   ├── LinkMessageRendererTests.cs
│   ├── LinkMessageDeliveryServiceTests.cs
│   ├── RecipientNormalizerTests.cs
│   ├── HtmlTemplateSanitizerTests.cs
│   └── LinkMessageSchemaTests.cs
└── Configuration/
    └── DeliveryConfigurationTests.cs

Portal.UiTests/
└── FB-014-send-link-templates.cs             # Templates page + Links send modal via UiBrowserLauncher
```

**Structure Decision**: Add a new `LinkMessages` feature area for templates/rendering/delivery because FB-014 spans `Chats/Edit -> Links` and the new sidebar `Templates` page. Keep `ChatsController` as owner of link-context send POSTs so existing link ownership and tab redirect behavior stay local to chat links. Add a separate `LinkMessageTemplatesController` for CRUD/default/delete because templates are account-level resources. Delivery provider implementations stay behind an internal abstraction; no controller talks directly to SMTP/Twilio.

## Phase 0: Research

- SMTP email provider choice -> resolved in [research.md](./research.md): implement production-capable SMTP-backed provider abstraction for MVP, including real SMTP send in `External` mode, and keep email API providers out of scope.
- SMS provider choice -> resolved in [research.md](./research.md): implement production-capable Twilio-backed SMS provider abstraction, including real Twilio send in `External` mode, gated by plan capability/provider settings.
- Local/test delivery behavior -> resolved in [research.md](./research.md): add local/test adapter selected by bootstrap env/runtime mode that records accepted attempts without external send.
- Template storage/default model -> resolved in [research.md](./research.md): store user/system templates in DB, enforce one active user default per owner/transport, use system fallback only before user default exists, block delete of current user default without replacement.
- HTML template safety -> resolved in [research.md](./research.md): sanitize email HTML on save using a safe allowlist and store/send only sanitized body.
- Recipient PII handling -> resolved in [research.md](./research.md): store full normalized recipient and masked display value in `LinkSendAttempt`, never log raw recipient.
- Quota integration -> resolved in [research.md](./research.md): call `IQuotaService.CheckAsync` before provider call and `ConsumeAsync` only after provider accepted; source type `LinkSend`.
- Provider settings/secrets -> resolved in [research.md](./research.md): managed provider settings in `ProviderSettings`, secret values referenced through environment/bootstrap placeholders, `.env.example` updated.
- UI/navigation placement -> resolved in spec and [research.md](./research.md): sidebar `Templates`, send modal from existing Links action grid, notifications/confirmation via Portal conventions.

## Phase 1: Design

**Data model**: `LinkMessageTemplate`, `LinkSendAttempt`, `LinkMessageTransport`, `LinkSendAttemptStatus`, sanitized email body, SMS text body, full normalized recipient + masked display value, provider setting keys, default uniqueness and send attempt lifecycle are documented in [data-model.md](./data-model.md).

**Contracts**: [contracts/templates-ui-contract.md](./contracts/templates-ui-contract.md) covers sidebar Templates routes/forms/default/delete behavior; [contracts/send-link-modal-contract.md](./contracts/send-link-modal-contract.md) covers `Chats/Edit -> Links -> Send` modal, validation, preview and POST result; [contracts/delivery-provider-contract.md](./contracts/delivery-provider-contract.md) covers internal provider abstraction, SMTP/Twilio/local adapters, quota and status semantics.

**Quickstart/checks**: [quickstart.md](./quickstart.md) documents build/test commands, `.env.example` checks, feature-specific Playwright flow with readiness/compose, provider local/test adapter checks, schema compare/sync checks and no-EF-migrations check.

**Agent context**: `AGENTS.md` updated between `<!-- SPECKIT START -->` and `<!-- SPECKIT END -->` to point to `specs/FB-014-send-link-templates/plan.md`.

## Constitution Check

*Post-design re-check.*

- **Architecture of MVC/Razor**: PASS - design uses existing Portal MVC/Razor areas and services.
- **BRD Product.Name counted**: PASS - maps to BRD 5.7 and US-008.
- **Feature Backlog item selected**: PASS - FB-014.
- **Bug Backlog item selected for bugfix**: NOT APPLICABLE.
- **Spec/branch naming complies with FB/FIX rule n**: PASS.
- **MVP/US market/out-of-scope checked**: PASS.
- **UI/navigation agreed to plan**: PASS - no unresolved UI alternatives.
- **Visual style of INSPINIA/Bootstrap/Font Awesome saved**: PASS.
- **Portal UI Conventions Complied with**: PASS - tabs, confirmation dialog and notifications accounted for.
- **UI tests for UI changes scheduled**: PASS - `Portal.UiTests/FB-014-send-link-templates.cs`.
- **Pre-fix UI reproduction for bugfix executed/planned**: NOT APPLICABLE.
- **Post-fix UI regression scheduled for bugfix**: NOT APPLICABLE.
- **Playwright browser-launch contract saved**: PASS - use shared `UiBrowserLauncher`.
- **No accidental complication/distributed components**: PASS - provider abstractions only, no queue/background worker.
- **Security/config/data Rules Complied with**: PASS.
- **`.env.example` Updated for New Connections/Integrations**: PASS - SMTP/Twilio/local adapter placeholders planned with the canonical `LinkDelivery__...` names from the Runtime Configuration Contract.
- **Database Project: Source of Truth for Schema**: PASS.
- **Business settings/tariffs are stored in the database**: PASS.
- **Schema sync with remote target database planned**: PASS.
- **EF Core Models and Database Project aligned**: PASS.
- **Logging and error handling planned**: PASS.
- **Tests/tests added or scheduled**: PASS.
- **Documentation and specifications in Russian**: PASS.

## Complexity Tracking

There are no violations of Constitution Check.

| Violation | Why Needed | Simpler Alternative Rejected Because |
|-----------|------------|-------------------------------------|
| No. | Not applicable. | Not applicable. |

## Runtime Configuration Contract

`ProviderSettings` and `RuntimeSettings` remain the DB-backed source of truth for provider enabled state, transport limits and non-secret business switches. Secret-bearing provider settings store a secret-reference name only; actual credential values are read from environment variables. The following names are canonical for FB-014 and must be reflected in `Portal/.env.example` and `Util/.env.portal.example` with safe placeholders:

| Env key | Required when | Secret? | Purpose |
|---------|---------------|---------|---------|
| `LinkDelivery__Mode` | Always | No | Selects `LocalTest` or `External`; local/test runs default to `LocalTest`. |
| `LinkDelivery__Smtp__Host` | `External` email | No | SMTP host/base endpoint. |
| `LinkDelivery__Smtp__Port` | `External` email | No | SMTP port. |
| `LinkDelivery__Smtp__UseSsl` | `External` email | No | SMTP TLS/SSL flag. |
| `LinkDelivery__Smtp__FromEmail` | `External` email | No | Sender email address. |
| `LinkDelivery__Smtp__Username` | `External` email | Yes | SMTP username/API-key style credential. |
| `LinkDelivery__Smtp__Password` | `External` email | Yes | SMTP password/token. |
| `LinkDelivery__Twilio__AccountSid` | `External` SMS | Yes | Twilio account credential reference value. |
| `LinkDelivery__Twilio__AuthToken` | `External` SMS | Yes | Twilio auth token. |
| `LinkDelivery__Twilio__FromPhoneNumber` | `External` SMS | No | Twilio sender phone number. |

`ChatWebApp/.env.example` and `Util/.env.chatwebapp.example` should be verified but left unchanged unless implementation adds shared delivery config outside Portal.

## Delivery Implementation Rule

`SmtpLinkDeliveryProvider` and `TwilioSmsLinkDeliveryProvider` are not placeholders: in `External` mode they must call their real provider APIs, validate required settings before send, and map provider accepted/failed outcomes into `LinkDeliveryResult`. Only `LocalTestLinkDeliveryProvider` may skip external delivery, and that mode must be explicit through `LinkDelivery__Mode`/runtime configuration and logged as local/test delivery.
