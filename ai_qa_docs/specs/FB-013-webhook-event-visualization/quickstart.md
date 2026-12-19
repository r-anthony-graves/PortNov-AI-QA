# Quickstart: FB-013 Webhooks on Chat Template Events

## Prerequisites

- Work on branch `FB-013-webhook-event-visualization`.
- Confirm active feature pointer:

```powershell
Get-Content .specify/feature.json
```

Expected feature directory: `specs/FB-013-webhook-event-visualization`.

## Build

```powershell
dotnet build Portal.sln
```

If `dotnet build Portal.sln` is blocked by `Database.sqlproj` SSDT targets outside Visual Studio/MSBuild SSDT, run project-level builds and document the blocker:

```powershell
dotnet build Portal/Portal.csproj
dotnet build ChatWebApp/ChatWebApp.csproj
dotnet build Portal.Tests/Portal.Tests.csproj
dotnet build Portal.UiTests/Portal.UiTests.csproj
```

## Backend Tests

```powershell
dotnet test Portal.Tests/Portal.Tests.csproj --filter FB013
```

Expected coverage:

- `Webhook = 2` channel and conditional setting validation;
- `EventWebhooks` capability Free/Basic/Gold baseline;
- endpoint owner authorization and duplicate validation;
- HTTPS/SSRF URL guard, including unsafe redirect rejection;
- protected HMAC secret and custom header storage/masking/replacement;
- HMAC signature generation fixture;
- JSON body placeholder validation/rendering;
- delivery attempt persistence for all six shared events;
- duplicate webhook delivery guard;
- retry policy defaults (3 retries after initial send; 60/300/900 seconds), unsafe redirect rejection and retry exhaustion;
- test send attempt marking;
- schema checks for Database project objects.

## UI Tests

Feature-specific test file:

```text
Portal.UiTests/FB-013-webhook-event-visualization.cs
```

Readiness check:

```powershell
try {
    Invoke-WebRequest -Uri http://localhost:64921/Chats -UseBasicParsing -TimeoutSec 10
} catch {
    docker compose -f Util/docker-compose.yml up --build -d
}
```

Run:

```powershell
dotnet test Portal.UiTests/Portal.UiTests.csproj --settings Portal.UiTests/portal-ui.local.runsettings --filter FB013
```

If compose was started only for this test run:

```powershell
docker compose -f Util/docker-compose.yml down
```

All Playwright tests must use `Portal.UiTests/UiBrowserLauncher.cs`.

## Database Checks

Expected Database project changes:

- `ChatTemplateEventNotificationSettings`: allow `Webhook = 2` and conditional subject/body checks.
- `EventNotificationDeliveryAttempts`: endpoint FK, nullable recipient for webhook, retry/test fields, channel 2 constraints and filtered duplicate guards.
- `EventWebhookEndpoints`.
- `EventWebhookEndpointHeaders`.
- `SeedSettings.sql` entries for:
  - `EventWebhooks`: Free disabled, Basic enabled, Gold enabled;
  - `WebhookEvents.MaxEndpointsPerTemplate`;
  - `WebhookEvents.MaxCustomHeadersPerEndpoint`;
  - `WebhookEvents.MaxPayloadBytes`;
  - `WebhookEvents.MaxRetryAttempts = 3`;
  - `WebhookEvents.RetryDelaySeconds = 60,300,900`.

Suggested checks:

```powershell
rg -n "EventWebhooks|EventWebhookEndpoints|EventWebhookEndpointHeaders|Webhook = 2|WebhookEvents" Database Portal Portal.Tests
dotnet test Portal.Tests/Portal.Tests.csproj --filter "FB013&Schema"
```

Schema sync:

1. Review schema compare diff against development/test MS SQL target.
2. Confirm no destructive changes to existing FB-012 email rows.
3. Confirm existing `EventNotificationDeliveryAttempts` email history remains valid after nullable/conditional recipient changes.
4. Apply sync through the agreed Database project workflow.
5. Smoke check insert/select/update for endpoint, protected header, webhook setting, webhook delivery attempt and retry metadata.

## Env Example Check

No new required `.env.example` variables are planned. Endpoint URLs, HMAC secrets and static custom headers are user-managed DB data.

If implementation introduces outbound webhook egress/proxy/bootstrap configuration, update:

- `Portal/.env.example`
- `Util/.env.portal.example`

Do not put real secrets in tracked files.

## Manual Smoke

1. Open `Chats`.
2. Open `Chats/Create` and verify the `Webhooks` tab is visible but disabled/read-only.
3. Open a saved chat template.
4. Open `Webhooks`.
5. Add an endpoint with HTTPS URL, HMAC secret and one custom header.
6. Confirm raw secret/header values are not redisplayed after save and can be replaced without revealing old values.
7. Enable all six events with valid JSON body templates.
8. Trigger test send and verify a test attempt appears.
9. Trigger each shared runtime event against a controlled receiver.
10. Verify JSON POST, HMAC signature, custom header and delivery attempt status.
11. Simulate timeout/5xx and unsafe redirect and verify retry-pending/final-failed/rejected visualization.

## Implementation Verification Notes

Fill during implementation:

- Build: `dotnet build Portal.sln` attempted; .NET projects compiled, but solution build is blocked by `Database/Database.sqlproj` SSDT target `Microsoft.Data.Tools.Schema.SqlTasks.targets` missing under dotnet CLI. `dotnet build Portal/Portal.csproj` and `dotnet build Portal.UiTests/Portal.UiTests.csproj` passed.
- Backend tests: `dotnet test Portal.Tests/Portal.Tests.csproj --filter FB013` passed (16 tests).
- UI tests: Portal was unavailable initially; compose stack was started with `docker compose -f Util/docker-compose.yml up --build -d`, `/Chats` returned 200, `dotnet test Portal.UiTests/Portal.UiTests.csproj --settings Portal.UiTests/portal-ui.local.runsettings --filter FB013` passed (1 test), then compose stack was stopped with `docker compose -f Util/docker-compose.yml down`.
- Database/schema checks: `rg -n "EventWebhooks|EventWebhookEndpoints|EventWebhookEndpointHeaders|Webhook = 2|WebhookEvents" Database Portal Portal.Tests` confirms Database project includes, seed settings, EF models and tests. Controlled schema compare/sync to a development/test SQL target remains an operator step because `Database.sqlproj` requires SSDT tooling.
- `.env.example` check: no new required environment variables were introduced; endpoint URLs, HMAC secrets and static custom headers are user-managed DB data.
