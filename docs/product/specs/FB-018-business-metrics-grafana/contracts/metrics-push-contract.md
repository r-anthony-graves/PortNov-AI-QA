# Contract: Metrics Push

## Endpoint

`Portal` and `ChatWebApp` send metrics with HTTP `POST` to the internal URL configured by:

```env
Metrics__EndpointUrl=http://metrics-gateway.internal/metrics
```

No API key is required for FB-018. The endpoint is server-to-server inside the internal network and must not be exposed to public browsers.

## Request Body

```json
{
  "service": "portal",
  "metrics": [
    {
      "name": "chat_completion_rate",
      "value": 0.72,
      "labels": {
        "host": "portal-01",
        "environment": "production",
        "period": "last30",
        "collection_mode": "snapshot_periodic"
      }
    }
  ]
}
```

## Fields

- `service`: required string; allowed values are `portal` and `chatwebapp`.
- `metrics`: required array; one request may send multiple metrics.
- `metrics[].name`: required stable `snake_case` name from `metrics-requirements.md`.
- `metrics[].value`: required finite numeric value.
- `metrics[].labels`: required object with allowlisted, low-cardinality labels only.
- `metrics[].labels.collection_mode`: required label with value `event` or `snapshot_periodic`.

## Allowed Labels

Allowed label keys are controlled by implementation definitions. Initial label set:

- `environment`
- `host`
- `period`
- `plan`
- `source`
- `status`
- `outcome`
- `reason`
- `template_id` only for bounded top-N dashboards
- `quota_key`
- `provider`
- `transport`
- `format`
- `context_state`
- `collection_mode`

## Collection Modes

- `event`: metric was emitted from a discrete runtime transition, for example public link opened, chat session started, quota blocked, checkout outcome, delivery result or export requested.
- `snapshot_periodic`: metric was computed by a periodic aggregate snapshot over existing data, using `Metrics__SnapshotIntervalSeconds` with default `30`.

Event-based and periodic snapshot producers must not emit the same metric without an explicit `collection_mode` label. Dashboard queries should filter or group by `collection_mode` when both modes are useful for the same business workflow.

## Forbidden Payload Content

The payload and labels must not include:

- email, phone, password, token, API key, cookie or session token;
- message text, transcript body, raw prompts, raw structured JSON or full `current_page`;
- full URL with query string;
- Stripe payload, card data, payment identifiers or provider secrets;
- file names, file content, storage paths or customer-uploaded data;
- arbitrary user/session/link identifiers unless explicitly bounded as top-N safe labels.

## Send Semantics

- Missing/empty `Metrics__EndpointUrl`: sending is disabled; business flow continues.
- Invalid metric name/label/value: invalid metric is dropped or sanitized before send; diagnostics are sanitized.
- Endpoint timeout, network error or non-2xx: business flow continues; Serilog records safe status category and metric count.
- Empty batch after validation: no POST is made.
- Rates with zero denominator: emit safe `0` or omit rate with companion count metric; never emit `NaN`/`Infinity`.
- Metrics without `collection_mode` are invalid and must be dropped or rejected before sending.

## Browser Boundary

Browser clients must not:

- read or receive `Metrics__EndpointUrl`;
- call the internal metrics endpoint directly;
- include Grafana credentials in DOM/scripts/network calls;
- send direct telemetry to the internal metrics endpoint.

If future frontend-only UX telemetry is needed, the browser may send it only to a first-party `Portal` or `ChatWebApp` endpoint. Backend must validate, sanitize, aggregate and forward only PII-safe metrics.

## Representative Metric Names

Implementation must keep `metrics-requirements.md` as source of truth. MVP should include at least one representative metric from each group:

- `user_registrations_total`, `user_activation_rate`
- `chat_templates_total`, `chat_links_total`, `chat_link_opens_total`
- `chat_sessions_started_total`, `chat_sessions_completed_total`, `chat_completion_rate`, `chat_abandonment_rate`
- `ai_structured_extraction_success_rate`, `structured_missing_fields_total`, `ai_retry_rate`
- `support_messages_total`, `support_bot_success_rate`, `support_current_page_context_total`
- `quota_usage_percent`, `quota_blocked_actions_total`, `usage_limit_alerts_total`
- `billing_users_by_plan`, `billing_upgrade_total`, `checkout_funnel_total`, `payment_success_rate`
- `delivery_provider_accepted_total`, `webhook_delivery_success_rate`
- `dialog_exports_total`, `forbidden_access_attempts_total`, `analytics_data_quality_exclusions_total`
