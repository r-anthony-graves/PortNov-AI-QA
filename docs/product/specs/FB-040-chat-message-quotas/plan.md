# Implementation plan: Chat and SMS message quotas

** Branch**: `FB-040-chat-message-quotas` | **Date**: 2026-05-27 | ** Specification**: [spec.md](spec.md)  
**Input data**: specification from `/specs/FB-040-chat-message-quotas/spec.md`

**Note**: This plan was created by the `/speckit.plan` team for FB-040.

## Summary

FB-040 clarifies runtime meaning of tariff quotas from FB-004: `MonthlyMessages` now refers to stored communication elementswithin an open chat, sending chat links gets a separate `MonthlyChatLinkSends` limit, SMS gets a separate monthly quota`MonthlySmsMessages`, and Free loses the right to new attachments. Technical approach: extend the existing `IQuotaService` and quota keysuse the current ZZXPH4ZZ/ZZXPH5ZZ, update the seed data in `Database`, connect enforcement in ChatWebApp/Portal services and coverBackend and Playwright UI tests.

## Technical context

**Language/version**: C# / .NET 8  
**Basic dependencies**: ASP.NET Core MVC/Razor, Razor Pages in `ChatWebApp`, EF Core, Identity, Serilog, MS SQL, xUnit/FluentAssertions, Playwright, Bootstrap/INSPINIA and Font Awesome without new UI dependencies  
**Warehouse**: MS SQL via EF Core `ApplicationDbContext`; schema and seed data managed by the `Database` project; EF migrations not used  
**Testing**: `dotnet test Portal.Tests/Portal.Tests.csproj`; feature-specific UI tests in `Portal.UiTests/FB-040-chat-message-quotas.cs` via `Portal.UiTests/UiBrowserLauncher.cs`; readiness to check `GET http://localhost:64921/Chats`; `docker compose -f Util/docker-compose.yml up --build -d` if necessary  
**Target platform**: Portal ASP.NET Core MVC + ChatWebApp ASP.NET Core Razor Pages, common MS SQL database  
**Type of project**: modular monolith in the current solution; `ChatWebApp` remains a consistent web project, not a microservice  
**Productivity objectives**: quota check/consume for one user/quota/source must remain a short database-backed operation; chat send must not re-debit when retry/stream reconnect  
**Limitations**: save route `{controller=Home}/{action=Main}/{id?}`, layout/sidebar/topbar, Identity flow, Database-project schema workflow, no EFmigrations, no new pages/navigation, no hardcoded tariff grid outside seed/test data  
**Scale/volume**: quota keys/constants, tariff seed rows, runtime enforcement for chat start/client/assistant/operator/attachment/link-send/SMS, safe user-facing quota errors, backend tests, Playwright UI tests and documentation artifacts

## Constitutional review

GATE: must pass to Phase 0 research. Repeat after Phase 1 design. *

- **Architecture of MVC/Razor**: The PASS implementation remains in the existing ZZXPH0ZZ/ZZXPH1ZZ services, EF Core runtime access and the `Database` project; no new distributed components are required.
- **BRD Product.Name counted**: PASS specification refers to BRD 5.7, 5.8.3, 8 and 9; feature specifies MVP tariff limits.
- **Feature Backlog item selected**: PASS - implemented by `ZFB-040: Chat and SMS Message Quotas' from `docs/Feature-Backlog.md`.
- **Feature Backlog Closeout Planned**: PASS – After successful implementation and validation, the `FB-040` string must be updated from `[ ]` to `[x]` until final commit; blocker item remains open.
- **Bug Backlog item selected for bugfix**: NOT APPLICABLE is a backlog feature, not `FIX-XXX`.
- **Spec/branch naming complies with FB/FIX rule n**: Spec directory and branch are called `FB-040-chat-message-quotas`.
- **Dedicated git branch created for bugfix**: NOT APPLICABLE.
- **Final commit for bugfix scheduled**: NOT APPLICABLE.
- **MVP/US market/out-of-scope checked**: PASS - SMS and chat usage are included in the tariff MVP; pricing page, billing lifecycle and new admin screens outside scope.
- **UI/navigation agreed to plan**: PASS spec captures the absence of new pages/navigation and the selected solution for the existing ChatWebApp inline error/block state.
- **Visual style of INSPINIA/Bootstrap/Font Awesome saved**: Portal UI does not receive new components; ChatWebApp uses the existing composer/error style.
- **Portal UI Conventions Complied with**: PASS - Portal notification stack retains the existing pattern; ChatWebApp quota block remains inline state in the current chat UI.
- **UILib examples reviewed for UI/navigation**: NOT APPLICABLE - no new UI/layout/navigation solutions added.
- **UI tests for UI changes scheduled**: PASS - add `Portal.UiTests/FB-040-chat-message-quotas.cs` for ChatWebApp quota exhaustion, disabled composer, Free attachment block and link-send/SMS visible behavior where applicable; run through `UiBrowserLauncher`.
- **Pre-fix UI reproduction for bugfix executed/planned**: NOT APPLICABLE.
- **Post-fix UI regression scheduled for bugfix**: NOT APPLICABLE.
- **Playwright browser-launch contract saved**: PASS - feature-specific tests must use `Portal.UiTests/UiBrowserLauncher.cs`; direct `playwright.Chromium.LaunchAsync(...)` is prohibited.
- **No accidental complication/distributed components**: PASS - using the existing quota service and Database schema, without queues / microservices.
- **Security/config/data Rules Complied with**: All tariff/business limits remain in MS SQL; secrets/provider settings do not change.
- **`.env.example` Updated for New Connections/Integrations**: NOT APPLICABLE - No new provider/bootstrap variables are added.
- **Database Project: Source of Truth for Schema**: PASS - seed/index changes are planned in `Database`.
- **Business settings/tariffs are stored in the database**: ZZXPH0ZZ/ZZXPH1ZZ remains a source of limits and capabilities.
- **Schema sync with remote target database planned**: PASS - Quickstart requires schema compare/sync plan, backup/rollback confirmation and post-sync verification rows.
- **EF Core Models and Database Project aligned**: PASS - new quota constants/indices and EF behavior must be agreed without EF migrations.
- **Logging and error handling planned**: PASS - quota allowed/blocked/consumed, config errors, concurrency/idempotency events are logged through Serilog without PII/transcript/provider secrets.
- **Runtime service debug panel applied correctly**: NOT APPLICABLE - No mandatory runtime debug panel is required; Serilog and usage ledger are sufficient.
- **Tests/tests added or scheduled**: PASS - backend and Playwright checks described in spec/quickstart.
- **Documentation and specifications in Russian**: PASS.

## Structure of the project

### Documentation of this feature

```text
specs/FB-040-chat-message-quotas/
├── spec.md
├── plan.md
├── research.md
├── data-model.md
├── quickstart.md
├── contracts/
│   └── quota-runtime-contract.md
├── checklists/
│   └── requirements.md
└── tasks.md
```

### Source code from the repository root

```text
Portal/
├── Services/
│   ├── Quotas/
│   │   ├── IQuotaService.cs
│   │   ├── QuotaContracts.cs
│   │   └── QuotaService.cs
│   ├── LinkMessages/
│   │   └── LinkMessageDeliveryService.cs
│   ├── Attachments/
│   │   └── ChatSessionAttachmentService.cs
│   ├── ChatAi/
│   │   └── ChatOrchestrationService.cs
│   └── ChatSessions/
│       └── ChatSessionOperatorService.cs
├── Data/ApplicationDbContext.cs
└── Models/

ChatWebApp/
├── Pages/
│   ├── Link.cshtml
│   └── Link.cshtml.cs
└── Services/ChatSessions/ChatSessionService.cs

Database/
└── dbo/
    ├── Tables/QuotaUsageEvents.sql
    └── PostDeployment/SeedSettings.sql

Portal.Tests/
├── Quotas/
├── LinkMessages/
├── Attachments/
└── ChatSessions/

Portal.UiTests/
└── FB-040-chat-message-quotas.cs
```

**Decision on structure**: FB-040 does not add a separate quota subsystem. The existing FB-004 `IQuotaService` remainsThe new contract is supported keys and idempotency/overage behavior. Runtime enforcement is built intoservices that actually store consumable entities so that the use source ids match `ChatMessage.Id`, `ChatSessionAttachment.Id`,`LinkSendAttempt.Id`.

## Phase 0: Research

- Resolved: no new usage tables; `QuotaUsageCounters` and `QuotaUsageEvents` are sufficient if you add new keys/source types and idempotency rule on ZZXPH2ZZ/ZZXPH3ZZ.Z
- Resolved: `MonthlyMessages` = only communication elements within open chat; `LinkMessageDeliveryService` must use the new key `MonthlyChatLinkSends`.
- Resolved: `MonthlySmsMessages` applies to accepted/submitted SMS send attempt as 1 unit regardless of carrier segments; Free remains blocked by `SmsSending`.
- Resolved: Free attachments are disabled via `PlanCapabilities.Attachments = 0`, but paid attachments additionally consume `MonthlyMessages` as chat artifact.
- Resolved: for the last client message at the limit limit, you need a limited overage-flow: already accepted client messagereceives a maximum of one mandatory AI reply, the reply is also recorded in `MonthlyMessages`, after which the composer is blocked.
- Resolved: no transfer of old ZZXPH0ZZ/ZZXPH1ZZ usage is performed; new keys start from scratch when there is no counter rows/events for these keys after release.

## Phase 1: Design

**Data model**: [data-model.md](Zdata-model.md) describes new quota keys, baseline Free/Basic/Gold values, source types,idempotency index for `QuotaUsageEvents`, seed changes and no migration/backfill old link-send usage.

**Contracts**: [contracts/quota-runtime-contract.md] (contracts/quota-runtime-contract.md) describes internal runtime contract: check/consume/overage semantics, source id rules, link-send/SMS ordering, ChatWebApp blocked response and requirements for parallel sessions.

**Quick start/checkout**: [quickstart.md](Zquickstart.md) captures build/test commands, schema compare/sync, seed verification, backend quota scenarios, Playwright UI flow and readiness through `/Chats`.

**Backlog closeout**: After successful implementation, backend/UI tests and Database sync verification update line only`FB-040` at `docs/Feature-Backlog.md` on `[x]` before the final commit. If any blocker remains, the string remains `[ ]`.

**Agent context**: `AGENTS.md` is updated between `<!-- SPECKIT START -->` and `<!-- SPECKIT END -->` on `specs/FB-040-chat-message-quotas/plan.md`.

## Post-Design Constitution Check

- **Architecture of MVC/Razor**: PASS design uses existing services and a common base.
- **BRD Product.Name counted**: PASS - tariff matrix and managed limits remain BRD-backed.
- **Feature Backlog item selected**: PASS - `FB-040`.
- **Feature Backlog Closeout Planned**: PASS.
- **Bug Backlog item selected for bugfix**: NOT APPLICABLE.
- **Spec/branch naming complies with FB/FIX rule n**: PASS.
- **Dedicated git branch created for bugfix**: NOT APPLICABLE.
- **Final commit for bugfix scheduled**: NOT APPLICABLE.
- **MVP/US market/out-of-scope checked**: PASS.
- **UI/navigation agreed to plan**: There are no new navigation/UI alternatives.
- **Visual style of INSPINIA/Bootstrap/Font Awesome saved**: PASS.
- **Portal UI Conventions Complied with**: PASS.
- **UILib examples reviewed for UI/navigation**: NOT APPLICABLE.
- **UI tests for UI changes scheduled**: PASS - `Portal.UiTests/FB-040-chat-message-quotas.cs`.
- **Pre-fix UI reproduction for bugfix executed/planned**: NOT APPLICABLE.
- **Post-fix UI regression scheduled for bugfix**: NOT APPLICABLE.
- **Playwright browser-launch contract saved**: PASS.
- **No accidental complication/distributed components**: PASS.
- **Security/config/data Rules Complied with**: PASS.
- **`.env.example` Updated for New Connections/Integrations**: NOT APPLICABLE.
- **Database Project: Source of Truth for Schema**: PASS.
- **Business settings/tariffs are stored in the database**: PASS.
- **Schema sync with remote target database planned**: PASS.
- **EF Core Models and Database Project aligned**: PASS.
- **Logging and error handling planned**: PASS.
- **Runtime service debug panel applied correctly**: NOT APPLICABLE.
- **Tests/tests added or scheduled**: PASS.
- **Documentation and specifications in Russian**: PASS.

## Tracking complexity

> Fill in only if there are violations of constitutional review that have been explicitly agreed upon.

| Violation | Why? | Why a simpler option was rejected |
|-----------|--------------|----------------------------------------|
| No. | Not applicable. | Not applicable. |
