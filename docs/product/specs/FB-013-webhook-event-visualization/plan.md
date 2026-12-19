# Implementation plan: Webhooks on chat template events

** Branch**: `FB-013-webhook-event-visualization` | **Date**: 2026-05-18 | ** Specification**: [spec.md](spec.md)  
**Input data**: specification from `specs/FB-013-webhook-event-visualization/spec.md`

**Note**: This plan was completed by the `/speckit.plan` team.

## Summary

Add a separate tab `Webhooks` to the existing Chat Templates editor: visible but disabled/read-only on `Chats/Create`, editablein `Chats/Edit/{id}`. Implement owner-scoped webhook delivery for all six events of the general directory ZZXPH10ZZ/ZZXPH11ZZ: `Chat Started`,`Chat Completed`, `Chat Abandoned / Inactivity Timeout`, `Attachment Uploaded`, `Operator Attention Needed`, `Chat Failed`. Endpoints are stored at the chat template level; each enabled webhookThe event is sent to all active endpoint templates. Outbound requests are sent as JSON POST with per-endpoint HMACSignature and static custom headers. The solution extends the existing FB-012 event catalog, placeholder payload, eventsettings and delivery attempts for the new channel `Webhook = 2` adds protected endpoint/header storage, retry metadataStatus visualization and tests without new front-end frameworks, microservices or EF migrations.

## Technical context

**Language/version**: C# / .NET 8  
**Basic dependencies**: ASP.NET Core MVC, Razor Views, EF Core, Identity, Serilog, Bootstrap/INSPINIA, Font Awesome, existing Portal notification stack, existing confirmation dialog, existing FB-012 event notification services/catalog/payload primitives, `HttpClientFactory`, ASP.NET Core Data Protection for reversible protected outbound secrets where suitable  
**Warehouse**: MS SQL via EF Core for webhook endpoints, protected HMAC/custom header values, event settings, deliveryattempts, retry policy/settings and `EventWebhooks` capability; the circuit is controlled by the `Database` project, then synchronized with the `Database` project.remote target database via schema compare/sync; EF migrations prohibited  
**Testing**: `dotnet build Portal.sln`; `dotnet test Portal.Tests/Portal.Tests.csproj --filter FB013`; feature-specific Playwright tests in `Portal.UiTests/FB-013-webhook-event-visualization.cs` via `Portal.UiTests/portal-ui.local.runsettings` after readiness check `GET http://localhost:64921/Chats`; browser launches only through `Portal.UiTests/UiBrowserLauncher.cs`  
**Target platform**: ASP.NET Core web application `Portal`; `ChatWebApp` does not receive UI changes, but existing session/attachment/operator events continue as source events through shared DB/internal event boundary from FB-012  
**Type of project**: ASP.NET Core MVC modular monolith  
**Productivity objectives**: opening a `Webhooks` tab and save/test actions must be in a regular Portalinteraction for single template; event dispatch must create attempts for active endpoints without blocking clientchat flow beyond existing event handoff; delivery/retry queries use indexed owner/template/event/created fields and avoid full-table scans at MVPvolume  
**Limitations**: save route `{controller=Home}/{action=Main}/{id?}`, existing layout/sidebar/topbar, Identity flow, Database-project schema workflow, no EFmigrations, no new frontend framework/build pipeline, no inbound webhook receiver, no export/SMS/campaign UI, no raw payloads/secrets/header values/customerPII in logs or delivery visualization, block unsafe webhook URLs to reduce SSRF risk  
**Scale/volume**: one `Webhooks` tab in chat template editor, disabled/read-only on `Chats/Create` and editable in `Chats/Edit/{id}`; template-level endpoint list; per-event JSON payload body; all six event types end-to-end; HMAC signature plus static custom headers; test send; delivery attempts/status visualization; retry scheduling metadata; backend/UI/schema tests; no external queue/worker or integration marketplace

## Constitutional review

GATE: must pass to Phase 0 research. Repeat after Phase 1 design. *

- **Architecture of MVC/Razor**: PASS - UI remains in `Portal` MVC/Razor controllers/views/partials; webhook services remain inside Portal modular monolith.
- **BRD Product.Name counted**: PASS implements `docs/Product.Name-BRD.md` 4, 4.1, 5.0, 5.6/6.2 US-007, 5.9 and 8 in webhook/export paid capacity area.
- **Feature Backlog item selected**: PASS - `docs/Feature-Backlog.md`, `ZFB-013: Webhooks on Chat Template Events'.
- **Bug Backlog item selected for bugfix**: NOT APPLICABLE - backlog feature, not `FIX-XXX`.
- **Spec/branch naming complies with FB/FIX rule n**: PASS - branch and spec dir: `FB-013-webhook-event-visualization`.
- **Dedicated git branch created for bugfix**: NOT APPLICABLE.
- **Final commit for bugfix scheduled**: NOT APPLICABLE.
- **MVP/US market/out-of-scope checked**: PASS - webhook event delivery is MVP; email remains FB-012, export FB-036, SMS/campaign/inbound marketplace/team/admin provider UI remain out of scope.
- **UI/navigation agreed to plan**: PASS - spec fixes separate `Webhooks` tab inside `Edit chat template`; no new sidebar/topbar/global search changes.
- **Visual style of INSPINIA/Bootstrap/Font Awesome saved**: PASS - use `_Layout`, `_Navigation`, `_TopNavbar`, `wrapper wrapper-content`, `ibox`, Bootstrap forms/tables/buttons and Font Awesome icons.
- **Portal UI Conventions Complied with**: PASS - tab uses existing chat editor tab pattern; disable/remove/test risky actions use confirmation dialog; save/test/delivery results use notification stack.
- **UI tests for UI changes scheduled**: PASS - add `Portal.UiTests/FB-013-webhook-event-visualization.cs`; readiness `GET http://localhost:64921/Chats`; compose startup when needed.
- **Pre-fix UI reproduction for bugfix executed/planned**: NOT APPLICABLE.
- **Post-fix UI regression scheduled for bugfix**: NOT APPLICABLE.
- **Playwright browser-launch contract saved**: PASS - feature-specific tests use only `Portal.UiTests/UiBrowserLauncher.cs`, no direct `playwright.Chromium.LaunchAsync(...)`.
- **No accidental complication/distributed components**: PASS - no microservice, external queue, workflow engine or new app; retry metadata is DB-backed and processed by bounded in-process Portal service/job.
- **Security/config/data Rules Complied with**: PASS - Identity owner scope, antiforgery POSTs, protected outbound secrets, HMAC signing, custom header masking, SSRF guard, PII/secret-safe logs.
- **`.env.example` Updated for New Connections/Integrations**: NOT APPLICABLE - no new required environment variable; outbound endpoints/secrets are user-managed DB data. If implementation introduces egress/proxy/bootstrap config, update `Portal/.env.example` and `Util/.env.portal.example`.
- **Database Project: Source of Truth for Schema**: PASS - schema changes go through `Database/dbo/Tables` and post-deployment seed scripts; no EF migrations.
- **Business settings/tariffs are stored in the database**: PASS - event settings, endpoints, protected headers, delivery attempts, retry settings, endpoint/body limits and `EventWebhooks` capability are DB-backed.
- **Schema sync with remote target database planned**: PASS - controlled schema compare/sync to development/test MS SQL target with post-sync smoke checks.
- **EF Core Models and Database Project aligned**: PASS - `ApplicationDbContext` models/DbSets and SQL objects updated together.
- **Logging and error handling planned**: PASS - Serilog events for endpoint/settings/auth changes, test sends, event dispatch, delivery status, retry, duplicates and unsafe URL rejection without PII/secrets.
- **Tests/tests added or scheduled**: PASS - backend service/schema/security tests and Playwright UI tests planned.
- **Documentation and specifications in Russian**: PASS - feature docs in Russian with technical identifiers in English.

## Structure of the project

### Documentation of this feature

```text
specs/FB-013-webhook-event-visualization/
├── spec.md
├── plan.md
├── research.md
├── data-model.md
├── quickstart.md
├── contracts/
│   ├── webhooks-ui-contract.md
│   ├── webhook-delivery-contract.md
│   └── webhook-security-contract.md
└── checklists/
    └── requirements.md
```

### Source code from the repository root

```text
Portal/
├── Controllers/
│   └── ChatsController.cs                    # Webhooks tab POST actions in chat template context
├── Data/
│   └── ApplicationDbContext.cs               # DbSets/config for webhook endpoints/headers and extended attempts
├── Models/
│   └── EventNotifications/
│       ├── EventNotificationModels.cs        # extend channel/status and add webhook EF models
│       └── EventNotificationViewModels.cs    # Webhooks tab forms/lists
├── Services/
│   └── EventNotifications/
│       ├── IEventNotificationServices.cs     # add webhook settings/delivery interfaces
│       ├── EventNotificationSettingsService.cs
│       ├── EventPayloadBuilder.cs
│       ├── EventTemplateRenderer.cs          # JSON placeholder validation/rendering support
│       ├── EventNotificationDispatcher.cs    # route Email/Webhook channels or split channel dispatchers
│       ├── EventWebhookSettingsService.cs
│       ├── EventWebhookDeliveryAdapter.cs
│       ├── EventWebhookSignatureService.cs
│       ├── EventWebhookUrlValidator.cs
│       └── EventWebhookRetryService.cs
├── Views/
│   └── Chats/
│       ├── _EditorTabs.cshtml                # add Webhooks tab header/pane with Create disabled state
│       ├── _EditorScripts.cshtml             # preserve tab activation behavior for webhooks
│       └── _WebhooksTab.cshtml               # new tab partial
└── Program.cs                                # DI registrations and bounded retry job if selected

Database/
├── dbo/
│   ├── Tables/
│   │   ├── ChatTemplateEventNotificationSettings.sql  # allow channel 2 and JSON body rules
│   │   ├── EventNotificationDeliveryAttempts.sql      # endpoint FK/retry/status extensions
│   │   ├── EventWebhookEndpoints.sql
│   │   └── EventWebhookEndpointHeaders.sql
│   └── PostDeployment/
│       └── SeedSettings.sql                  # EventWebhooks capability and retry/limit defaults

Portal.Tests/
└── EventNotifications/
    ├── FB013_EventWebhookSettingsTests.cs
    ├── FB013_EventWebhookDeliveryTests.cs
    ├── FB013_EventWebhookSecurityTests.cs
    ├── FB013_EventWebhookRetryTests.cs
    └── FB013_EventWebhookSchemaTests.cs

Portal.UiTests/
└── FB-013-webhook-event-visualization.cs
```

**Decision on structure**: FB-013 reuses FB-012 event catalog, payload builder and setting table where appropriate, but adds webhook-specific endpoint/auth/retry services so email recipient confirmation and link-send delivery semantics are not repurposed. Shared `EventNotificationDeliveryAttempts` becomes truly multi-channel with conditional recipient/endpoint constraints and filtered duplicate guards.

## Phase 0: Research

- Channel extension and shared setting table -> the solution is fixed in [research.md] (research.md).
- Endpoint scope and routing -> solution is fixed in [research.md] (research.md).
- Webhook authentication model -> solution is fixed in [research.md](Zresearch.md).
- Protected custom header storage -> solution is fixed in [research.md](Zresearch.md).
- URL validation and SSRF guard -> solution is fixed in [research.md] (research.md).
- Delivery attempts, idempotency and retries -> the solution is fixed in [research.md] (research.md).
- Test send behavior -> the solution is fixed in [research.md](Zresearch.md).
- Capability and DB-backed limits/settings -> solution is fixed in [research.md] (research.md).

## Phase 1: Design

**Data model**: [data-model.md](data-model.md) describes new `EventWebhookEndpoint`, `EventWebhookEndpointHeader`, webhook extensions to `ChatTemplateEventNotificationSetting` and `EventNotificationDeliveryAttempt`, channel/status enums, state transitions, validation rules, runtime settings and view models.

**Contracts**: contracts define the user-visible `Webhooks` tab flow, outbound JSON/HMAC/custom-header delivery contract, retry/idempotency rules and security boundaries:
- [webhooks-ui-contract.md](contracts/webhooks-ui-contract.md)
- [webhook-delivery-contract.md](contracts/webhook-delivery-contract.md)
- [webhook-security-contract.md](contracts/webhook-security-contract.md)

**Quick start/checkout**: [quickstart.md](quickstart.md) describes build, backend tests (`FB013`), UI tests (`FB013`), readiness check on `http://localhost:64921/Chats`, compose startup fallback, `.env.example` check, Database schema checks and post-sync smoke tests.

**Agent context**: `AGENTS.md` updated between `<!-- SPECKIT START -->` and `<!-- SPECKIT END -->` to point to `specs/FB-013-webhook-event-visualization/plan.md`.

## Review of the Constitution after Design

- **Architecture of MVC/Razor**: PASS - design keeps UI in Chat Templates MVC/Razor and webhook services inside Portal.
- **BRD Product.Name counted**: PASS - design implements webhook actions after configured chat events and keeps email/export/SMS in their own backlog items.
- **Feature Backlog item selected**: PASS - `FB-013`.
- **Bug Backlog item selected for bugfix**: NOT APPLICABLE.
- **Spec/branch naming complies with FB/FIX rule n**: PASS.
- **Dedicated git branch created for bugfix**: NOT APPLICABLE.
- **Final commit for bugfix scheduled**: NOT APPLICABLE.
- **MVP/US market/out-of-scope checked**: PASS.
- **UI/navigation agreed to plan**: PASS - separate `Webhooks` tab only, no sidebar/topbar changes.
- **Visual style of INSPINIA/Bootstrap/Font Awesome saved**: PASS.
- **Portal UI Conventions Complied with**: PASS - tabs/confirmation/notifications planned through shared conventions.
- **UI tests for UI changes scheduled**: PASS - `Portal.UiTests/FB-013-webhook-event-visualization.cs`.
- **Pre-fix UI reproduction for bugfix executed/planned**: NOT APPLICABLE.
- **Post-fix UI regression scheduled for bugfix**: NOT APPLICABLE.
- **Playwright browser-launch contract saved**: PASS.
- **No accidental complication/distributed components**: PASS - no new service boundary or external queue; retry processing remains bounded and DB-observable inside Portal.
- **Security/config/data Rules Complied with**: PASS - protected outbound secrets, HMAC signatures, SSRF guard, owner scope, antiforgery and safe logs.
- **`.env.example` Updated for New Connections/Integrations**: NOT APPLICABLE unless separate egress/proxy config is introduced.
- **Database Project: Source of Truth for Schema**: PASS.
- **Business settings/tariffs are stored in the database**: PASS.
- **Schema sync with remote target database planned**: PASS.
- **EF Core Models and Database Project aligned**: PASS.
- **Logging and error handling planned**: PASS.
- **Tests/tests added or scheduled**: PASS.
- **Documentation and specifications in Russian**: PASS.

## Tracking complexity

There are no violations of the Constitution.

| Violation | Why? | Why a simpler option was rejected |
|-----------|--------------|----------------------------------------|
