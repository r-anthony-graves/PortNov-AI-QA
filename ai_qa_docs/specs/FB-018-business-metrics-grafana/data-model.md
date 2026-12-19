# Data Model: FB-018 Business Metrics for Grafana

FB-018 does not add EF Core entities or Database project tables. The model below is a runtime/integration model for metric payloads, producers and Grafana verification.

## MetricsOptions

**Purpose**: runtime configuration for the internal metrics endpoint.

**Fields**:
- `EndpointUrl`: optional absolute URL from `Metrics__EndpointUrl`.
- `Enabled`: derived boolean; `true` only when `EndpointUrl` is present and valid.
- `Service`: fixed source service name, `portal` or `chatwebapp`.
- `Timeout`: short HTTP timeout for metrics POST.
- `MaxBatchSize`: bounded number of metric values per request.
- `SnapshotIntervalSeconds`: optional periodic snapshot interval; default is `30`.

**Validation**:
- Empty/missing `EndpointUrl` disables sending safely.
- Invalid URL disables sending or fails options validation with sanitized diagnostics, according to implementation choice.
- `SnapshotIntervalSeconds` must be positive when provided.
- No API key field is required or expected.

## MetricBatch

**Purpose**: JSON request body sent to the internal metrics endpoint.

**Fields**:
- `service`: `portal` or `chatwebapp`.
- `metrics`: non-empty list of `MetricValue`.

**Relationships**:
- Contains one or more `MetricValue` records.
- Serialized contract is defined in [contracts/metrics-push-contract.md](./contracts/metrics-push-contract.md).

**Validation**:
- `service` must be one of the allowed service names.
- Batch should omit invalid metrics rather than send malformed JSON.
- Batch must not contain PII/secrets in labels or values.

## MetricValue

**Purpose**: one named business metric value plus bounded labels.

**Fields**:
- `name`: stable `snake_case` metric name from `metrics-requirements.md`.
- `value`: finite numeric value.
- `labels`: dictionary of safe label keys/values, including required `collection_mode`.

**Validation**:
- `name` must be allowlisted.
- `value` must be finite; no `NaN`, `Infinity` or string values.
- `labels` keys must be allowlisted and values must be sanitized, bounded and non-secret.
- `labels.collection_mode` must be `event` or `snapshot_periodic`.

## MetricCollectionMode

**Purpose**: explicit marker for how a metric value was produced.

**Values**:
- `event`: emitted from a discrete runtime transition such as link opened, session started, quota blocked, payment outcome or export requested.
- `snapshot_periodic`: emitted from periodic aggregate calculation over existing data, such as users by plan, active links, completion rate or data quality exclusions.

**Validation**:
- Every emitted metric must include one of these values as `labels.collection_mode`.
- A metric definition must declare the supported mode to avoid double counting between event and snapshot producers.

## BusinessMetricDefinition

**Purpose**: central allowlist and metadata for metric names and allowed labels.

**Fields**:
- `Name`: metric name, for example `chat_completion_rate`.
- `Group`: business workflow group, for example `Chat Funnel`.
- `AllowedLabels`: bounded label keys.
- `ValueKind`: `count`, `rate`, `duration`, `percent`, `top_n` or equivalent.
- `CollectionMode`: `event` or `snapshot_periodic`.
- `GrafanaPanelRecommendation`: expected panel family from `metrics-requirements.md`.

**Validation**:
- Producers can only emit definitions registered here.
- Producers must emit a value using the definition's `CollectionMode`.
- Top-N metrics must have explicit cardinality limit.

## MetricLabelSet

**Purpose**: controlled labels shared by producers.

**Allowed label examples**:
- `environment`
- `host`
- `period`
- `plan`
- `source`
- `status`
- `outcome`
- `reason`
- `quota_key`
- `provider`
- `transport`
- `format`
- `context_state`
- `collection_mode`
- bounded `template_id` only for top-N/business dashboards

**Forbidden values**:
- email, phone, user message text, transcript body, full URL/query string, full `current_page`, file name/content/path, cookies, tokens, API keys, payment identifiers, Stripe payload/card data.

## BusinessMetricSnapshot

**Purpose**: producer output before serialization.

**Fields**:
- `Period`: bounded period key such as `today`, `last7`, `last30`.
- `GeneratedAtUtc`: UTC timestamp used for diagnostics, not necessarily sent as label.
- `CollectionMode`: `event` or `snapshot_periodic`.
- `Metrics`: list of `MetricValue`.
- `Source`: producer name/category.

**Relationships**:
- Produced by `Portal` or `ChatWebApp` metric producers.
- Consumed by `MetricsDispatcher`.

**Validation**:
- Empty snapshot is allowed and results in no POST.
- Rates with zero denominator should emit safe `0` or be omitted with a companion count metric.

## MetricsSendResult

**Purpose**: internal result of a send attempt for logging/tests.

**Fields**:
- `Status`: `Disabled`, `Sent`, `NoMetrics`, `InvalidMetricsDropped`, `EndpointUnavailable`, `Timeout`, `NonSuccessStatus`, `SerializationFailed`.
- `MetricCount`: count attempted or sent.
- `DroppedCount`: count dropped by validation.
- `HttpStatusCategory`: safe status family such as `2xx`, `4xx`, `5xx` or `network`.

**Validation**:
- Result must not include endpoint secrets, credential values or full payload body.

## GrafanaDashboardContract

**Purpose**: stable expectation for dashboard setup and Playwright verification.

**Fields**:
- `DashboardTitle`: `FB-018 Business Metrics`.
- `GrafanaBaseUrl`: default `http://192.168.0.77:3000`, overridable by test configuration.
- `RequiredGroups`: acquisition/onboarding, chat funnel, AI/data quality, support, quotas/billing, delivery/webhooks, export/security/data quality.
- `RequiredPanels`: title, business metric, expected panel family.

**Validation**:
- Credentials are never stored in this model; tests read `GRAFANA_LOGIN` and `GRAFANA_PASSWORD` from runsettings/environment.
- Playwright diagnostics may include dashboard/panel names but not credential values.
