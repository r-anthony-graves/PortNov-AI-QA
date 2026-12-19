# Implementation plan: Email notifications on chat template events

** Branch**: `FB-012-email-event-notifications` | **Date**: 2026-05-17 | ** Specification**: [spec.md](spec.md)  
**Input data**: specification from `specs/FB-012-email-event-notifications/spec.md`

**Note**: This plan was completed by the `/speckit.plan` team.

## Summary

Add the `Events` tab to the existing editor Chat Templates and implement owner-scoped email notifications forgeneral event catalogue `Chat Completed`, `Chat Started`, `Chat Abandoned / Inactivity Timeout`, `Attachment Uploaded`, `Operator Attention Needed`, `Chat Failed`. Email recipients are stored at the levelchat templates are confirmed by one-time code and are used by all included email events of the template. Event settings,recipient state, hashed confirmation codes, delivery attempts, event catalog, `EventEmailNotifications` capability and `ChatEvents.AbandonedTimeoutHours = 1` are stored inMS SQL through the `Database` project. Delivery uses the existing email provider/local-test approach from FB-014, but event templates/subscriptions/attemptsThey are separate entities from link-send templates.

## Technical context

**Language/version**: C# / .NET 8  
**Basic dependencies**: ASP.NET Core MVC, Razor Views, EF Core, Identity, Serilog, Bootstrap/INSPINIA, Font Awesome, existing Portal notification stack, existing confirmation dialog, existing FB-014 SMTP/local-test delivery primitives where reusable  
**Warehouse**: MS SQL via EF Core for event catalog, settings, recipients, confirmation codes, delivery attempts,`EventEmailNotifications`, `ChatEvents.AbandonedTimeoutHours`; the circuit is controlled by the `Database` project, then synchronized with the remote target database via schemacompare/sync; EF migrations prohibited  
**Testing**: `dotnet build Portal.sln`; `dotnet test Portal.Tests/Portal.Tests.csproj --filter FB012`; feature-specific Playwright tests in `Portal.UiTests/FB-012-email-event-notifications.cs` via `Portal.UiTests/portal-ui.local.runsettings` after readiness check `GET http://localhost:64921/Chats`; browser launches only through `Portal.UiTests/UiBrowserLauncher.cs`  
**Target platform**: ASP.NET Core web application `Portal`; `ChatWebApp` does not receive UI changes, but can participate as a source existing session/attachment/operator events through shared DB/internal border  
**Type of project**: ASP.NET Core MVC modular monolith  
**Productivity objectives**: Opening the `Events` tab and saving settings must be in the usual single-userPortal interaction without appreciable delay; event rendering/delivery for one event occurrence must handle confirmedrecipients of the current template without blocking client chat flow; inactivity scan must work on indexed `ChatSessions.LastActivityUtc`Full-table scan at MVP volume  
**Limitations**: save route `{controller=Home}/{action=Main}/{id?}`, existing layout/sidebar/topbar, Identity flow, Database-project schema workflow, no EF migrations, no new frontend framework/build pipeline, no webhook/SMS/exportZ in FB-012, no raw recipients/codes/payloads/secrets in logs  
**Scale/volume**: one `Events` tab; six event types end-to-end email delivery; template-level recipient list;per-event subject/body template; confirmation code lifecycle; DB-backed capability/runtime setting; delivery attempts/idempotency; backend/UI/schematests; no campaigns, queues, external workflow engine or separate service

## Constitutional review

GATE: must pass to Phase 0 research. Repeat after Phase 1 design. *

- **Architecture of MVC/Razor**: PASS - UI remains in `Portal` MVC/Razor controllers/views/partials; event dispatch services remain inside Portal modular monolith.
- **BRD Product.Name counted**: PASS implements `docs/Product.Name-BRD.md` 4, 5.0, 5.6, 5.7, 6.2 US-007 and 8 as part of paid delivery capabilities.
- **Feature Backlog item selected**: PASS - `docs/Feature-Backlog.md`, `ZFB-012: Email notifications for chat template events'.
- **Bug Backlog item selected for bugfix**: NOT APPLICABLE - backlog feature, not `FIX-XXX`.
- **Spec/branch naming complies with FB/FIX rule n**: PASS - branch and spec dir: `FB-012-email-event-notifications`.
- **Dedicated git branch created for bugfix**: NOT APPLICABLE.
- **Final commit for bugfix scheduled**: NOT APPLICABLE.
- **MVP/US market/out-of-scope checked**: PASS - email event notifications are MVP; webhook, SMS, export, campaigns, WYSIWYG builder, admin provider UI and regulated/HIPAA workflows remain out of scope.
- **UI/navigation agreed to plan**: PASS - spec fixes `Events` tab inside Chat Templates, no new sidebar item.
- **Visual style of INSPINIA/Bootstrap/Font Awesome saved**: PASS - use `_Layout`, `_Navigation`, `_TopNavbar`, `wrapper wrapper-content`, `ibox`, Bootstrap forms/tables/buttons and Font Awesome icons.
- **Portal UI Conventions Complied with**: PASS - tabs use existing chat editor tab pattern; disable/remove recipient uses shared confirmation dialog; save/code/confirm/delivery results use notification stack.
- **UI tests for UI changes scheduled**: PASS - add `Portal.UiTests/FB-012-email-event-notifications.cs`; readiness `GET http://localhost:64921/Chats`; compose startup when needed.
- **Pre-fix UI reproduction for bugfix executed/planned**: NOT APPLICABLE.
- **Post-fix UI regression scheduled for bugfix**: NOT APPLICABLE.
- **Playwright browser-launch contract saved**: PASS - feature-specific tests use only `Portal.UiTests/UiBrowserLauncher.cs`, no direct `playwright.Chromium.LaunchAsync(...)`.
- **No accidental complication/distributed components**: PASS - no queue, microservice, external scheduler or workflow engine; abandoned timeout may use an in-process Portal scanner over DB-backed state.
- **Security/config/data Rules Complied with**: PASS - Identity owner scope, antiforgery POSTs, hashed confirmation codes, PII-safe logs, no raw event payloads/codes/recipients/secrets in Serilog.
- **`.env.example` Updated for New Connections/Integrations**: NOT APPLICABLE - reuse existing FB-014 email delivery config/local-test adapter; if implementation creates separate event email provider keys, update `Portal/.env.example` and `Util/.env.portal.example`.
- **Database Project: Source of Truth for Schema**: PASS - schema changes go through `Database/dbo/Tables` and post-deployment seed scripts; no EF migrations.
- **Business settings/tariffs are stored in the database**: PASS - event catalog, plan capability `EventEmailNotifications`, runtime setting `ChatEvents.AbandonedTimeoutHours`, settings and attempts are DB-backed.
- **Schema sync with remote target database planned**: PASS - controlled schema compare/sync to development/test MS SQL target with post-sync smoke checks.
- **EF Core Models and Database Project aligned**: PASS - `ApplicationDbContext` models/DbSets and SQL objects updated together.
- **Logging and error handling planned**: PASS - Serilog events for settings, confirmation, triggers, skips, provider status and duplicate suppression without PII/secrets.
- **Tests/tests added or scheduled**: PASS - backend service/schema/config tests and Playwright UI tests planned.
- **Documentation and specifications in Russian**: PASS - feature docs in Russian with technical identifiers in English.

## Structure of the project

### Documentation of this feature

```text
specs/FB-012-email-event-notifications/
├── spec.md
├── plan.md
├── research.md
├── data-model.md
├── quickstart.md
├── contracts/
│   ├── events-ui-contract.md
│   ├── event-payload-contract.md
│   └── event-delivery-contract.md
└── checklists/
    └── requirements.md
```

### Source code from the repository root

```text
Portal/
├── Controllers/
│   └── ChatsController.cs                    # Events tab GET/POST actions in chat template context
├── Data/
│   └── ApplicationDbContext.cs               # DbSets/config for event notifications
├── Models/
│   ├── Chats/
│   │   └── ChatTemplateViewModels.cs         # add Events tab view models to editor model
│   └── EventNotifications/
│       ├── EventNotificationModels.cs        # EF models/enums
│       └── EventNotificationViewModels.cs    # Events tab forms/lists
├── Services/
│   ├── EventNotifications/
│   │   ├── IEventNotificationSettingsService.cs
│   │   ├── EventNotificationSettingsService.cs
│   │   ├── IEventRecipientConfirmationService.cs
│   │   ├── EventRecipientConfirmationService.cs
│   │   ├── IEventPayloadBuilder.cs
│   │   ├── EventPayloadBuilder.cs
│   │   ├── IEventTemplateRenderer.cs
│   │   ├── EventTemplateRenderer.cs
│   │   ├── IEventNotificationDispatcher.cs
│   │   ├── EventNotificationDispatcher.cs
│   │   ├── IChatEventSource.cs
│   │   ├── ChatEventSource.cs
│   │   └── AbandonedSessionEventScanner.cs   # in-process Portal scanner if needed
│   ├── Delivery/
│   │   └── existing email/local-test provider reuse/adapters
│   └── Settings/
│       └── SettingsReader.cs                 # read RuntimeSettings/PlanCapabilities
├── Views/
│   └── Chats/
│       ├── _EditorTabs.cshtml                # add Events tab header/pane
│       ├── _EventsTab.cshtml                 # new tab partial
│       └── _EventRecipientRows.cshtml        # optional partial for recipient list
└── Program.cs                                # DI registrations; hosted scanner if selected

Database/
├── dbo/
│   ├── Tables/
│   │   ├── NotificationEventTypes.sql
│   │   ├── ChatTemplateEventNotificationSettings.sql
│   │   ├── EventNotificationRecipients.sql
│   │   ├── EventNotificationConfirmationCodes.sql
│   │   └── EventNotificationDeliveryAttempts.sql
│   └── PostDeployment/
│       └── SeedSettings.sql                  # event catalog/capability/runtime setting seed

Portal.Tests/
├── EventNotifications/
│   ├── FB012_EventNotificationSettingsTests.cs
│   ├── FB012_EventRecipientConfirmationTests.cs
│   ├── FB012_EventTemplateRendererTests.cs
│   ├── FB012_EventNotificationDispatcherTests.cs
│   └── FB012_EventNotificationSchemaTests.cs

Portal.UiTests/
└── FB-012-email-event-notifications.cs
```

**Decision on structure**: event notification domain separates from `LinkMessages` because FB-012 has otherlifecycle, placeholders, event occurrence identity and recipient confirmation rules. Existing email delivery/local-test primitivesmay be reused through adapters, but `LinkMessageTemplates` and `LinkSendAttempts` are not repurposed. UI stays inside existing `Chats` editorbecause owner selected an `Events` tab, not a sidebar page.

## Phase 0: Research

- Event catalog and occurrence identity -> the solution is fixed in [research.md] (research.md).
- Template-level recipients vs per-event recipients -> solution is fixed in [research.md] (research.md).
- Placeholder dictionary and dynamic collected-data values -> the solution is fixed in [Zresearch.md] (research.md).
- Email confirmation code lifecycle -> solution is fixed in [research.md](Zresearch.md).
- Delivery provider reuse and idempotency -> the solution is fixed in [research.md] (research.md).
- `Chat Abandoned / Inactivity Timeout` trigger -> the solution is fixed in [research.md](research.md).
- Plan capability/runtime settings storage -> the solution is fixed in [research.md] (research.md).

## Phase 1: Design

**Data model**: [data-model.md](data-model.md) describes `NotificationEventType`, `ChatTemplateEventNotificationSetting`, `EventNotificationRecipient`, `EventNotificationConfirmationCode`, `EventNotificationDeliveryAttempt`, event enums/status transitions, placeholder payload, view models and schema constraints.

**Contracts**: contracts define the user-visible `Events` tab flow, shared event payload/placeholder contract for FB-012/FB-013, and the internal event delivery/dispatch contract:
- [events-ui-contract.md](contracts/events-ui-contract.md)
- [event-payload-contract.md](contracts/event-payload-contract.md)
- [event-delivery-contract.md](contracts/event-delivery-contract.md)

**Quick start/checkout**: [quickstart.md](quickstart.md) describes build, backend tests (`FB012`), UI tests (`FB012`), readiness check on `http://localhost:64921/Chats`, compose startup fallback, `.env.example` check, Database schema checks and post-sync smoke tests.

**Agent context**: `AGENTS.md` updated between `<!-- SPECKIT START -->` and `<!-- SPECKIT END -->` to point to `specs/FB-012-email-event-notifications/plan.md`.

## Review of the Constitution after Design

- **Architecture of MVC/Razor**: PASS - design keeps UI in Chat Templates MVC/Razor and event services inside Portal.
- **BRD Product.Name counted**: PASS - design implements email actions after configured chat events and keeps webhook/SMS/export in their own backlog items.
- **Feature Backlog item selected**: PASS - `FB-012`.
- **Bug Backlog item selected for bugfix**: NOT APPLICABLE.
- **Spec/branch naming complies with FB/FIX rule n**: PASS.
- **Dedicated git branch created for bugfix**: NOT APPLICABLE.
- **Final commit for bugfix scheduled**: NOT APPLICABLE.
- **MVP/US market/out-of-scope checked**: PASS.
- **UI/navigation agreed to plan**: PASS - `Events` tab only, no sidebar/topbar changes.
- **Visual style of INSPINIA/Bootstrap/Font Awesome saved**: PASS.
- **Portal UI Conventions Complied with**: PASS - tabs/confirmation/notifications planned through shared conventions.
- **UI tests for UI changes scheduled**: PASS - `Portal.UiTests/FB-012-email-event-notifications.cs`.
- **Pre-fix UI reproduction for bugfix executed/planned**: NOT APPLICABLE.
- **Post-fix UI regression scheduled for bugfix**: NOT APPLICABLE.
- **Playwright browser-launch contract saved**: PASS.
- **No accidental complication/distributed components**: PASS - no new service boundary or queue; in-process scanner is bounded to Portal if needed for inactivity.
- **Security/config/data Rules Complied with**: PASS - hashed codes, owner scope, antiforgery, PII-safe logs and secure placeholders.
- **`.env.example` Updated for New Connections/Integrations**: NOT APPLICABLE unless separate event delivery provider config is introduced.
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
