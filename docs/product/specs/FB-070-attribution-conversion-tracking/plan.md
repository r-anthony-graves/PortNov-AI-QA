# Implementation plan: Attribution and conversion tracking

** Branch**: `FB-070-attribution-conversion-tracking` | **Date**: 2026-08-12 | ** Specification**: [spec.md](spec.md)
**Input data**: specification from `specs/FB-070-attribution-conversion-tracking/spec.md`

## Summary

Implement server-side acquisition tracking inside `Portal`: capture allowlisted paid attribution parametersanonymous/auth routes, save first/last-touch state in a secure first-party cookie for 90 days, link snapshot to Identityuser/account after successful registration and recording persistent conversion events for `account_registered`, `first_chat_template_created` and `subscription_purchased`.Internal outbox provides audit, deduplication and retry of external sending to GA4 Measurement Protocol/server-side GTM/Google AdsDefault reporting is based on last-touch attribution without a new Portal UI.

## Technical context

**Language/version**: C# / .NET 8  
**Basic dependencies**: ASP.NET Core MVC/Razor Pages, ASP.NET Core middleware, EF Core, Identity, Serilog, `HttpClient`, existing billing/chat/onboarding services, existing `ProviderSettings`/`RuntimeSettings`, optional GA4 Measurement Protocol/server-side GTM/Google Data Manager API clients  
**Warehouse**: MS SQL via EF Core for account attribution, conversion event outbox, dispatch attempts, reportingview/query and DB-backed integration/value settings; the circuit is controlled by the `Database` project, then synchronized with the target database viaschema compare/sync; EF migrations prohibited; ZZXPH1ZZ/DACPAC is checked through Visual Studio MSBuild with SSDT  
**Testing**: `dotnet build Portal/Portal.csproj --no-restore`; `Portal.Tests` for capture/bind/event/dedupe/dispatch/reporting; focused `Portal.UiTests` route-level tests via `Portal.UiTests/UiBrowserLauncher.cs` if browser cookiebehavior checked end-to-end; Database/full-solution check via Visual Studio MSBuild with SSDT, e.g. `MSBuild.exe Portal.sln /restore:false`  
**Target platform**: ASP.NET Core web application `Portal`; `ChatWebApp` and `rent.chatby.link` do not change in FB-070  
**Type of project**: ASP.NET Core MVC modular monolith with common Database project as source of truth circuit  
**Productivity objectives**: attribution middleware only executes bounded parsing/signing cookies on app routes withattribution params; registration/template/billing flows make no more than one bounded DB write for internal conversion; external dispatch does notblocking user-facing request path; reporting uses indexed event/account attribution columns for MVP data volume  
**Limitations**: save route `{controller=Home}/{action=Main}/{id?}`, existing layout/sidebar/topbar/Identity flow, Database-project workflow, no EF migrations, nobrowser pixel/source-of-truth, no new Portal UI/dashboard, no external queue/microservice, no raw email/secrets/payment details in logs/payloads, hashed emaildisabled by default behind DB setting  
**Scale/volume**: new acquisition service boundary in `Portal`, additive Database tables/indexes/view/seed rows, Identity registration/external-login binding hooks, first Chat Template trigger, trusted billing purchase trigger, dispatcher/retry abstractions, env-example placeholders, backend and route-level UI tests, internal SQL/reporting dataset

## Constitutional review

GATE: Passed before Phase 0 research and retested after Phase 1 design. *

- **Architecture of MVC/Razor**: The feature remains inside the existing `Portal` MVC/Razor/Identity application; no new frontend stack, microservice or separate worker process is added.
- **BRD Product.Name counted**: PASS spec refers to `docs/Product.Name-BRD.md` sections 1, 3.1, 4, 5.1, 5.2.1, 5.9.1, 5.9.5, 6.1 US-001, 6.2 US-003 and 6.6 US-020.
- **Feature Backlog item selected**: PASS - `docs/Feature-Backlog.md` contains the open item `ZFB-070: Attribution and conversion tracking`.
- **Feature Backlog Closeout Planned**: PASS - After successful implementation and validation, exactly item `FB-070` will be upgraded from `[ ]` to `[x]` until final commit; blocker item remains open.
- **Bug Backlog item selected for bugfix**: NOT APPLICABLE is a backlog feature, not a bugfix.
- **Spec/branch naming complies with FB/FIX rule n**: PASS - branch and spec directory are `FB-070-attribution-conversion-tracking`.
- **Dedicated git branch created for bugfix**: NOT APPLICABLE.
- **Final commit for bugfix scheduled**: NOT APPLICABLE.
- **MVP/US market/out-of-scope checked**: acquisition/revenue measurement is included in the MVP for US-market launch; team accounts, mobile app, CRM automation, landing changes and historical backfill remain out of scope.
- **UI/navigation agreed to plan**: PASS spec captures backend/application-side implementation without new user-facing Portal UI, sidebar/topbar/breadcrumb changes or visible form controls.
- **Visual style of INSPINIA/Bootstrap/Font Awesome saved**: PASS - visible UI is unchanged; existing registration/login layout remains intact.
- **Portal UI Conventions Complied with**: NOT APPLICABLE - tabs, confirmation dialogs, notifications and navigation patterns are not touched in FB-070.
- **UILib examples reviewed for UI/navigation**: PASS - spec records `UILib/register.html`, `UILib/metrics.html`, `UILib/table_data_tables.html`; current scope uses them only as future/no-UI references.
- **UI tests for UI changes scheduled**: NOT APPLICABLE - no visible UI change; route-level Playwright tests may still be added in `Portal.UiTests/FB-070-attribution-conversion-tracking.cs` to verify browser cookie preservation/no UI leakage.
- **Pre-fix UI reproduction for bugfix executed/planned**: NOT APPLICABLE.
- **Post-fix UI regression scheduled for bugfix**: NOT APPLICABLE.
- **Playwright browser-launch contract saved**: PASS - any FB-070 UI tests use `Portal.UiTests/UiBrowserLauncher.cs` and do not call `playwright.Chromium.LaunchAsync(...)` directly.
- **No accidental complication/distributed components**: PASS - dispatch/retry uses an in-process hosted service/outbox pattern already present in Portal, not a new external queue or service.
- **Security/config/data Rules Complied with**: PASS - bounded allowlist capture, sanitized URLs/referrers, no raw email in analytics payloads/logs, hashed email only when explicit DB setting is enabled after owner/privacy approval.
- **`.env.example` Updated for New Connections/Integrations**: PASS - plan defines safe placeholders for GA4 API secret, server-side GTM auth secret and Google/Data Manager credentials if direct external dispatch is implemented.
- **Database Project: Source of Truth for Schema**: PASS - additive schema objects are planned in `Database/dbo/...` and `Database.sqlproj`; EF migrations remain forbidden.
- **Database project does not include environment-specific SQL security bindings**: PASS - no SQL users/logins/server principals/role memberships are planned.
- **SSDT/MSBuild check selected correctly**: PASS - Database/full-solution validation uses Visual Studio MSBuild with SSDT, e.g. `MSBuild.exe Portal.sln /restore:false`; `dotnet build Portal.sln` is not used as `.sqlproj` validation.
- **Business settings/tariffs are stored in the database**: PASS - conversion values, destination enablement, conversion action IDs and enhanced-conversion switch are DB-backed `ProviderSettings`/`RuntimeSettings`.
- **Schema sync with remote target database planned**: PASS - quickstart covers additive schema compare/sync and post-sync smoke checks for new objects.
- **EF Core Models and Database Project aligned**: PASS - `ApplicationDbContext` DbSets/configuration mirror planned SQL tables, indexes, FKs and enum/string constraints.
- **Logging and error handling planned**: PASS - Serilog safe categories for capture/bind/event/dedupe/dispatch/config/reporting, without secrets, raw referrer query secrets, raw email or payment details.
- **Runtime service debug panel applied correctly**: NOT APPLICABLE - FB-070 uses Serilog and persisted dispatch status; no debug panel UI is planned.
- **Tests/tests added or scheduled**: PASS - backend, DB/schema, dispatcher, billing, chat-template, reporting and optional route-level UI checks are documented.
- **Documentation and specifications in Russian**: PASS - plan/research/data model/contracts/quickstart are maintained in Russian; identifiers remain English.

## Structure of the project

### Documentation of this feature

```text
specs/FB-070-attribution-conversion-tracking/
├── spec.md
├── plan.md
├── research.md
├── data-model.md
├── quickstart.md
├── contracts/
│   ├── acquisition-report-contract.md
│   ├── attribution-capture-contract.md
│   ├── conversion-event-contract.md
│   └── external-dispatch-contract.md
├── checklists/
│   └── requirements.md
└── tasks.md
```

### Source code from the repository root

```text
Database/
├── Database.sqlproj
├── dbo/Tables/
│   ├── AccountAttributions.sql
│   ├── AcquisitionConversionEvents.sql
│   └── AcquisitionConversionDispatchAttempts.sql
├── dbo/Views/
│   └── AcquisitionConversionFunnelByAttribution.sql
├── dbo/PostDeployment/
│   └── SeedSettings.sql
└── Scripts/
    └── SeedProviderSettings.sql

Portal/
├── Program.cs                                      # register middleware, services, hosted dispatcher
├── Areas/Identity/Pages/Account/
│   ├── Register.cshtml.cs                         # bind attribution + account_registered after accepted registration
│   └── ExternalLogin.cshtml.cs                    # same binding for Google OAuth registration path if present
├── Data/ApplicationDbContext.cs                   # DbSets/configuration for acquisition entities
├── Middleware/
│   └── AttributionCaptureMiddleware.cs
├── Models/
│   └── Acquisition/
│       └── AcquisitionModels.cs
├── Services/
│   ├── Acquisition/
│   │   ├── AttributionConstants.cs
│   │   ├── AttributionCaptureService.cs
│   │   ├── AccountAttributionService.cs
│   │   ├── AcquisitionConversionRecorder.cs
│   │   ├── AcquisitionConversionDispatcher.cs
│   │   ├── AcquisitionConversionHostedService.cs
│   │   ├── AcquisitionConversionSettingsReader.cs
│   │   ├── GoogleAnalyticsMeasurementProtocolClient.cs
│   │   ├── GoogleAdsDataManagerConversionClient.cs
│   │   └── ServerSideGtmConversionClient.cs
│   ├── Billing/
│   │   └── StripeWebhookProcessor.cs             # subscription_purchased trigger after trusted paid invoice/payment
│   └── Chats/
│       └── ActiveChatQuotaService.cs             # first_chat_template_created trigger after first successful template save

Portal.Tests/
├── Acquisition/FB070_*.cs
├── Billing/FB070_*.cs
└── Chats/FB070_*.cs

Portal.UiTests/
└── FB-070-attribution-conversion-tracking.cs      # route-level browser/cookie regression if needed

Portal/.env.example                                # safe placeholders for external destination secrets/config
```

**Decision on structure**: acquisition logic gets separate feature namespace under `Portal.Services.Acquisition` because it spansIdentity, chat templates and billing but must stay outside controllers/webhook internals. Anonymous capture belongs in middlewareso any Portal app route can observe attribution before auth. Persistent attribution/conversion records are business analytics data.Therefore they require EF models and matching `Database` tables. External integrations stay behind destination clientsand are driven by a persistent outbox to keep user flows independent from third-party availability.

## Phase 0: Research

- Attribution capture mechanism -> resolved in [research.md](research.md): protected HttpOnly first-party cookie with 90-day sliding expiration after last observed attribution touch.
- Attribution allowlist/sanitization -> resolved in [research.md](research.md): only named query parameters are accepted, values/URLs/referrers are bounded and scrubbed before storage.
- Account attribution storage -> resolved in [research.md](research.md) and [data-model.md](data-model.md): separate `AccountAttributions` row per Identity user/account, not `UserProfile` columns.
- Conversion persistence/dedupe/retry -> resolved in [research.md](research.md), [data-model.md](data-model.md) and [contracts/conversion-event-contract.md](contracts/conversion-event-contract.md): internal conversion outbox plus dispatch attempts with unique event ids and account/subscription-level constraints.
- Registration trigger placement -> resolved in [research.md](research.md): after Identity user creation, successful confirmation email send and accepted registration flow, without waiting for `/ConfirmEmail`.
- First Chat Template trigger -> resolved in [research.md](research.md): after committed successful first template creation in `ActiveChatQuotaService`, with concurrency-safe dedupe.
- Subscription purchase trigger -> resolved in [research.md](research.md): after trusted billing state from `invoice.paid`/normalized payment succeeds, never from checkout success redirect alone.
- External analytics/Ads destination choice -> resolved in [research.md](research.md) and [contracts/external-dispatch-contract.md](contracts/external-dispatch-contract.md): GA4 MP/server-side GTM optional, Google Ads import through Data Manager API path where configured.
- DB-backed settings/secrets -> resolved in [research.md](research.md) and Runtime Configuration Contract below.
- Internal report/query -> resolved in [research.md](research.md), [data-model.md](data-model.md) and [contracts/acquisition-report-contract.md](contracts/acquisition-report-contract.md).
- UI/navigation -> resolved in spec: no new user-facing UI; UILib references are documented for future UI reporting only.
- Database/schema process -> resolved in [quickstart.md](quickstart.md): additive schema, no EF migrations, SSDT/MSBuild validation and controlled schema sync.

## Phase 1: Design

**Data model**: protected anonymous attribution snapshot, `AccountAttribution`, `AcquisitionConversionEvent`, `AcquisitionConversionDispatchAttempt`, DB-backed provider/runtime settings and acquisition funnel reporting view/query are defined in [data-model.md](data-model.md).

**Contracts**: [contracts/attribution-capture-contract.md](contracts/attribution-capture-contract.md) covers route/query/cookie/bind behavior; [contracts/conversion-event-contract.md](contracts/conversion-event-contract.md) covers internal event names, ids, payloads, value policy and dedupe; [contracts/external-dispatch-contract.md](contracts/external-dispatch-contract.md) covers GA4 MP/server-side GTM/Google Ads dispatch, retries and privacy gates; [contracts/acquisition-report-contract.md](contracts/acquisition-report-contract.md) covers internal SQL/reporting shape and formulas.

**Quick start/checkout**: [quickstart.md](quickstart.md) documents implementation checkpoints, app build, backend tests, route-level Playwright flow, `.env.example` verification, Database/SSDT validation, schema sync smoke checks and Feature Backlog closeout.

**Backlog closeout**: after successful implementation and verification, update exactly `FB-070` in `docs/Feature-Backlog.md` from `[ ]` to `[x]` before final commit. If any blocker remains, keep `[ ]` and record blocker/follow-up in the final implementation report.

**Agent context**: `AGENTS.md` updated between `<!-- SPECKIT START -->` and `<!-- SPECKIT END -->` to point to `specs/FB-070-attribution-conversion-tracking/plan.md`.

## Tracking complexity

There are no violations of Constitution Check.

| Violation | Why? | Why a simpler option was rejected |
|-----------|--------------|----------------------------------------|
| No. | Not applicable. | Not applicable. |

## Runtime Configuration Contract

`ProviderSettings` and `RuntimeSettings` remain the DB-backed source of truth for destination enablement, conversion action identifiers, proxy values and privacy switches. Secret-bearing settings store a secret-reference name only; actual secret values are read from environment variables/user secrets/secret store. The implementation must update `Portal/.env.example` with safe placeholders if any direct external client is wired. Proxy values are optimization weights for Ads/analytics, not recognized revenue.

### DB-backed settings

| Provider/Scope | SettingKey | ValueType | Default | Purpose |
|----------------|------------|-----------|---------|---------|
| `AcquisitionConversionTracking` | `AnonymousAttributionRetentionDays` | `Number` | `90` | Sliding expiration window after last observed attribution touch. |
| `AcquisitionConversionTracking` | `ProxyCurrency` | `String` | `USD` | Currency for non-purchase proxy conversion values. |
| `AcquisitionConversionTracking` | `AccountRegisteredProxyValue` | `Number` | `1.00` | Low proxy value for `account_registered`; owner-managed optimization weight, not revenue. |
| `AcquisitionConversionTracking` | `FirstChatTemplateCreatedProxyValue` | `Number` | `5.00` | Medium proxy value for `first_chat_template_created`; owner-managed optimization weight, not revenue. |
| `AcquisitionTracking.GA4` | `Enabled` | `Boolean` | `false` | Enables GA4 Measurement Protocol dispatch. |
| `AcquisitionTracking.GA4` | `MeasurementId` | `String` | empty | GA4 measurement id. |
| `AcquisitionTracking.GA4` | `ApiSecretReference` | `SecretReference` | `ConversionTracking__GA4__ApiSecret` | Secret reference for GA4 MP API secret. |
| `AcquisitionTracking.ServerSideGtm` | `Enabled` | `Boolean` | `false` | Enables server-side GTM dispatch. |
| `AcquisitionTracking.ServerSideGtm` | `EndpointUrl` | `Url` | empty | Server-side GTM endpoint URL. |
| `AcquisitionTracking.ServerSideGtm` | `AuthSecretReference` | `SecretReference` | `ConversionTracking__ServerSideGtm__AuthHeaderValue` | Optional auth/header secret reference. |
| `AcquisitionTracking.GoogleAdsDataManager` | `Enabled` | `Boolean` | `false` | Enables Google Ads offline/enhanced conversion dispatch through Data Manager API path. |
| `AcquisitionTracking.GoogleAdsDataManager` | `OperatingCustomerId` | `String` | empty | Google Ads operating account/customer context where required. |
| `AcquisitionTracking.GoogleAdsDataManager` | `ConversionCustomerId` | `String` | empty | Google Ads conversion customer context where required. |
| `AcquisitionTracking.GoogleAdsDataManager` | `CredentialsSecretReference` | `SecretReference` | `ConversionTracking__Google__CredentialsJson` | Secret reference for Google API credentials. |
| `AcquisitionTracking.GoogleAdsDataManager` | `AccountRegisteredConversionAction` | `String` | empty | Conversion action mapping for `account_registered`. |
| `AcquisitionTracking.GoogleAdsDataManager` | `FirstChatTemplateCreatedConversionAction` | `String` | empty | Conversion action mapping for `first_chat_template_created`. |
| `AcquisitionTracking.GoogleAdsDataManager` | `SubscriptionPurchasedConversionAction` | `String` | empty | Conversion action mapping for `subscription_purchased`. |
| `AcquisitionTracking.GoogleAdsDataManager` | `EnhancedConversionsHashedEmailEnabled` | `Boolean` | `false` | Allows normalized SHA-256 email hash only after owner/privacy approval. |

### Environment placeholders

| Env key | Required when | Secret? | Purpose |
|---------|---------------|---------|---------|
| `ConversionTracking__GA4__ApiSecret` | GA4 MP enabled | Yes | GA4 Measurement Protocol API secret. |
| `ConversionTracking__ServerSideGtm__AuthHeaderValue` | server-side GTM endpoint requires auth | Yes | Optional auth/header value for server-side GTM endpoint. |
| `ConversionTracking__Google__CredentialsJson` | Google Ads Data Manager enabled | Yes | Google API credentials JSON or secret-store resolved value. |

`ChatWebApp/.env.example` should be verified but left unchanged unless implementation unexpectedly introduces shared config outside Portal.
