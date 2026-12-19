# Contract: Grafana Dashboard

## Dashboard Target

- Default Grafana URL: `http://192.168.0.77:3000`
- Override variable: `GRAFANA_BASE_URL`
- Dashboard title: `FB-018 Business Metrics`
- Credentials: read only from `Portal.UiTests/portal-ui.local.runsettings` or environment variables named `GRAFANA_LOGIN` and `GRAFANA_PASSWORD`; values must never be documented, hardcoded or written to logs/artifacts.

## Dashboard Groups

The dashboard must present panels grouped by business workflow:

- Acquisition / Onboarding
- Chat Funnel
- AI / Structured Data Quality
- Support
- Quotas / Billing
- Delivery / Webhooks
- Export / Security / Data Quality

Equivalent Russian names are acceptable if Playwright tests use the same expected contract and the meaning is clear.

## Required Panel Coverage

Each group must contain at least one representative metric from `metrics-requirements.md`.

| Group | Required business coverage | Recommended Grafana panels |
|---|---|---|
| Acquisition / Onboarding | registrations, email confirmation, activation, active users | `Stat`, `Time series`, `Bar chart`, `Bar gauge` |
| Chat Funnel | link opens, started/completed sessions, completion/abandonment, drop-off, duration | `Stat`, `Time series`, ordered `Bar chart`, `Table`, `Histogram` if bucketed |
| AI / Structured Data Quality | extraction success, missing fields, validation failures, AI retry rate | `Stat`, `Time series`, `Bar chart`, `Table` |
| Support | support messages, bot success proxy, current page context state | `Stat`, `Time series`, `Bar chart` or stacked chart |
| Quotas / Billing | quota usage, blocked actions, alerts, users by plan, upgrade/downgrade, checkout/payment | `Gauge`, `Bar gauge`, `Stat`, `Time series`, ordered `Bar chart` |
| Delivery / Webhooks | email/SMS delivery, time to first response, webhook success/retry/failure | `Stat`, `Time series`, `Bar chart`, `Table` |
| Export / Security / Data Quality | export usage, forbidden access attempts, analytics exclusions | `Time series`, `Bar chart`, `Table` |

## Dashboard Artifact

Implementation should add a reproducible dashboard artifact, for example:

```text
Util/grafana/fb-018-business-metrics-dashboard.json
```

The artifact must not include credentials. It may include dashboard title, panel layout, panel titles, datasource references and metric queries appropriate for the internal Grafana/metrics backend.

## Playwright Verification

Feature-specific test file:

```text
Portal.UiTests/FB-018-business-metrics-grafana.cs
```

Verification requirements:

- use `Portal.UiTests/UiBrowserLauncher.cs`;
- resolve Grafana URL from `GRAFANA_BASE_URL` with default `http://192.168.0.77:3000`;
- login with `GRAFANA_LOGIN` and `GRAFANA_PASSWORD` from runsettings/environment;
- navigate to or search for `FB-018 Business Metrics`;
- verify required dashboard groups and representative panel titles;
- verify no credential values are printed to stdout, assertion messages, screenshots, traces or generated artifacts;
- if Grafana is unavailable or credentials are missing, fail with a clear integration blocker message that names only the missing parameter or endpoint, not secret values.

## Browser Boundary Smoke

The same or a companion UI test may open representative Portal/ChatWebApp pages and verify that:

- `Metrics__EndpointUrl` is not present in DOM, scripts or obvious page text;
- public browser network traffic does not target the internal metrics endpoint;
- Grafana credentials are not exposed to Portal/ChatWebApp pages.
