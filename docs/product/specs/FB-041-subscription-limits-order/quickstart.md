# Quickstart: Order of Limits in Subscription Card

## 1. Minimum assembly

```powershell
dotnet build Portal.sln
```

If `Database.sqlproj` is not going to do so due to missing SSDT/MSBuild tooling, separately record this as a local tooling limitation and perform the checks available to ZZXPH1ZZ/ZZXPH2ZZZ.

## 2. Backend and schema tests

```powershell
dotnet test Portal.Tests/Portal.Tests.csproj --filter "FB041|BillingPlanCatalog|SettingsDbMapping|PlanLimit" -p:StaticWebAssetsEnabled=false
```

Expected inspections:

- `PlanLimit.ListOrder` mapped in EF model with default `1000`.
- `Database/dbo/Tables/PlanLimits.sql` contains `ListOrder`.
- `Database/dbo/PostDeployment/SeedSettings.sql` sets the order of 1..6 for six MVP limit keys.
- `BillingPlanCatalogService` sorts the limits by `ListOrder`, then applies a stable fallback.
- Plan cards, action labels, checkout availability and capabilities do not change.

## 3. UI readiness

Check the availability of Portal:

```powershell
try { (Invoke-WebRequest -Uri http://localhost:64921/Chats -UseBasicParsing -TimeoutSec 10).StatusCode } catch { $_.Exception.Message }
```

If Portal is not running, raise the compose stack:

```powershell
docker compose -f Util/docker-compose.yml up --build -d
```

Wait for an HTTP response from `/Chats`, then run UI tests.

## 4. Playwright UI test

```powershell
dotnet test Portal.UiTests/Portal.UiTests.csproj --settings Portal.UiTests/portal-ui.local.runsettings --filter FullyQualifiedName~FB_041_subscription_limits_order
```

Expected inspections:

- `/Billing/Plans` opens with an authenticated user.
- Free/Basic/Gold cards visible.
- Each card block `Limits` goes in order:
  1. Monthly Messages
  2. Active Chats
  3. Monthly Chat Link Sends
  4. Monthly Sms Messages
  5. Campaign Contacts
  6. Campaign Parallel Threads
- Mobile viewport does not receive horizontal overflow.
- Browser is launched via `Portal.UiTests/UiBrowserLauncher.cs`.

If the compose stack was raised only for tests:

```powershell
docker compose -f Util/docker-compose.yml down
```

## 5. Database schema/sync verification

Before sync with remote target database:

- schema diff adds only `dbo.PlanLimits.ListOrder` and default constraint.
- diff does not delete or change `NumericValue`, `Unit`, `IsActive`, plan assignments, billing subscriptions or checkout intentions;
- There are no EF migrations.

Post-sync verification query:

```sql
SELECT
    p.[Code] AS [PlanCode],
    l.[LimitKey],
    l.[NumericValue],
    l.[Unit],
    l.[ListOrder],
    l.[IsActive]
FROM [dbo].[PlanLimits] l
INNER JOIN [dbo].[Plans] p ON p.[Id] = l.[PlanId]
WHERE p.[Code] IN (N'Free', N'Basic', N'Gold')
  AND l.[LimitKey] IN (
      N'MonthlyMessages',
      N'ActiveChats',
      N'MonthlyChatLinkSends',
      N'MonthlySmsMessages',
      N'CampaignContacts',
      N'CampaignParallelThreads')
ORDER BY p.[SortOrder], l.[ListOrder], l.[LimitKey];
```

Expected `ListOrder`:

- `MonthlyMessages` = 1
- `ActiveChats` = 2
- `MonthlyChatLinkSends` = 3
- `MonthlySmsMessages` = 4
- `CampaignContacts` = 5
- `CampaignParallelThreads` = 6

Check duplicate active rows:

```sql
SELECT [PlanId], [LimitKey], COUNT(*) AS [ActiveRows]
FROM [dbo].[PlanLimits]
WHERE [IsActive] = 1
GROUP BY [PlanId], [LimitKey]
HAVING COUNT(*) > 1;
```

Output expected: no rows.

## 6. `.env.example` and runtime debug panel

- `.env.example`: unchanged, no new integrations/secrets/bootstrap settings.
- Runtime service debug panel: no new sanitized debug messages required

## 7. Feature Backlog closeout

After successful implementation and validation, update only item `FB-041` in `docs/Feature-Backlog.md` from `[ ]` on `[x]` to final commit.

If checks are blocked:

- leave `FB-041` open;
- fix the blocker in the final report;
- Don't call it complete.

## 8. Actual run 2026-06-02

- `dotnet test Portal.Tests/Portal.Tests.csproj --filter "FB041" -p:StaticWebAssetsEnabled=false`: PASS, `8/8`.
- `dotnet test Portal.Tests/Portal.Tests.csproj --filter "FB041|BillingPlanCatalog|SettingsDbMapping|PlanLimit" -p:StaticWebAssetsEnabled=false`: PASS, `35/35`.
- `dotnet build Portal/Portal.csproj`: PASS.
- `dotnet build Portal.Tests/Portal.Tests.csproj -p:StaticWebAssetsEnabled=false`: PASS.
- `dotnet build Portal.UiTests/Portal.UiTests.csproj`: PASS.
- `dotnet build Portal.sln`: BLOCKED in the current CLI environment because `Database/Database.sqlproj` requires an SSDT target `Microsoft.Data.Tools.Schema.SqlTasks.targets`. C# projects are collected separately without errors.
- `GET http://localhost:64921/Chats`: Portal was not launched at first; compose stack was raised via `docker compose -f Util/docker-compose.yml up --build -d`, readiness received by `200`.
- `dotnet test Portal.UiTests/Portal.UiTests.csproj --settings Portal.UiTests/portal-ui.local.runsettings --filter FullyQualifiedName~FB_041_subscription_limits_order`: PASS, `1/1`.
- UI trace screenshots: `Portal.UiTests/TestResults/FB-041-subscription-limits-order/20260602-223917-Subscription_cards_render_limits_in_list_order_on_desktop_and_mobile/`; desktop/mobile are visually verified, limit order and action/status controls look correct, horizontal overflow is not detected.
- Compose stack was raised for UI tests only and stopped via `docker compose -f Util/docker-compose.yml down`.
- Database local/static checks: `PlanLimits.ListOrder`, default constraint, EF mapping, seed `ListOrder` 1..6 and no EF migrations are covered by `Portal.Tests`.
- Remote Database schema compare/sync and post-sync verification query: BLOCKED in the current context because there is no selectedremote target DB/access and local `Database.sqlproj` is not collected without SSDT tooling. Before deployment to the owner/operatorSchema compare/sync and post-sync query from Section 5.
- `.env.example`: unchanged; no new integrations/secrets/bootstrap settings.
- Runtime service debug panel: not used.
