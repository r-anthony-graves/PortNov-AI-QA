# Quickstart: FB-018 Business Metrics for Grafana

## 1. Configure Metrics Endpoint

Set the internal metrics endpoint in runtime environment or `.env` files used by `Portal` and `ChatWebApp`:

```env
Metrics__EndpointUrl=http://metrics-gateway.internal/metrics
Metrics__SnapshotIntervalSeconds=30
```

No API key is required. Do not expose this value to browser clients.

## 2. Build

```powershell
dotnet build Portal.sln
```

If local SSDT tooling blocks `Database.sqlproj`, run project-level builds and record the SSDT blocker:

```powershell
dotnet build Portal/Portal.csproj --no-restore
dotnet build ChatWebApp/ChatWebApp.csproj --no-restore
```

## 3. Backend Tests

```powershell
dotnet test Portal.Tests/Portal.Tests.csproj --filter FB018
```

Expected coverage:

- metrics payload JSON shape;
- `Metrics__EndpointUrl` missing/invalid/valid behavior;
- batch POST success, timeout, non-2xx and network failure;
- metric name/label allowlist;
- PII/secrets sanitization;
- required `collection_mode` label with `event` or `snapshot_periodic`;
- split event-based and periodic snapshot producers without double counting;
- zero denominator rate handling;
- Portal and ChatWebApp producer coverage for all MVP metric groups.

## 4. Browser Boundary Check

Run representative Portal/ChatWebApp browser checks through `Portal.UiTests` after the apps are reachable. The check must confirm that public pages do not expose `Metrics__EndpointUrl` or call the internal metrics endpoint from browser code.

Standard readiness:

```powershell
Invoke-WebRequest http://localhost:64921/Chats -UseBasicParsing
```

If Portal is not running and UI checks are required:

```powershell
docker compose -f Util/docker-compose.yml up --build -d
```

After tests, stop compose only if it was started for this check:

```powershell
docker compose -f Util/docker-compose.yml down
```

## 5. Grafana Dashboard Verification

Grafana default URL:

```text
http://192.168.0.77:3000
```

`Portal.UiTests/portal-ui.local.runsettings` or the process environment may provide the non-secret URL override and must provide credentials:

```text
GRAFANA_BASE_URL=http://192.168.0.77:3000
GRAFANA_LOGIN
GRAFANA_PASSWORD
```

`GRAFANA_BASE_URL` is non-secret and optional because the default is `http://192.168.0.77:3000`. Do not print or document credential values.

Run the external Grafana integration test:

```powershell
dotnet test Portal.UiTests/Portal.UiTests.csproj --settings Portal.UiTests/portal-ui.local.runsettings --filter FullyQualifiedName~FB_018_business_metrics_grafana
```

The test should verify:

- dashboard `FB-018 Business Metrics` is imported from `Util/grafana/fb-018-business-metrics-dashboard.json`;
- required business workflow groups are visible in Grafana browser flow;
- representative panel titles/types match [contracts/grafana-dashboard-contract.md](./contracts/grafana-dashboard-contract.md) through the imported Grafana dashboard API contract and browser smoke;
- missing credentials or unavailable Grafana fail with a safe integration blocker message.

## 6. Dashboard Artifact Check

If implementation adds a dashboard JSON/provisioning artifact, verify it exists and contains no credentials:

```text
Util/grafana/fb-018-business-metrics-dashboard.json
```

The artifact should reflect panel recommendations from [metrics-requirements.md](../../metrics-requirements.md).

Dashboard groups in the final artifact:

- Acquisition / Onboarding
- Chat Funnel
- AI / Structured Data Quality
- Support
- Quotas / Billing
- Delivery / Webhooks
- Export / Security / Data Quality

## 7. Local Fake Metrics Endpoint

For a server-to-server smoke without sending anything to the real internal endpoint:

```powershell
pwsh Util/metrics/fb-018-fake-metrics-endpoint.ps1 -Port 13389
```

Then configure:

```env
Metrics__EndpointUrl=http://localhost:13389/metrics
Metrics__SnapshotIntervalSeconds=30
```

Captured JSON lines are written to `%TEMP%\fb-018-metrics-payloads.jsonl` by default. The helper does not require or accept an API key.

## 8. Phase Gates

PHASE-001 contract/config:

```powershell
dotnet test Portal.Tests/Portal.Tests.csproj --filter "FB018&FullyQualifiedName~MetricsPayloadContract"
dotnet test Portal.Tests/Portal.Tests.csproj --filter "FB018&FullyQualifiedName~MetricsConfiguration"
```

PHASE-002 backend metrics pipeline:

```powershell
dotnet test Portal.Tests/Portal.Tests.csproj --filter FB018
```

PHASE-003 Grafana artifact:

```powershell
dotnet test Portal.Tests/Portal.Tests.csproj --filter "FB018&FullyQualifiedName~Grafana"
```

PHASE-004 external Grafana/browser-boundary verification:

```powershell
dotnet test Portal.UiTests/Portal.UiTests.csproj --settings Portal.UiTests/portal-ui.local.runsettings --filter FullyQualifiedName~FB_018_business_metrics_grafana
```

PHASE-005 end-to-end smoke:

```powershell
dotnet test Portal.Tests/Portal.Tests.csproj --filter "FB018&FullyQualifiedName~EndToEnd"
```

## 9. Database Check

Preferred FB-018 implementation has no Database schema changes.

Verify:

- no new/changed `Database/dbo/*` SQL objects;
- no `ApplicationDbContext` schema changes unless separately justified;
- no EF migrations;
- no raw metric payload storage in SQL.

If schema changes become necessary, stop and add a separate Database project/schema compare plan before implementation proceeds.

## 10. Verification Log

Final implementation verification:

- `dotnet test Portal.Tests/Portal.Tests.csproj --filter FB018` - passed, 24/24.
- `dotnet build Portal/Portal.csproj --no-restore` - passed; existing nullable warnings only.
- `dotnet build ChatWebApp/ChatWebApp.csproj --no-restore` - passed.
- `dotnet build Portal.UiTests/Portal.UiTests.csproj --no-restore` - passed.
- `dotnet build Portal.sln` - blocked only by existing local SSDT target absence for `Database.sqlproj`; .NET projects built before the SSDT error.
- `Invoke-WebRequest http://localhost:64921/Chats -UseBasicParsing` - initially refused; compose stack was started for UI verification and `/Chats` returned 200.
- `dotnet test Portal.UiTests/Portal.UiTests.csproj --settings Portal.UiTests/portal-ui.local.runsettings --filter FullyQualifiedName~FB_018_business_metrics_grafana` - passed, 2/2; dashboard artifact imported to Grafana and browser-boundary check passed.
- `docker compose -f Util/docker-compose.yml down` - completed after UI verification.
- Static checks found no Portal/ChatWebApp browser exposure of `Metrics__EndpointUrl`, no Database/ApplicationDbContext/Migrations changes, and no feature-specific direct Playwright browser launches outside `UiBrowserLauncher`.

## 11. Feature Backlog Closeout

After successful implementation and verification, update only `FB-018` in `docs/Feature-Backlog.md` from `[ ]` to `[x]` before final commit.

If metrics endpoint access, Grafana access or dashboard setup cannot be verified, keep `FB-018` open and document the blocker.
