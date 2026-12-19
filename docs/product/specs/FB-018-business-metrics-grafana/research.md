# Research: FB-018 Business Metrics for Grafana

## Decision: Metrics are only sent from the backend side

**Rationale**: `Portal` and `ChatWebApp` already see the right business events: registrations, creating templates / links, openingspublic links, start/end sessions, messages, completion/drop-off, structured extraction, quotas, billing, delivery/webhooks,exports and access checks. Direct sending from the browser would reveal `Metrics__EndpointUrl`, complicate the CORS/security boundary andIncreased PII risk.

**Alternatives considered**:
- Browser-to-metrics endpoint: rejected because endpoint is internal and must not be exposed to public clients.
- Browser-to-backend telemetry endpoint for UX-only events: deferred; allowed only as future backend-mediated layer with validation, sanitization and aggregation.

## Decision: `Metrics__EndpointUrl` is a bootstrap runtime configuration

**Rationale**: Metrics endpoint is an internal infrastructure integration, not a business-managed rule. It belongs in `.env`/environment configuration with safe placeholder examples. API key is not required because both components and endpoint are inside the internal network.

**Alternatives considered**:
- Store endpoint URL in MS SQL settings: rejected for MVP because this is startup/infrastructure configuration and should not be business-managed.
- Hardcode Grafana/metrics endpoint in code: rejected due configuration and environment portability rules.

## Decision: Use simple JSON batch POST contract

**Rationale**: `metrics-requirements.md` defines the required payload: `service`, `metrics[]`, `name`, numeric `value`, and safe `labels`. Batch POST reduces request overhead and keeps implementation small. `System.Text.Json` and `IHttpClientFactory` are already available in the solution.

**Alternatives considered**:
- Prometheus pull exporter: rejected because current requirement provides a push-style metrics endpoint.
- OpenTelemetry collector setup: rejected for FB-018 MVP because it adds infrastructure and semantic scope beyond the requested business metric payload.
- One HTTP request per metric: rejected because batching is explicitly required and avoids avoidable network overhead.

## Decision: Send failures degrade safely and never block business flows

**Rationale**: Metrics are observability output, not part of user-visible business transactions. Endpoint outage, timeout or non-2xx must produce sanitized Serilog diagnostics while the original Portal/ChatWebApp action continues.

**Alternatives considered**:
- Fail user action when metrics endpoint fails: rejected because it would couple product flows to observability infrastructure.
- Persist failed raw payloads in SQL for retry: rejected for MVP due PII/secrets risk and explicit out-of-scope storage of raw metric payloads.

## Decision: Metric names and labels are allowlisted

**Rationale**: Business metrics need stable names and bounded cardinality to remain useful in Grafana. The implementation should accept only controlled metric names and controlled label keys such as `environment`, `host`, `period`, `plan`, `source`, `status`, `outcome`, `reason`, `quota_key`, `provider`, `transport`, `format`, `context_state`, and bounded top-N identifiers where explicitly allowed.

**Alternatives considered**:
- Let producers send arbitrary label dictionaries: rejected due high-cardinality and PII risk.
- Sanitize only at dashboard/query layer: rejected because unsafe data must not leave backend boundaries.

## Decision: MVP producers use existing data and runtime events, no new schema

**Rationale**: Required metrics can be computed from current Identity/Portal/ChatWebApp data and existing service events. Database schema changes would add scope and require Database project/schema sync work without clear MVP need.

**Alternatives considered**:
- Add persisted metric snapshots: deferred; may be revisited if aggregate queries become too expensive or historical snapshots cannot be obtained from the metrics backend.
- Add audit/event tables for every business event: rejected for FB-018 because the feature is metrics export, not a new event store.

## Decision: Grafana dashboard is an external observability artifact, not Portal UI

**Rationale**: Owner explicitly corrected that FB-018 is not UI. Dashboard panels live in Grafana at `http://192.168.0.77:3000` and should follow panel recommendations from `metrics-requirements.md`. No Portal navigation, pages, forms, tables or UILib selection is involved.

**Alternatives considered**:
- Build a Portal analytics/dashboard page: rejected because the requested visualization target is Grafana and user stated this is not UI.
- Use `UILib/metrics.html` for dashboard design: rejected/not applicable because Grafana panel contract is outside Portal UI.

## Decision: Verify Grafana through `Portal.UiTests` as integration check

**Rationale**: The user specifically requested Grafana dashboard setup to be verified through the Playwright UI-test project. The test should login to external Grafana using `GRAFANA_LOGIN`/`GRAFANA_PASSWORD` from runsettings/environment, verify dashboard/group/panel contract, and avoid logging credential values.

**Alternatives considered**:
- Manual Grafana verification only: rejected because spec requires automated verification.
- Direct Grafana API test only: not enough for the requested Playwright project verification, though API/provisioning can support setup.
- Portal UI test semantics: rejected; this is an external dashboard integration test, not a Portal UI change.

## Decision: Grafana dashboard setup should be reproducible through a versioned dashboard JSON or equivalent contract

**Rationale**: A checked-in dashboard artifact under `Util/grafana/` or a documented provisioning script makes panel drift reviewable and gives the Playwright test a stable expected dashboard title/groups/panels. The artifact must not include Grafana credentials.

**Alternatives considered**:
- Hand-created dashboard only: rejected because it is hard to review and reproduce.
- Store Grafana credentials in dashboard JSON or code: rejected because secrets must stay in runsettings/environment.
