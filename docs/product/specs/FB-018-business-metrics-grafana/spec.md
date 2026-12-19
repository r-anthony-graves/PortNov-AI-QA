# Feature Specification: Business Metrics for Grafana

**Feature Branch**: `FB-018-business-metrics-grafana`
**Created.**: 2026-06-15  
**Status**: Draft  
**Input description**: "ZFB-018: Implement backend-only transfer of business metrics from Portal and ChatWebApp to internalmetrics endpoint for Grafana. Requirements should be based on metrics-requirements.md, include a phased implementation of the configuration.Grafana dashboard metrics and settings via Portal.UiTests Playwright project. Grafana is available on http://192.168.0.77:3000, login and passwordadded to the portal-ui.local.runsettings.

## Purpose and boundaries

- **Purpose of the user script**: product owner and operation team see Product.Name business metrics in Grafanaonboarding, chat funnel, AI/structured data, support, quotas, billing, delivery/webhooks, exports and data quality without manual analysisand without PII disclosure.
- **Outside the region**: P0/SRE alerting, Serilog/Debug Panel replacement, direct collection of metrics from the browser, new Portal UImonitoring, storage of raw metric payloads in MS SQL, external publication of Grafana, customization of Grafana users/rolesOutside of test access, client-side UX telemetry, except for the future optional backend-mediated layer.
- **User roles affected**: product owner/operator, developer Portal/ChatWebApp, automated UI-test runner; end customers of ChatWebApp and ordinary users of Portal do not receive new screens.
- **BRD compliance**: `docs/Product.Name-BRD.md`, Sections 5.9 "Customer Metrics and ELK Integration" and 7 "Non-Functional Requirements"Parts of collecting operational and business metrics, PII-safe structured events, chat completion monitoring, AI latency,Delivery, quotas and API health. FB-018 updates the visualization channel from ELK to Grafana according to the current backlog item.
- **backlog correspondence**: `docs/Feature-Backlog.md`, `ZFB-018: Business Metrics for Grafana'; detailed list of metrics, payload format, labels, browser boundary and Grafana view recommendations are recorded in `metrics-requirements.md`.
- **Backlog closeout**: After successful implementation of item `FB-018` in `docs/Feature-Backlog.md` should be updated to `[x]` until final commit; if blocker is expected, item remains open and blocker is fixed.
- **Bug Backlog Compliance**: This is a backlog feature, not a bugfix.
- **Git workflow**: current branch `FB-018-business-metrics-grafana` created a pre-specify hook prior to the creation of spec/checklist artifacts.
- **MVP/US market/out-of-scope check**: The feature is included in MVP as a measurable business funnel, usage, and monetization; it does not add team accounts, native mobile app, HIPAA workflow, direct billing invoices, or formal public SLA.

## UI, navigation and coordination * (required for UI changes) *

- **Pages affected**: No changes to Portal or ChatWebApp pages. Grafana dashboard on `http://192.168.0.77:3000` is an external observability artifact, not a part of Portal UI.
- **Shapes affected**: No user forms in Portal/ChatWebApp. Grafana login are used only in the integration Playwright test through the parameters `GRAFANA_LOGIN` and `GRAFANA_PASSWORD` from `Portal.UiTests/portal-ui.local.runsettings` without inferring values to logs.
- **Affected tables/lists**: No Portal tables. In Grafana should appear dashboard panels for groups from `metrics-requirements.md`.
- **Changes to sidebar/topbar/breadcrumbs/profile/search**: Nope.
- **UI alternatives that require harmonization**: Portal/ChatWebApp UI and navigation do not change. Grafana requires a dashboard contract, not a Portal UI pattern.
- **Selected and agreed decision**: backend-only metrics pipeline + external Grafana dashboard. Portal/ChatWebApp browsers do not receive `Metrics__EndpointUrl` and do not send metrics directly.
- **UILib reference examples**: not applicable; the feature does not add or change Portal UI. Grafana panel types are defined in `metrics-requirements.md` and not through `UILib`.
- **Component style**: Portal layout, `_Navigation`, `_TopNavbar`, Bootstrap/INSPINIA are unchanged. Grafana panels must comply withRecommended types from `metrics-requirements.md`: Stat, Time series, Bar chart, Gauge/Bar gauge, Table, Histogram where available.
- **Portal UI Conventions**: not applicable to user UI; tabs/confirmation dialog/notification stack not used. The Playwright integration test must use a common `Portal.UiTests/UiBrowserLauncher.cs`.

## User scripts and check *(required)*

### User Story 1 - Get business metrics from backend components (Priority: P1)

The product owner sees Portal and ChatWebApp business events in Grafana without embedding external metrics endpoint into browser code.

**Why is this a priority?**: This is the base value slice FB-018; without backend metrics pipeline dashboard has no reliable data.

**Independent verification**: run Portal/ChatWebApp with `Metrics__EndpointUrl`, perform actions that create metrics, and check that the internal metrics endpoint receives a payload with `service`, `metrics[].name`, `metrics[].value` and PII-safe labels.

**Acceptance scenarios**:

1. **Dano.** configured by `Metrics__EndpointUrl`, ** when** Portal forms business metrics batch, ** then** endpoint receives JSON payload format from `metrics-requirements.md`.
2. **Dano.** public ChatWebApp runtime, ** when** link opens, session starts or message is received, **then**ChatWebApp only transfers backend-owned metrics and does not disclose metrics endpoint in browser response/scripts.
3. **Dano.** Metric payload contains labels, ** when** it is sent, ** then** labels do not contain email, phone, transcript body, current page HTML, API keys, Stripe payload/card data or file content.

---

### User Story 2 - See Grafana dashboard by business workflow (Priority: P1)

The owner of the product opens Grafana and sees clear panels onboarding, chat funnel, AI/structured data quality, support, quotas/billing and integrations.

**Why is this a priority?**: Metrics should not only be collected, but also presented so that they can be used to make product decisions.

**Independent verification**: open Grafana `http://192.168.0.77:3000`, log in credentials from runsettings, find dashboard FB-018 and verify panels/group names and visualization types.

**Acceptance scenarios**:

1. **Dano.** Grafana is available and credentials are specified in `portal-ui.local.runsettings`, ** when** UI test is included in Grafana, ** then** dashboard FB-018 is available without manually entering secrets into test code.
2. **Dano.** dashboard is open, ** when** the user is viewing the panels, ** then** he sees the groups Acquisition/Onboarding, ChatFunnel, AI/Data Quality, Support, Quotas/Billing, Delivery/Webhooks, Export/Security/Data Quality or equivalent business workflow groups.
3. **Dano.** The metric is rate/funnel/top-N/quota/duration, ** when** it is displayed in Grafana, **then** the panel type conforms to the `metrics-requirements.md` guidelines.

---

### User Story 3 - Check Grafana settings through Playwright UI tests (Priority: P1)

The development team runs Portal.UiTests and receives automatic verification that the Grafana dashboard is indeed created, available and contains the expected panels.

**Why is this a priority?**: The user explicitly requires that the Grafana dashboard be configured via the UITests Playwright project; this reduces the risk of "metrics are sent, but dashboard is not created."

**Independent verification**: run feature-specific UI test in `Portal.UiTests` with `FB018` filter and `portal-ui.local.runsettings` settings.

**Acceptance scenarios**:

1. **Dano.** `GRAFANA_LOGIN` and `GRAFANA_PASSWORD` are set in runsettings, ** when** UI test starts, **then** it uses these values without output to stdout, screenshots, traces or assertions.
2. **Dano.** Grafana is unavailable, ** when** the UI test runs, **then** the test reports an understandable integration blocker without disclosing credential values.
3. **Dano.** dashboard is absent or does not contain a mandatory panels group, ** when** UI test checks Grafana, **then** the test drops with a diagnosis of dashboard/panel name, but without secrets.

---

### User Story 4 - Implement metrics by stage (Priority: P2)

The team can implement FB-018 in stages: first contract and send, then key metrics, then Grafana dashboard and automated verification.

**Why is this a priority?**: The full list of metrics is wide; a step-by-step implementation allows you to get a working vertical slice without blocking the entire observability of the program.

**Independent verification**: Each stage has a separate verifiable result: payload contract, metric batch delivery, dashboard presence, UI-test verification.

**Acceptance scenarios**:

1. **Dano.** Step 1, ** when ** backend tests, ** then ** payload contract, `.env` configuration and browser boundary validated.
2. **Dano.** Phase 2 is completed, ** when ** business actions are performed, ** then ** core metrics from Portal and ChatWebApp are sent with expected names and labels.
3. **Dano.** 3/4 is completed, ** when ** starts the UI test, ** then ** Grafana dashboard and the mandatory panels are confirmed automatically.

### Border cases

- `Metrics__EndpointUrl` is missing or empty: feature degrades safely, business flows do not fail, sanitized diagnostic event is logged.
- Metrics endpoint is temporarily unavailable, returns non-2xx or timeout: business action is not blocked; failure is diagnosed without payload secrets.
- Metrics batch contains an unknown metric name: the system either sends only allowlisted metrics or logs validation failure before sending.
- Dashboard panels show zero/empty state, not broken charts.
- Rate denominator equals zero: send safe `0` or omit rate with explicit count metric without NaN/Infinity.
- High-cardinality label risk: raw user/session/link/message identifiers must not be labels except bounded top-N cases explicitly allowed by `metrics-requirements.md`.
- Browser attempts direct metrics call: no endpoint/config/script should make this possible.
- Grafana credentials missing from runsettings: UI test reports configuration blocker.
- Grafana URL is not available from test environment: UI test reports integration blocker and does not mark feature complete.
- Dashboard provisioning succeeds but panel titles/types drift: UI test fails on required panel contract.

## Requirements * (required)*

### Functional requirements

- **FR-001**: The system MUST implement a backend-only metrics pipeline for `Portal` and `ChatWebApp`; browser clients should not send metrics directly and should not see `Metrics__EndpointUrl`.
- **FR-002**: `Metrics__EndpointUrl` MUST be read from ZZXPH1ZZ/environment configuration; API key for metrics endpoint MUST NOT be required.
- **FR-003**: Metrics payload MUST comply with `metrics-requirements.md`: top-level `service`, array `metrics`, metric `name`, numeric `value`, safe `labels`, and required `labels.collection_mode`Z with ZZZXPH7Z or ZZZZXPH8Z.
- **FR-004**: The system MUST support batch sending multiple metrics to one HTTP POST request.
- **FR-005**: The system MUST send metrics from `service=portal` to Portal-owned metrics and `service=chatwebapp` for public chat runtime metrics.
- **FR-006**: The system MUST limit metric names and labels allowlist/controlled mapping to avoid sending raw dynamic fields as metric names or high-cardinality labels.
- **FR-007**: The system MUST collect MVP core metrics from `metrics-requirements.md` at least for registrations/onboarding, templates/links, chat sessions funnel,completion/abandonment, support, quotas, billing, delivery/webhooks, exports/security and data quality, sharing event-based metrics and periodicsnapshot aggregates.
- **FR-008**: In the absence of data for the period, the system MUST send correct ZZXPH0Z values or omit unsupported metric according to documented rule, not NaN/Infinity.
- **FR-009**: Metrics send failure MUST NOT block the main user flow Portal/ChatWebApp.
- **FR-010**: Grafana dashboard MUST contain panels grouped by business workflow and use visualization types recommended in `metrics-requirements.md`.
- **FR-011**: The Grafana dashboard setup MUST be verifiable automatically through `Portal.UiTests` Playwright integration tests; this is not a change to Portal UI.
- **FR-012**: `Portal.UiTests` for FB-018 MUST use `UiBrowserLauncher` and runsettings for Grafana login credentials; credential values must not be hardcoded in test or code emitted in logs/artifacts.
- **FR-013**: Grafana test target MUST use `http://192.168.0.77:3000` as default dashboard URL unless overridden by a safe test configuration parameter.
- **FR-014**: Feature documentation and implementation MUST keep `metrics-requirements.md` as the contract source for metric list, names, labels, browser boundary and Grafana panel recommendations.

### Implementation phases

- **PHASE-001: Contract and Configuration** - fix `Metrics__EndpointUrl` and optional `Metrics__SnapshotIntervalSeconds` in env examples/runtime configuration,implement safe metrics payload DTO/client, require `collection_mode`, disable direct browser exposure and add backend tests forPayload shape and PII-safe labels.
- **PHASE-002: Core business metrics** - add Portal and ChatWebApp metric producers for MVP core metrics: periodic snapshot producers for aggregate state and event producers for runtime transitions, covering onboarding, templates/links, chat sessions/completion, support, quotas, billing, delivery/webhooks, exports/security and data quality.
- **PHASE-003: Grafana dashboard setup** - create/provision Grafana dashboard "FB-018 Business Metrics" with workflow groups and recommended panel types from `metrics-requirements.md`.
- **PHASE-004: Playwright verification** - add `Portal.UiTests/FB-018-business-metrics-grafana.cs` as an external Grafana integration check that signs into Grafana at `http://192.168.0.77:3000`, verifies dashboard presence, required panel groups/titles/types and avoids credential leakage in artifacts.
- **PHASE-005: End-to-end smoke** - run representative Portal/ChatWebApp actions, verify metrics reach endpoint or fake endpoint in tests, then verify Grafana dashboard renders non-empty/zero-state panels.

### Authorization and security

- **AUTH-001**: Public browsers, anonymous ChatWebApp clients and ordinary Portal pages do not get access to metrics endpoint URL or Grafana credentials.
- **AUTH-002**: No new Portal user roles or Identity permissions are introduced for business users; Grafana access is external to Portal and verified only by UI tests.
- **AUTH-003**: Grafana credentials used by tests must come from `Portal.UiTests/portal-ui.local.runsettings` or environment variables and must not be committed in code beyond existing local runsettings practice.
- **AUTH-004**: Metrics payload must not contain PII/secrets: email, phone, user message text, transcript body, raw collected JSON, full `current_page`, cookies, tokens, API keys, Stripe payload/card data, file names/content or payment identifiers.
- **AUTH-005**: Metrics endpoint calls should be server-to-server only within the internal network; CORS/browser-facing behavior must not be enabled for this integration.

### Data and models

- **Substances**: `MetricBatch` (`service`, `metrics`), `MetricValue` (`name`, `value`, `labels`), `BusinessMetricSnapshot` or equivalent runtime DTO for aggregate values, Grafana dashboard contract (dashboard title, panel group, panel title/type).
- **Changes to ApplicationDbContext/EF Core models**: preferably not; metrics computed from existing runtime events/data and existingMS SQL entities. If planning reveals the need for persistent metric snapshots, it requires a separate schema.decision before implementation.
- **Source of business data**: the existing common MS SQL database via EF Core and existing services for users, templates,links, sessions, messages, quotas, billing, delivery/webhooks and exports; runtime counters may complement DB aggregates.
- **Business settings/tariffs/limits**: No new business-managed settings in MS SQL; metrics endpoint is bootstrap/runtime integration configuration.
- **File configuration**: `Metrics__EndpointUrl` and optional `Metrics__SnapshotIntervalSeconds` in `.env`/environment examples for Portal and ChatWebApp; optional UI-test configuration `GRAFANA_BASE_URL` may default to `http://192.168.0.77:3000`; `GRAFANA_LOGIN` and `GRAFANA_PASSWORD` are read from `Portal.UiTests/portal-ui.local.runsettings`/environment without documenting values.

### Database and Database Project

- **Affected Database Project Objects**: Not in the preferred MVP implementation.
- **Expected schema diff**: Nope.
- **Transfer/backfill/cleanup of data**: No need.
- **Risks of deleting/changing existing data**: No, feature read-only about business data.
- **Remote target database for sync**: Not applicable in the absence of schema diff.
- **Checking plan after schema sync**: If scheduling adds schema changes, must create explicit additive Database project diff and schema compare/sync plan before implementation.

## Observations and errors

- **Logated events**: metrics configuration loaded/disabled, metric batch prepared, metric batch sent, metric batch failed, invalid metric dropped, label sanitization applied, Grafana dashboard verification started/completed/failed; logs may include metric names/counts/status categories/correlation id but not payload values that can reveal PII or secrets.
- **Runtime service debug panel**: not used as a mandatory part of FB-018; Debug Panel does not replace Grafana or metrics pipeline.
- **User errors**: Normal users of Portal/ChatWebApp do not see new errors. Metrics failures are operational diagnostics only and must not interrupt business flows.
- **Developer/operational errors**: missing `Metrics__EndpointUrl`, invalid URL, endpoint timeout/non-2xx, malformed response, dropped high-cardinality labels, Grafana login/dashboard verification failures are logged with sanitized categories and remediation hints.

## Success criteria * (required)*

### Measurable results

- **SC-001**: 100% verified metric payloads follow `metrics-requirements.md` contract and include source service, stable metric names, numeric values and safe labels.
- **SC-002**: 100% covered PII/secrets examples are rejected, omitted or sanitized before metrics leave Portal/ChatWebApp backend boundaries.
- **SC-003**: In covered endpoint outage scenarios, original Portal/ChatWebApp business actions still complete without user-visible metrics errors.
- **SC-004**: At least one representative metric from each required business group in `metrics-requirements.md` is available for Grafana visualization.
- **SC-005**: Grafana dashboard "FB-018 Business Metrics" is reachable at the configured Grafana URL and contains the required business workflow groups.
- **SC-006**: Automated dashboard verification confirms required Grafana groups/panels without writing Grafana credential values to output or artifacts.
- **SC-007**: Covered browser-facing Portal/ChatWebApp pages do not expose `Metrics__EndpointUrl` or direct metrics endpoint calls.

## Verification plan

- **Minimum local inspection**: `dotnet build Portal.sln`; if `Database.sqlproj` cannot build due local SSDT tooling, run `dotnet build Portal/Portal.csproj --no-restore` and `dotnet build ChatWebApp/ChatWebApp.csproj --no-restore`, then document SSDT blocker.
- **Backend checks**: add/update `Portal.Tests` coverage for metrics payload contract, disabled/missing endpoint, send success/failure, PII-safe labels, zero denominator rates, metric name allowlist, Portal metric producers and ChatWebApp metric producers where appropriate.
- **UI checks**: User Portal/ChatWebApp UI does not change. Add `Portal.UiTests/FB-018-business-metrics-grafana.cs` as Playwright integration checkGrafana: use `UiBrowserLauncher`; open Grafana `http://192.168.0.77:3000` or configured override; log in via ZZXPH3ZZ/ZZXPH4ZZ from runsettings/environment;check dashboard title, required business groups, representative panel names/types and no credential leakage in testdiagnostics. Also check that Portal/ChatWebApp pages do not disclose `Metrics__EndpointUrl` in DOM/scripts/network requests.
- **Pre-fix UI Verification for Bugfix**: It doesn't apply.
- **Post-fix UI Verification for Bugfix**: It doesn't apply.
- **Git branch/commit for bugfix**: It doesn't apply.
- **Launching UI tests**: verify `GET http://localhost:64921/Chats`; if Portal is not running and Portal checks are required, start compose with `docker compose -f Util/docker-compose.yml up --build -d`; run `dotnet test Portal.UiTests/Portal.UiTests.csproj --settings Portal.UiTests/portal-ui.local.runsettings --filter FullyQualifiedName~FB_018_business_metrics_grafana`; stop compose if started only for tests. Grafana must be reachable from the test machine at `http://192.168.0.77:3000`.
- **Testing `.env.example`**: verify root guidance, `Portal/.env.example`, `ChatWebApp/.env.example`, and compose env examples include `Metrics__EndpointUrl` with safe placeholder/internal URL and no API key.
- **Database checks**: confirm no `Database/` changes and no `ApplicationDbContext` schema changes for preferred MVP implementation; if schema changes appear during planning, create schema compare/sync plan before implementation.
- **Feature Backlog closeout**: after successful implementation and verification update only `FB-018` in `docs/Feature-Backlog.md` from `[ ]` to `[x]`; if Grafana access or metrics endpoint remains blocked, keep item open and report blocker.

## Assumptions

- `metrics-requirements.md` is the source of truth for metric inventory, payload shape, browser boundary, labels and recommended Grafana views.
- Metrics endpoint and application components are inside the internal network, so no API key is required for the metrics POST integration.
- Grafana is reachable from the UI-test environment at `http://192.168.0.77:3000`.
- `GRAFANA_LOGIN` and `GRAFANA_PASSWORD` exist in `Portal.UiTests/portal-ui.local.runsettings` or equivalent test environment variables; their values are not documented in specs or test output.
- Initial implementation can compute metrics from existing data and runtime events without new Database schema.
