# Implementation Plan: FB-018 Business Metrics for Grafana

** Branch**: `FB-018-business-metrics-grafana` | **Date**: 2026-06-15 | ** Specification**: [spec.md](./spec.md)
**Input data**: specification from `specs/FB-018-business-metrics-grafana/spec.md`

## Summary

Ficha replaces FB-018 backlog focus on ELK backend-only business metrics with PII-safe product metricsfrom `Portal` and `ChatWebApp` to the internal metrics endpoint for display in Grafana. Approach: fix the contract payload from[metrics-requirements.md](../../metrics-requirements.md), add common DTO/options/client/allowlist to the backend layer, connect metric producers to existing onesservices and data without a new database scheme, create an external Grafana dashboard contract and verify it through `Portal.UiTests` asintegration check. Portal/ChatWebApp user UI does not change.

## Technical context

**Language/version**: C#/.NET 8, ASP.NET Core MVC/Razor Views for `Portal`, Razor Pages for `ChatWebApp`, no new frontend pipeline
**Basic dependencies**: ASP.NET Core MVC/Razor Pages, EF Core, Identity, Serilog, ZZXPH0ZZ/ZZXPH1ZZ, `System.Text.Json`, ZZXPH3ZZ/environment configuration, xUnit/FluentAssertions, Playwright.NET in `Portal.UiTests`
**Warehouse: MS SQL via EF Core remains a source of business data; no new database scheme is planned. Raw metricPayloads are not saved in MS SQL. Runtime counters/in-memory snapshots are only allowed as an auxiliary source.shipping.
**Testing**: `dotnet build Portal.sln`; `dotnet test Portal.Tests/Portal.Tests.csproj --filter FB018`; `dotnet test Portal.UiTests/Portal.UiTests.csproj --settings Portal.UiTests/portal-ui.local.runsettings --filter FullyQualifiedName~FB_018_business_metrics_grafana`
**Target platform**: ASP.NET Core web application: `Portal` + `ChatWebApp` with common MS SQL base and internal metrics endpoint
**Type of project**: ASP.NET Core MVC modular monolith with a separate `ChatWebApp` project in the same solution
**Productivity objectives**: sending metrics does not block user flows; HTTP call has a short timeoutSafe failure logging; periodic snapshot collector runs every `Metrics__SnapshotIntervalSeconds` seconds with default`30`; aggregates are calculated from existing data without heavy requests for each request; rates are not sentNaN/InfinityZZ
**Limitations**: save route `{controller=Home}/{action=Main}/{id?}`, layout/sidebar/topbar, Identity flow, Database-project schema workflow; do not addmicroservice, queue, new Portal UI, public browser metrics endpoint, API key, EF migrations or raw storagemetrics in DB
**Scale/volume**: common metrics DTO/options/client/allowlist, event-based and periodic snapshot producers for MVP groups, `.env.example` verification for `Metrics__EndpointUrl` and `Metrics__SnapshotIntervalSeconds`, mandatory `collection_mode` label, Grafana dashboard contract/provisioning artifact, backend tests and external Grafana Playwright integration test

## Constitutional review

GATE: must pass to Phase 0 research. Repeat after Phase 1 design. *

- **Architecture of MVC/Razor**: PASS. The implementation remains in existing web projects and services; there are no new backend services/microservices.
- **BRD Product.Name counted**: PASS. Spec refers to `docs/Product.Name-BRD.md` sections 5.9 and 7 for business/operational metrics, PII-safe events, completion, AI latency, delivery, quotas and API health.
- **Feature Backlog item selected**: PASS. `docs/Feature-Backlog.md` item `ZFB-018: Business Metrics for Grafana` is used.
- **Feature Backlog Closeout Planned**: PASS. After successful implementation and validation, only the `FB-018` string will be updated from `[ ]` to `[x]` until the final commit; the blocker item remains open.
- **Bug Backlog item selected for bugfix**: Not APPLICABLE. This is a backlog feature, not `FIX-XXX`.
- **Spec/branch naming complies with FB/FIX rule n**: PASS. Branch `FB-018-business-metrics-grafana`, spec path `specs/FB-018-business-metrics-grafana`.
- **Dedicated git branch created for bugfix**: NOT APPLICABLE.
- **Final commit for bugfix scheduled**: NOT APPLICABLE.
- **MVP/US market/out-of-scope checked**: PASS. Ficha supports MVP measurability onboarding, usage, quotas, billing and funnel metrics; HIPAA/mobile/team accounts/public SLA remain out-of-scope.
- **UI/navigation agreed to plan**: PASS. Spec explicitly captures that Portal/ChatWebApp UI and navigation do not change; Grafana dashboard is an external observability artifact, not a Portal UI.
- **Visual style of INSPINIA/Bootstrap/Font Awesome saved**: PASS. User pages and shared layouts do not change.
- **Portal UI Conventions Complied with**: Not APPLICABLE. Ficha does not add Portal tabs, confirmation dialogs, notifications, forms or pages.
- **UILib examples reviewed for UI/navigation**: NOT APPLICABLE. UI/navigation changes are absent; Grafana panel types are defined in `metrics-requirements.md` and not in `UILib`.
- **UI tests for UI changes scheduled**: Not APPLICABLE. There is no user UI functionality. `Portal.UiTests/FB-018-business-metrics-grafana.cs` is an external Grafana integration check and browser-boundary smoke.
- **Pre-fix UI reproduction for bugfix executed/planned**: NOT APPLICABLE.
- **Post-fix UI regression scheduled for bugfix**: NOT APPLICABLE.
- **Playwright browser-launch contract saved**: PASS. Grafana integration test must use `Portal.UiTests/UiBrowserLauncher.cs`; direct `playwright.Chromium.LaunchAsync(...)` outside helper remains forbidden.
- **No accidental complication/distributed components**: PASS. Metrics endpoint already exists externally; implementation only adds client/producers in current projects and no new service/queue.
- **Security/config/data Rules Complied with**: PASS. `Metrics__EndpointUrl` is bootstrap `.env` config, no API key, no browser exposure, no PII/secrets in payload labels or logs.
- **`.env.example` Updated for New Connections/Integrations**: PASS. Required variable: `Metrics__EndpointUrl` with safe internal placeholder; no API key variable.
- **Database Project: Source of Truth for Schema**: NOT APPLICABLE. Preferred implementation has no schema changes.
- **Business settings/tariffs are stored in the database**: NOT APPLICABLE. Metrics endpoint URL is bootstrap runtime integration configuration, not a business-managed setting.
- **Schema sync with remote target database planned**: NOT APPLICABLE. No Database project changes planned.
- **EF Core Models and Database Project aligned**: NOT APPLICABLE. No EF model/schema changes planned; read-only queries use existing models.
- **Logging and error handling planned**: PASS. Serilog-safe diagnostics for configuration disabled/invalid, batch send success/failure, dropped metric/label and Grafana verification failures.
- **Runtime service debug panel applied correctly**: NOT APPLICABLE. FB-018 does not use or extend the runtime service debug panel; Grafana and Serilog are the observability surfaces.
- **Tests/tests added or scheduled**: PASS. Backend contract/client/producer tests and external Grafana Playwright integration check are planned.
- **Documentation and specifications in Russian**: PASS. Spec Kit artifacts are in Russian; technical identifiers remain English.

## Structure of the project

### Documentation of this feature

```text
specs/FB-018-business-metrics-grafana/
├── spec.md
├── plan.md
├── research.md
├── data-model.md
├── quickstart.md
├── contracts/
│   ├── metrics-push-contract.md
│   └── grafana-dashboard-contract.md
└── tasks.md
```

### Source code from the repository root

```text
Portal/
├── Configuration/
│   └── MetricsOptions.cs
├── Services/
│   └── Metrics/
│       ├── BusinessMetricDefinitions.cs
│       ├── BusinessMetricsHostedService.cs
│       ├── IBusinessMetricProducer.cs
│       ├── MetricsClient.cs
│       ├── MetricsDispatcher.cs
│       ├── MetricsLogEvents.cs
│       ├── MetricsPayloadModels.cs
│       ├── MetricsLabelSanitizer.cs
│       ├── PortalEventMetricProducer.cs
│       └── PortalSnapshotMetricProducer.cs
└── Program.cs

ChatWebApp/
├── Services/
│   └── Metrics/
│       └── ChatWebAppMetricProducer.cs
└── Program.cs

Portal.Tests/
└── Metrics/
    ├── FB018_MetricsClientTests.cs
    ├── FB018_MetricsPayloadContractTests.cs
    ├── FB018_MetricsProducerTests.cs
    └── FB018_MetricsSanitizationTests.cs

Portal.UiTests/
└── FB-018-business-metrics-grafana.cs

Util/
└── grafana/
    └── fb-018-business-metrics-dashboard.json
```

**Decision on structure**: shared metrics abstractions should live under `Portal/Services/Metrics` because `ChatWebApp` already references shared Portal models/services inside the same solution. `ChatWebApp/Services/Metrics` contains only runtime-specific producers/adapters where needed. No `Portal/Views`, `Portal/wwwroot`, `_Navigation`, `_TopNavbar`, Database SQL files or new frontend assets are planned.

## Phase 0: Research

Decisions and justifications are recorded in [research.md] (./research.md).

- Resolve backend-only browser boundary and confirm no direct client metrics sender.
- Decide metrics payload/options/client contract and safe send failure behavior.
- Decide metric name/label allowlist and PII sanitization rules.
- Decide MVP producer sources from existing Portal/ChatWebApp data without new schema.
- Decide Grafana dashboard setup/verification strategy.
- Decide Playwright credential/configuration handling for external Grafana.
- Decide whether Database schema is required.

## Phase 1: Design

**Data model**: runtime DTO/config entities are designed: `MetricsOptions`, `MetricBatch`, `MetricValue`, `MetricCollectionMode`, `BusinessMetricDefinition`, `MetricLabelSet`, `BusinessMetricSnapshot`, `MetricsSendResult`, ZZZXPH8Z. EF Core/domain schema changes are not planned.

**Contracts**: documented in [contracts/metrics-push-contract.md](./contracts/metrics-push-contract.md) and [contracts/grafana-dashboard-contract.md](./contracts/grafana-dashboard-contract.md). Contracts cover JSON payload, safe labels, failure behavior, backend/browser boundary, dashboard groups/panels and test configuration.

**Quick start/checkout**: [quickstart.md](./quickstart.md) describes env setup for `Metrics__EndpointUrl`, build, backend tests, Portal/ChatWebApp browser-boundary checks, external Grafana integration test through `UiBrowserLauncher`, dashboard verification, no-secret checks and no-schema verification.

**Backlog closeout**: after successful implementation and verification update only `FB-018` in `docs/Feature-Backlog.md` from `[ ]` to `[x]` before final commit. If metrics endpoint/Grafana/dashboard access blocks verification, keep `[ ]` and document blocker in final report.

**Agent context**: `AGENTS.md` is updated between `<!-- SPECKIT START -->` and `<!-- SPECKIT END -->` to point to `specs/FB-018-business-metrics-grafana/plan.md`.

### Revising the Constitution after Phase 1

- Architecture: PASS. Design stays in existing Portal/ChatWebApp service boundaries.
- UI/navigation: PASS/NOT APPLICABLE. No Portal UI changes; Grafana dashboard is external observability, not Portal UI.
- Browser-launch contract: PASS. Planned Playwright test uses `UiBrowserLauncher`.
- Security/config/data: PASS. Endpoint URL is server-side env config, no API key, no browser exposure, PII-safe allowlist.
- Database: PASS/NOT APPLICABLE. No schema changes or raw metric persistence.
- Observability/error handling: PASS. Serilog-safe diagnostics and Grafana dashboard contract planned; runtime service debug panel not used.
- Tests: PASS. Backend contract/client/producers plus external Grafana verification planned.
- Complexity: PASS. No violation of the constitution.

## Tracking complexity

There are no violations of the Constitution.

| Violation | Why? | Why a simpler option was rejected |
|-----------|--------------|----------------------------------------|
| N/A | N/A | N/A |
