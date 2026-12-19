# Quickstart: chat and SMS message quotas

## 1. Context check

```powershell
git status --short --branch
rg -n "FB-040|MonthlyChatLinkSends|MonthlySmsMessages|MonthlyMessages|Attachments|SmsSending" specs/FB-040-chat-message-quotas docs/Feature-Backlog.md
```

Expected: branch `FB-040-chat-message-quotas`, spec/plan artifacts exist, backlog item `FB-040` is open before implementation.

Actual implementation result (2026-05-27): branch `FB-040-chat-message-quotas`, backlog item closes after final verification/commit.

## 2. Database/schema checks

Check the planned changes in `Database`:

- `Database/dbo/PostDeployment/SeedSettings.sql` contains `MonthlyChatLinkSends`, `MonthlySmsMessages`, Free `Attachments = 0`.
- `QuotaUsageEvents` has idempotency protection for non-null source ids if the schema-index option is selected.
- No EF migrations added.

Pre-check before unique source index:

```sql
SELECT [UserId], [QuotaKey], [SourceType], [SourceId], COUNT(*) AS [Count]
FROM [dbo].[QuotaUsageEvents]
WHERE [SourceId] IS NOT NULL
GROUP BY [UserId], [QuotaKey], [SourceType], [SourceId]
HAVING COUNT(*) > 1;
```

Before sync with remote target database: get schema compare/sync plan, confirm backup/rollback, make sure that diff does not remove old `QuotaUsageEvents` and attachments.

Post-sync smoke:

```sql
SELECT p.[Code], l.[LimitKey], l.[NumericValue], l.[Unit]
FROM [dbo].[PlanLimits] l
JOIN [dbo].[Plans] p ON p.[Id] = l.[PlanId]
WHERE l.[LimitKey] IN (N'MonthlyMessages', N'MonthlyChatLinkSends', N'MonthlySmsMessages')
ORDER BY p.[SortOrder], l.[LimitKey];

SELECT p.[Code], c.[CapabilityKey], c.[IsEnabled]
FROM [dbo].[PlanCapabilities] c
JOIN [dbo].[Plans] p ON p.[Id] = c.[PlanId]
WHERE c.[CapabilityKey] IN (N'Attachments', N'SmsSending')
ORDER BY p.[SortOrder], c.[CapabilityKey];
```

Actual local inspection (2026-05-27):

- `rg --files | rg "Migrations" returned only "ZPortal.Tests\Settings\NoEfMigrationsTests.cs"; EF migrations not added.
- `Database/dbo/PostDeployment/SeedSettings.sql` contains `MonthlyChatLinkSends`: Free 10, Basic 50, Gold 100; `MonthlySmsMessages`: Free 0, Basic 50, Gold 200; Free `Attachments = 0`; Basic/GoldZ `Attachments = 1`; Free `SmsSending = 0`, Basic/Gold ZZZZZZZ`SmsSending = 1`.
- `Database/dbo/Tables/QuotaUsageEvents.sql` contains `UX_QuotaUsageEvents_Source`.
- Remote schema compare/sync and post-sync SQL were not executed in this local context; deploy requires SQL execution.above against the target database and confirm that the sync plan does not remove the old `QuotaUsageEvents` and attachments.

## 3.Backend checks

Minimum assembly:

```powershell
dotnet build Portal.sln
```

If `Database.sqlproj` requires inaccessible SSDT/MSBuild tooling, record this in the final report and perform applicable project-level checks.

Actual Outcome (2026-05-27): `dotnet build Portal.sln` did not pass for two existing infrastructure reasons:

- `Database/Database.sqlproj` requires an SSDT target `Microsoft.Data.Tools.Schema.SqlTasks.targets` not available for the current `dotnet` CLI.
- Static web assets conflict for `favicon.ico` between `Portal/wwwroot` and `ChatWebApp/wwwroot`.

Runtime projects have been successfully assembled:

```powershell
dotnet build Portal/Portal.csproj /p:StaticWebAssetsEnabled=false
dotnet build ChatWebApp/ChatWebApp.csproj /p:StaticWebAssetsEnabled=false
```

Both commands ended with `Build succeeded`, 0 errors.

Relevant backend tests after implementation:

```powershell
dotnet test Portal.Tests/Portal.Tests.csproj --filter "FullyQualifiedName~Quota|FullyQualifiedName~LinkMessage|FullyQualifiedName~Attachment|FullyQualifiedName~ChatSession|FullyQualifiedName~ChatOrchestration"
```

Actual result (2026-05-27):

```powershell
dotnet test Portal.Tests/Portal.Tests.csproj --filter "FullyQualifiedName~Quota|FullyQualifiedName~LinkMessage|FullyQualifiedName~Attachment|FullyQualifiedName~ChatSession|FullyQualifiedName~ChatOrchestration" /p:StaticWebAssetsEnabled=false
```

Passed: 181, Failed: 0.

Minimum scenarios:

- `MonthlyMessages` is written off as client/assistant/operator/system chat messages.
- The last boundary client message receives one mandatory AI response overage and blocks further sending.
- New chat is not created if `MonthlyMessages` is exhausted before opening/initial message.
- Attachment on Free is blocked; attachment on Basic/Gold consumes `MonthlyMessages`.
- Link send consumes `MonthlyChatLinkSends`, not `MonthlyMessages`.
- SMS Basic: 50 accepted sends allowed, 51st blocked before provider accepted state.
- SMS Gold: 200 accepted sends allowed, 201st blocked.
- Failed/invalid/provider-rejected-before-accepted actions do not create usage events.
- Retry with the same source id does not increase usage twice.

## 4. UI inspection

Before UI-tests check Portal readiness:

```powershell
Invoke-WebRequest http://localhost:64921/Chats -UseBasicParsing
```

If Portal/ChatWebApp is not running, raise the compose:

```powershell
docker compose -f Util/docker-compose.yml up --build -d
```

Wait for the response of `/Chats`, then perform:

```powershell
dotnet test Portal.UiTests/Portal.UiTests.csproj --settings Portal.UiTests/portal-ui.local.runsettings --filter "FullyQualifiedName~FB_040|FullyQualifiedName~FB040"
```

Feature-specific UI tests must be in `Portal.UiTests/FB-040-chat-message-quotas.cs` and run the browser only through `UiBrowserLauncher`.

Minimum UI scenarios:

- ChatWebApp displays a limit-exhaustion notification after the last allowed AI reply.
- Message input, Send button and attachment button disabled after quota exhaustion.
- Existing transcript remains readable.
- The new chat link open at exhausted `MonthlyMessages` shows the safe unavailable/exhausted state without creating an active session.
- Free attachment controls are disabled and no uploaded item is created; backend safe failure is covered by a unit test.
- Parallel tabs/sessions after server/realtime/reload see the blocked state.

If the compose was raised only for tests:

```powershell
docker compose -f Util/docker-compose.yml down
```

Actual result (2026-05-27):

- `Invoke-WebRequest http://localhost:64921/Chats -UseBasicParsing` initially returned the connection refused.
- Performed by `docker compose -f Util/docker-compose.yml up --build -d`, then `/Chats` responded to `STATUS 200`.
- Done:

```powershell
dotnet test Portal.UiTests/Portal.UiTests.csproj --settings Portal.UiTests/portal-ui.local.runsettings --filter "FullyQualifiedName~FB_040|FullyQualifiedName~FB040"
```

Passed: 4, Failed: 0.

- After the UI tests, `docker compose -f Util/docker-compose.yml down` was performed.
- `rg -n "Chromium\.LaunchAsync" Portal.UiTests` shows direct calls only in `Portal.UiTests/UiBrowserLauncher.cs` and README; feature-specific tests of direct browser launches are not added.

Local safety check (2026-05-27): full 'rg -n' 'Secret'|Password|RecipientNormalized|RenderedBody|Transcript" Portal ChatWebApp Portal.Tests" contains existing references and test literals; review FB-040 diff notIdentified new raw secrets, raw recipients, rendered body logs, transcript body logs or attachment content logs.

## 5. Documentation/backlog closeout

Before the final commit implementation:

```powershell
rg -n "FB-040" docs/Feature-Backlog.md specs/FB-040-chat-message-quotas
```

After successful implementation and validation, update exactly the `FB-040` string to `docs/Feature-Backlog.md` from `[ ]` to `[x]`. If there isblocker, leave `[ ]`, describe the blocker in the spec/quickstart/final report and do not call the feature completed.
