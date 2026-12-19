# Quickstart: FB-012 Email notifications for chat template events

## Prerequisites

- Work on branch `FB-012-email-event-notifications`.
- Confirm active feature pointer:

```powershell
Get-Content .specify/feature.json
```

Expected feature directory: `specs/FB-012-email-event-notifications`.

## Build

```powershell
dotnet build Portal.sln
```

## Backend Tests

```powershell
dotnet test Portal.Tests/Portal.Tests.csproj --filter FB012
```

Expected coverage:

- event catalog seed/schema;
- `EventEmailNotifications` capability Free/Basic/Gold baseline;
- `ChatEvents.AbandonedTimeoutHours = 1` runtime setting;
- owner authorization;
- placeholder validation and dynamic `{{data.fieldName}}`;
- email template sanitization;
- confirmation code lifecycle;
- recipient status rules;
- trigger handling for all six events;
- duplicate delivery guard;
- provider/local-test success/failure.

## UI Tests

Feature-specific test file:

```text
Portal.UiTests/FB-012-email-event-notifications.cs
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
dotnet test Portal.UiTests/Portal.UiTests.csproj --settings Portal.UiTests/portal-ui.local.runsettings --filter FB012
```

If compose was started only for this test run:

```powershell
docker compose -f Util/docker-compose.yml down
```

All Playwright tests must use `Portal.UiTests/UiBrowserLauncher.cs`.

## Database Checks

Expected Database project changes:

- `NotificationEventTypes`
- `ChatTemplateEventNotificationSettings`
- `EventNotificationRecipients`
- `EventNotificationConfirmationCodes`
- `EventNotificationDeliveryAttempts`
- `SeedSettings.sql` entries for:
  - six event catalog rows;
  - `EventEmailNotifications`: Free disabled, Basic enabled, Gold enabled;
  - `RuntimeSettings` row `ScopeKey = ChatEvents`, `SettingKey = AbandonedTimeoutHours`, `Value = 1`.

Suggested checks:

```powershell
rg -n "NotificationEventTypes|EventEmailNotifications|AbandonedTimeoutHours" Database
dotnet test Portal.Tests/Portal.Tests.csproj --filter "FB012&Schema"
```

Schema sync:

1. Review schema compare diff against development/test MS SQL target.
2. Confirm no destructive changes to existing chat/session/link tables.
3. Apply sync through the agreed Database project workflow.
4. Smoke check insert/select for setting, pending recipient, confirmed recipient and delivery attempt.

Feature-specific UI tests include an idempotent local schema helper for the five FB-012 tables, matching the existing Portal.UiTests pattern for feature-local dev databases. This makes the local Playwright suite runnable before a shared target DB is schema-synced; shared development/test/prod databases still require Database project schema compare/sync before manual verification.

## Env Example Check

FB-012 should reuse existing email delivery configuration from FB-014. No new `.env.example` variables are required unless implementation introduces a separate event email provider configuration.

If new variables are introduced, update:

- `Portal/.env.example`
- `Util/.env.portal.example`

Do not put real secrets in tracked files.

## Manual Smoke

1. Open `Chats`.
2. Create or open a saved chat template.
3. Open `Events`.
4. Confirm all six events are listed.
5. Add recipient email and verify pending status.
6. Use local/test email adapter to capture one-time code.
7. Confirm recipient.
8. Enable at least `Chat Started` and `Chat Completed`.
9. Trigger a test session event.
10. Verify delivery attempts are created only for confirmed recipients.

## Implementation Verification Notes

- `dotnet build Portal/Portal.csproj` passed.
- `dotnet build ChatWebApp/ChatWebApp.csproj` passed.
- `dotnet build Portal.Tests/Portal.Tests.csproj` passed with pre-existing nullable warnings.
- `dotnet test Portal.Tests/Portal.Tests.csproj --filter FB012` passed: 11 tests.
- `dotnet build Portal.UiTests/Portal.UiTests.csproj` passed with pre-existing nullable warnings.
- `dotnet build Portal.sln` under dotnet CLI is blocked by `Database.sqlproj` SSDT targets missing outside Visual Studio/MSBuild SSDT.
- `dotnet test Portal.UiTests/Portal.UiTests.csproj --settings Portal.UiTests/portal-ui.local.runsettings --filter FB012` passed through compose: 3 tests.
- Compose stack used only for UI verification was stopped with `docker compose -f Util/docker-compose.yml down`.
