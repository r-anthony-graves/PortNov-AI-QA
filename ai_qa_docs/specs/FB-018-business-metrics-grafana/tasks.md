# Tasks: FB-018 Business Metrics for Grafana

**Input data**: Design documents from `specs/FB-018-business-metrics-grafana/`
**Preconditions**: [plan.md](./plan.md), [spec.md](./spec.md), [research.md](./research.md), [data-model.md](./data-model.md), [quickstart.md](./quickstart.md), [contracts/metrics-push-contract.md](./contracts/metrics-push-contract.md), [contracts/grafana-dashboard-contract.md](./contracts/grafana-dashboard-contract.md)

**Tests**: backend logic FB-018 contains configuration binding, validation, HTTP send failure handling, labelsanitization and data aggregation, so tests in `Portal.Tests` are mandatory. `Portal.UiTests` is used only as externalGrafana integration/browser-boundary check; Portal/ChatWebApp user UI does not change.

**Observability**: tasks include Serilog-safe diagnostics, no PII/secrets in metrics payload/logs, no directbrowser send metrics and no-Database-persistence check. Runtime service debug panel is not used.

**Organization**: The tasks are grouped by user story so that each story can be implemented and verified independently after a common foundation.

## Format: '[ID] [P?] [Story] Description'

- **[P]**: can be executed in parallel if the files are different and there is no dependency
- **[Story]**: user story from `spec.md` (`US1`, `US2`, `US3`, `US4`).
- The description indicates the exact path to the file or expressly indicates `no file changes`

## Phase 1: Setup (Common Infrastructure)

**Appointment**: Prepare the context of FB-018 without changing runtime behavior.

- [X] T001 Check the current feature context: branch `FB-018-business-metrics-grafana`, `.specify/feature.json`, `AGENTS.md` and `specs/FB-018-business-metrics-grafana/plan.md` (no file changes)
- [X] T002 No Portal/ChatWebApp UI changes and external Grafana observability artifact (no file changes)
- [X] T003 `metrics-requirements.md` remains the source of truth for metric names, labels, browser boundary and Grafana panel recommendations (no file changes)
- [X] T004 [P] Check/update `Metrics__EndpointUrl` and `Metrics__SnapshotIntervalSeconds` without API key in `.env.example`, `Portal/.env.example`, `ChatWebApp/.env.example`, `Util/.env.portal.example` and `Util/.env.chatwebapp.example`
- [X] T005 [P] Create directories for feature code/test artifacts: `Portal/Services/Metrics/`, `ChatWebApp/Services/Metrics/`, `Portal.Tests/Metrics/`, `Util/grafana/`, `Util/metrics/`
- [X] T006 [P] `Portal/Views/`, `Portal/wwwroot/`, `_Navigation`, `_TopNavbar` and `docs/Portal-UI-Conventions.md` do not require changes for FB-018 (no file changes)

---

## Phase 2: Foundational (Blocking Preconditions)

**Appointment**: A common metrics foundation without which user stories cannot be implemented securely.

**Critical: You cannot start a user story work until this phase is complete.

- [X] T007 [P] Create runtime configuration model `Portal/Configuration/MetricsOptions.cs` for `Metrics__EndpointUrl`, `Metrics__SnapshotIntervalSeconds` default `30`, service name, timeout and max batch size
- [X] T008 [P] Create payload DTOs `Portal/Services/Metrics/MetricsPayloadModels.cs` for `MetricBatch`, `MetricValue`, `BusinessMetricSnapshot` and `MetricsSendResult`Z
- [X] T009 [P] Create metric allowlist, `collection_mode` metadata and label metadata in `Portal/Services/Metrics/BusinessMetricDefinitions.cs` based on `metrics-requirements.md`
- [X] T010 Create PII/high-cardinality label sanitizer in `Portal/Services/Metrics/MetricsLabelSanitizer.cs`
- [X] T011 Create HTTP sender `Portal/Services/Metrics/MetricsClient.cs` using `IHttpClientFactory`, JSON batch POST and safe timeout/failure categories
- [X] T012 Create dispatch abstractions `Portal/Services/Metrics/IBusinessMetricProducer.cs` and `Portal/Services/Metrics/MetricsDispatcher.cs` for producer collection, validation, batching and non-blocking send
- [X] T013 Create periodic snapshot hosted service `Portal/Services/Metrics/BusinessMetricsHostedService.cs` using `Metrics__SnapshotIntervalSeconds` default `30`, emitting only `collection_mode=snapshot_periodic` and never blocking business flows
- [X] T014 `MetricsOptions`, named `HttpClient`, `MetricsClient`, `MetricsDispatcher`, `BusinessMetricsHostedService`, event producers and snapshot producers in `Portal/Program.cs`
- [X] T015 `MetricsOptions`, named `HttpClient`, `MetricsClient`, `MetricsDispatcher`, `BusinessMetricsHostedService`, event producers and snapshot producers in `ChatWebApp/Program.cs`
- [X] T016 Add Serilog-safe event categories/constants for configuration loaded/disabled, send success/failure, invalid metric dropped and sanitization in `Portal/Services/Metrics/MetricsLogEvents.cs`
- [X] T017 [P] No Database schema/EF migrations are introduced for foundation in `Database/` and `Portal/Data/ApplicationDbContext.cs` (no file changes)
- [X] T018 [P] No API key option/header is introduced for metrics in `Portal/Configuration/MetricsOptions.cs` and `Portal/Services/Metrics/MetricsClient.cs` (no file changes)

**Checkpoint: Foundation is ready, user stories can be implemented.

---

## Phase 3: User Story 1 - Get business metrics from backend components (Priority: P1)

**Purpose**: `Portal` and `ChatWebApp` send PII-safe business metrics to the internal metrics endpoint without exposing the endpoint to browsers.

**Independent verification**: run backend tests with fake HTTP handler and verify payload contract, labels, service names, disabled endpoint behavior, send failure handling and representative producer output.

### Tests / Verification for User History 1

- [X] T019 [P] [US1] Add payload serialization contract tests for `service`, `metrics`, numeric values, required `collection_mode` and batch shape in `Portal.Tests/Metrics/FB018_MetricsPayloadContractTests.cs`
- [X] T020 [P] [US1] Add configuration tests for missing/invalid/validZ `Metrics__EndpointUrl`, `Metrics__SnapshotIntervalSeconds`, no API key and derived enabled state in `Portal.Tests/Metrics/FB018_MetricsConfigurationTests.cs`
- [X] T021 [P] [US1] Add HTTP client tests for batch POST, timeout, non-2xx, network failure and non-blocking result categories in ZZXPH0Z
- [X] T022 [P] [US1] Add sanitizer/allowlist tests for forbidden PII/secrets/high-cardinality labels, required `collection_mode` and finite numeric values in ZZXPH1Z
- [X] T023 [P] [US1] Add dispatcher tests for invalid metric dropping, empty batch no-op, zero denominator safe rates and Serilog-safe result metadata in `Portal.Tests/Metrics/FB018_MetricsDispatcherTests.cs`
- [X] T024 [P] [US1] Add Portal producer tests for onboarding/templates/links/session funnel/support/quotas/billing/delivery/webhooks/exports/security/data-quality representative metrics and `collection_mode` values in `Portal.Tests/Metrics/FB018_PortalMetricProducerTests.cs`
- [X] T025 [P] [US1] Add ChatWebApp producer tests for link opens, sessions, messages, completion and attachments in `Portal.Tests/Metrics/FB018_ChatWebAppMetricProducerTests.cs`
- [X] T026 [P] [US1] Add log-safety tests that metrics diagnostics do not include endpoint secrets, payload bodies, message text, transcript, current page, Stripe payload or file data in `Portal.Tests/Metrics/FB018_MetricsLogSafetyTests.cs`

### Implementation of user history 1

- [X] T027 [US1] Implement `MetricsOptions` binding and validation behavior in `Portal/Configuration/MetricsOptions.cs`
- [X] T028 [US1] Implement JSON models, finite numeric validation and required `collection_mode` validation in `Portal/Services/Metrics/MetricsPayloadModels.cs`
- [X] T029 [US1] Populate initial allowlisted metric names, value kinds, collection modes and allowed labels from `metrics-requirements.md` in `Portal/Services/Metrics/BusinessMetricDefinitions.cs`
- [X] T030 [US1] Implement label/value sanitization and drop reasons in `Portal/Services/Metrics/MetricsLabelSanitizer.cs`
- [X] T031 [US1] Implement batch POST sender with no API key header, bounded timeout and safe failure results in `Portal/Services/Metrics/MetricsClient.cs`
- [X] T032 [US1] Implement producer orchestration, batch validation, `collection_mode` enforcement, zero/empty handling and safe Serilog diagnostics in `Portal/Services/Metrics/MetricsDispatcher.cs`
- [X] T033 [US1] Implement Portal periodic snapshot producer for registrations, email confirmation, activation, active users, templates, links, sessions, support, quotas, billing, delivery/webhooks, exports, forbidden access and analytics data quality in `Portal/Services/Metrics/PortalSnapshotMetricProducer.cs`
- [X] T034 [US1] Implement Portal event-based producer for quota blocked actions, checkout/payment outcomes, delivery/webhook outcomes, exports, forbidden access and support message outcomes in `Portal/Services/Metrics/PortalEventMetricProducer.cs`
- [X] T035 [US1] Implement ChatWebApp event-based runtime producer for public link opens, session started/completed, messages, attachment usage and runtime validation outcomes in `ChatWebApp/Services/Metrics/ChatWebAppMetricProducer.cs`
- [X] T036 [US1] Wire event-based metrics dispatcher/producers into existing runtime flows without user-visible failures in `Portal/Services/ChatLinks/LinkResolutionService.cs`, `ChatWebApp/Services/ChatSessions/ChatSessionService.cs`, `Portal/Services/SupportChat/SupportChatStreamingService.cs`, `Portal/Services/Billing/StripeWebhookProcessor.cs`, `Portal/Services/EventNotifications/EventWebhookDeliveryAdapter.cs` and `Portal/Services/DialogExport/DialogExportQueryService.cs`

**Checkpoint**: US1 operates independently; fake endpoint/backend tests verify metrics payload delivery and browser-facing clients do not participate.

---

## Phase 4: User Story 2 - See Grafana dashboard over business workflow (Priority: P1)

**Purpose**: Grafana contains a reproducible dashboard grouped by business workflow and aligned with `metrics-requirements.md` visualization recommendations.

**Independent verification**: inspect dashboard JSON/provisioning artifact and run artifact tests that verify required groups, representative panels, panel families and no credentials.

### Tests / Verification for User History 2

- [X] T037 [P] [US2] Add dashboard artifact tests for required groups, panel titles and no credential fields in `Portal.Tests/Metrics/FB018_GrafanaDashboardArtifactTests.cs`
- [X] T038 [P] [US2] Add Grafana panel recommendation mapping tests against `metrics-requirements.md` groups in `Portal.Tests/Metrics/FB018_GrafanaPanelContractTests.cs`

### Implementation of user history 2

- [X] T039 [US2] Create reproducible Grafana dashboard artifact `Util/grafana/fb-018-business-metrics-dashboard.json` with dashboard title `FB-018 Business Metrics`
- [X] T040 [US2] Add Acquisition/Onboarding, Chat Funnel and AI/Structured Data Quality rows and panels to `Util/grafana/fb-018-business-metrics-dashboard.json`
- [X] T041 [US2] Add Support, Quotas/Billing, Delivery/Webhooks and Export/Security/Data Quality rows and panels to `Util/grafana/fb-018-business-metrics-dashboard.json`
- [X] T042 [US2] Ensure Grafana queries in `Util/grafana/fb-018-business-metrics-dashboard.json` reference allowlisted metric names from `metrics-requirements.md`
- [X] T043 [US2] Document dashboard import/provisioning steps, datasource assumptions and no-credential rule in `Util/grafana/README.md`
- [X] T044 [US2] Update `specs/FB-018-business-metrics-grafana/quickstart.md` with the final dashboard artifact path and expected dashboard title/groups

**Checkpoint: US2 operates independently; dashboard artifact can be reviewed/imported without code changes and contains no secrets.

---

## Phase 5: User Story 3 - Check Grafana settings through Playwright UI tests (Priority: P1)

**Purpose**: `Portal.UiTests` can verify external Grafana dashboard availability and browser-boundary requirements without treating Grafana as Portal UI.

**Independent verification**: run `dotnet test Portal.UiTests/Portal.UiTests.csproj --settings Portal.UiTests/portal-ui.local.runsettings --filter FullyQualifiedName~FB_018_business_metrics_grafana`.

### Tests / Verification for User History 3

- [X] T045 [P] [US3] Add safe Grafana configuration helpers for `GRAFANA_BASE_URL`, `GRAFANA_LOGIN` and `GRAFANA_PASSWORD` parameter names in `Portal.UiTests/UiTestConfiguration.cs`
- [X] T046 [P] [US3] Add external Grafana dashboard Playwright test scaffold using `UiBrowserLauncher` in `Portal.UiTests/FB-018-business-metrics-grafana.cs`
- [X] T047 [P] [US3] Add browser-boundary Playwright checks for Portal/ChatWebApp pages not exposing `Metrics__EndpointUrl` in `Portal.UiTests/FB-018-business-metrics-grafana.cs`

### Implementation of user history 3

- [X] T048 [US3] Implement Grafana login flow and safe missing-credential blocker messages in `Portal.UiTests/FB-018-business-metrics-grafana.cs`
- [X] T049 [US3] Implement dashboard search/open checks for `FB-018 Business Metrics` in `Portal.UiTests/FB-018-business-metrics-grafana.cs`
- [X] T050 [US3] Implement required group and representative panel assertions without credential values in assertion messages in `Portal.UiTests/FB-018-business-metrics-grafana.cs`
- [X] T051 [US3] Implement network/DOM checks that Portal/ChatWebApp pages do not expose `Metrics__EndpointUrl` or call the internal metrics endpoint in `Portal.UiTests/FB-018-business-metrics-grafana.cs`
- [X] T052 [US3] Update external Grafana test notes and filter command in `Portal.UiTests/README.md`
- [X] T053 [US3] Verify `Portal.UiTests/FB-018-business-metrics-grafana.cs` has no direct `playwright.Chromium.LaunchAsync(...)` calls and uses only `Portal.UiTests/UiBrowserLauncher.cs` (no file changes)

**Checkpoint: US3 operates independently when Grafana is reachable; unavailable Grafana/credentials produces safe integration blocker diagnostics.

---

## Phase 6: User Story 4 - Implement metrics by stages (Priority: P2)

**Purpose**: team can ship FB-018 in explicit phases: contract/config, core metrics, Grafana setup, Playwright verification and end-to-end smoke.

**Independent verification**: quickstart and task results show a separate command/result for each phase gate.

### Tests / Verification for User History 4

- [X] T054 [P] [US4] Add phase-gate checklist for PHASE-001..PHASE-005 in `specs/FB-018-business-metrics-grafana/quickstart.md`
- [X] T055 [P] [US4] Add local fake metrics endpoint instructions and script path for safe smoke verification in `specs/FB-018-business-metrics-grafana/quickstart.md`
- [X] T056 [P] [US4] Add end-to-end smoke test plan for fake endpoint delivery and Grafana dashboard zero/non-empty state in `specs/FB-018-business-metrics-grafana/quickstart.md`

### Implementation of user history 4

- [X] T057 [US4] Create local fake metrics endpoint helper `Util/metrics/fb-018-fake-metrics-endpoint.ps1` that captures JSON payloads without API key and without storing secrets
- [X] T058 [US4] Add e2e smoke tests using fake metrics endpoint in `Portal.Tests/Metrics/FB018_EndToEndMetricsSmokeTests.cs`
- [X] T059 [US4] Record per-phase verification commands and expected outputs in `specs/FB-018-business-metrics-grafana/quickstart.md`
- [X] T060 [US4] Ensure `specs/FB-018-business-metrics-grafana/tasks.md` keeps PHASE-001..PHASE-005 dependencies explicit and does not mark FB-018 closed before all required verification passes

**Checkpoint: US4 operates independently as rollout documentation/test harness; implementation can stop at each gate with a concrete verification result.

---

## Final Phase: Polish and Cross-cutting Concerns

**Appointment**: Final verification, security, documentation and closeout.

- [X] T061 [P] `specs/FB-018-business-metrics-grafana/tasks.md`: Every task starts with `- [X] T###`, story tasks include `[US#]`, file paths are present (no file changes)
- [X] T062 [P] Check the absence of `NEEDS CLARIFICATION`, `TODO`, hardcoded Grafana credentials or `API_KEY` in `specs/FB-018-business-metrics-grafana/`, `metrics-requirements.md`, `Portal/Services/Metrics/`, `ChatWebApp/Services/Metrics/`Z, ZZXPH7Z (no file changes)
- [X] T063 [P] Check absence of direct browser metrics endpoint exposure in `Portal/Views/`, `Portal/wwwroot/`, `ChatWebApp/Pages/` and `ChatWebApp/wwwroot/` (no file changes)
- [X] T064 Check the absence of Database schema changes and EF migrations in `Database/`, `Portal/Data/ApplicationDbContext.cs` and `Portal/Migrations/` (no file changes)
- [X] T065 Run backend tests `dotnet test Portal.Tests/Portal.Tests.csproj --filter FB018` and record result in `specs/FB-018-business-metrics-grafana/quickstart.md`
- [X] T066 Run build `dotnet build Portal.sln`; if ZZXPH1ZZ/SSDT blocks local build, run `dotnet build Portal/Portal.csproj --no-restore` and `dotnet build ChatWebApp/ChatWebApp.csproj --no-restore`, then record blocker in `specs/FB-018-business-metrics-grafana/quickstart.md`
- [X] T067 Check readiness `GET http://localhost:64921/Chats`; if Portal is not running, start `docker compose -f Util/docker-compose.yml up --build -d` before UI-test run and record whether compose was started in `specs/FB-018-business-metrics-grafana/quickstart.md`
- [X] T068 Perform external Grafana/browser-boundary UI tests `dotnet test Portal.UiTests/Portal.UiTests.csproj --settings Portal.UiTests/portal-ui.local.runsettings --filter FullyQualifiedName~FB_018_business_metrics_grafana` and record result/blocker in `specs/FB-018-business-metrics-grafana/quickstart.md`
- [X] T069 If compose stack was started only for FB-018 tests, stop it with `docker compose -f Util/docker-compose.yml down` and record cleanup in `specs/FB-018-business-metrics-grafana/quickstart.md`
- [X] T070 Playwright browser-launch contract with `rg -n "Chromium\\.LaunchAsync" Portal.UiTests` and confirm only `Portal.UiTests/UiBrowserLauncher.cs` launches browsers (no file changes)
- [X] T071 observability/security: metrics logs, dashboard artifact and UI-test diagnostics do not include PII, endpoint secretsGrafana credential values, message text, transcript, current page, Stripe payload or file data (no file changes)
- [X] T072 After successful checks, update only `FB-018` in `docs/Feature-Backlog.md` from `[ ]` to `[x]`; if metrics endpoint/Grafana remains access blocked, leave `FB-018` open and document blocker in `specs/FB-018-business-metrics-grafana/quickstart.md`Z

---

## Dependencies and implementation

- **Setup (Phase 1)**: no dependencies.
- **Foundational (Phase 2)**: depends on Setup and blocks all user stories.
- **US1 (Phase 3)**: depends on Foundational; provides working backend metrics pipeline and is the MVP.
- **US2 (Phase 4)**: depends on Foundational and can run after or parallel with late US1 producer work once metric names are fixed.
- **US3 (Phase 5)**: depends on US2 dashboard artifact and Grafana availability; browser-boundary checks also depend on runnable Portal/ChatWebApp.
- **US4 (Phase 6)**: depends on Foundational and can evolve alongside US1-US3, but final phase-gate evidence depends on selected implementation scope.
- **Final Phase**: after selected user stories; full closeout requires US1+US2+US3+US4 verification.

## Parallel opportunities

- **Setup**: T004, T005 and T006 can run in parallel.
- **Foundation**: T007, T008, T009 and T010 can run in parallel before T011-T016.
- **US1 tests**: T019-T026 can be written in parallel across separate `Portal.Tests/Metrics/*` files.
- **US1 producers**: T033, T034 and T035 can run in parallel after T029-T032 stabilize shared definitions.
- **US2**: T037 and T038 can run in parallel; T040 and T041 can run in parallel after T039 creates dashboard artifact.
- **US3**: T045, T046 and T047 can run in parallel before T048-T051 fill the test details.
- **US4**: T054, T055 and T056 can run in parallel.
- **Final checks**: T061-T064 can run in parallel before command-based checks T065-T070.

## Implementation strategy

### MVP first

1. Complete Phase 1 and Phase 2.
2. Complete US1: backend-only metrics payload, send path, sanitization, producers and backend tests.
3. Verify US1 independently with fake endpoint/backend tests before Grafana work.

### Incremental delivery

1. Add US2 dashboard artifact and artifact tests once metric names are stable.
2. Add US3 Playwright verification after dashboard is importable/reachable in Grafana.
3. Add US4 phase-gate documentation/test harness so remaining rollout can be tracked without closing FB-018 prematurely.
4. Run final build/tests/security/no-DB checks, then update `docs/Feature-Backlog.md` only if all required verification passes.

## Notes

- Do not add EF migrations, Database schema changes or raw metric payload storage for FB-018 without returning to spec/plan.
- Do not add Portal/ChatWebApp UI pages, navigation, views, static assets or `UILib`-driven UI work; Grafana is external observability.
- Do not expose `Metrics__EndpointUrl` or Grafana credentials to browsers.
- Do not add API key handling for the metrics endpoint.
- Do not print or document Grafana credential values from `Portal.UiTests/portal-ui.local.runsettings`.
- Feature-specific Playwright code must use `Portal.UiTests/UiBrowserLauncher.cs`.
- `metrics-requirements.md` remains the source of truth for metrics, labels and recommended Grafana panel types.
