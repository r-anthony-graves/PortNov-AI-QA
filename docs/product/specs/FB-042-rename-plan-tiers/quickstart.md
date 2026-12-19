# Quickstart: Renaming Free Pro Business rates

## Preconditions

- Current branch: `FB-042-rename-plan-tiers`.
- `.specify/feature.json` points to `specs/FB-042-rename-plan-tiers`.
- No EF migrations are introduced.
- No `.env.example` changes are expected unless implementation unexpectedly adds a new integration/config value.

## Build

```powershell
dotnet build Portal.sln
```

If `Database.sqlproj` tooling is unavailable locally, record the blocker and also run:

```powershell
dotnet build Portal/Portal.csproj
```

## Backend Tests

Focused filter:

```powershell
dotnet test Portal.Tests/Portal.Tests.csproj --filter "FB042|PlanRename|BillingPlanCatalog|SettingsReader|ChatLink|EventNotificationCapability|DialogExportCapability" -p:StaticWebAssetsEnabled=false
```

Adjacent regression filters, if touched files require them:

```powershell
dotnet test Portal.Tests/Portal.Tests.csproj --filter "FB030|FB032|FB036|FB041|FIX020|FIX021|FIX022|FIX023" -p:StaticWebAssetsEnabled=false
dotnet test Portal.Tests/Portal.Tests.csproj --filter "Quota|ChatLink" -p:StaticWebAssetsEnabled=false
```

## UI Tests

1. Check Portal readiness:

```powershell
Invoke-WebRequest -Uri http://localhost:64921/Chats -UseBasicParsing
```

2. If Portal is not running, start the local stack:

```powershell
docker compose -f Util/docker-compose.yml up --build -d
```

3. Wait until `/Chats` returns HTTP success.

4. Run feature UI tests:

```powershell
dotnet test Portal.UiTests/Portal.UiTests.csproj --settings Portal.UiTests/portal-ui.local.runsettings --filter FullyQualifiedName~FB_042_rename_plan_tiers
```

5. If compose was started only for this test run, stop it:

```powershell
docker compose -f Util/docker-compose.yml down
```

Feature UI tests must use `Portal.UiTests/UiBrowserLauncher.cs` and must not call `playwright.Chromium.LaunchAsync(...)` directly.
The feature-specific test class should be discoverable by the `FullyQualifiedName~FB_042_rename_plan_tiers` filter.

## Static Search Review

Search production code and active docs for old/current tariff terms:

```powershell
rg -n "\b(Basic|Gold|Pro|Business)\b" Portal Database docs/Product.Name-BRD.md docs/Feature-Backlog.md -g "*.cs" -g "*.cshtml" -g "*.sql" -g "*.md"
```

Expected outcome:

- active runtime/UI paths use `Free`, `Pro`, `Business`;
- no active runtime alias path accepts `Basic`/`Gold`;
- old names remain only in historical/audit/unrelated contexts, documented by implementation notes or tests;
- unrelated `Basic` as HTTP auth and `Business Name` are not treated as tariff names.

## Database Seed Verification

Before applying post-deploy seed to a target DB, verify no conflicting canonical paid rows exist:

```sql
SELECT [Code], [Name], [Id], [IsActive], [IsVisible], [SortOrder]
FROM [dbo].[Plans]
WHERE [Code] IN (N'Pro', N'Business')
  AND [IsActive] = 1
  AND [IsVisible] = 1;
```

Expected before rename: zero rows. If rows exist, stop and resolve manually.

After seed/backfill, verify canonical visible plans:

```sql
SELECT [Code], [Name], [Id], [IsActive], [IsVisible], [SortOrder]
FROM [dbo].[Plans]
WHERE [IsActive] = 1 AND [IsVisible] = 1
ORDER BY [SortOrder], [Id];
```

Expected MVP rows include exactly:

```text
Free      Free      10
Pro       Pro       20
Business  Business  30
```

Verify no active visible legacy paid rows:

```sql
SELECT [Code], [Name], [Id], [IsActive], [IsVisible]
FROM [dbo].[Plans]
WHERE [Code] IN (N'Basic', N'Gold')
  AND [IsActive] = 1
  AND [IsVisible] = 1;
```

Expected: zero rows.

Verify seeded limits and capabilities still join by `PlanId`:

```sql
SELECT p.[Code], l.[LimitKey], l.[NumericValue], l.[Unit], l.[ListOrder]
FROM [dbo].[PlanLimits] l
JOIN [dbo].[Plans] p ON p.[Id] = l.[PlanId]
WHERE p.[Code] IN (N'Free', N'Pro', N'Business')
  AND l.[IsActive] = 1
ORDER BY p.[SortOrder], l.[ListOrder], l.[LimitKey];

SELECT p.[Code], c.[CapabilityKey], c.[IsEnabled]
FROM [dbo].[PlanCapabilities] c
JOIN [dbo].[Plans] p ON p.[Id] = c.[PlanId]
WHERE p.[Code] IN (N'Free', N'Pro', N'Business')
  AND c.[IsActive] = 1
ORDER BY p.[SortOrder], c.[CapabilityKey];
```

Verify canonical custom-link capability uses singular `CustomLink`:

```sql
SELECT p.[Code], c.[CapabilityKey], c.[IsEnabled]
FROM [dbo].[PlanCapabilities] c
JOIN [dbo].[Plans] p ON p.[Id] = c.[PlanId]
WHERE p.[Code] IN (N'Free', N'Pro', N'Business')
  AND c.[CapabilityKey] IN (N'CustomLink', N'CustomLinks', N'CustomChatLinks')
  AND c.[IsActive] = 1
ORDER BY p.[SortOrder], c.[CapabilityKey];
```

Expected canonical rows use `CustomLink`; `Business.CustomLink` is enabled, lower tiers keep the existing matrix, and any plural-key matches are legacy compatibility data that must be documented rather than seeded as new canonical rows.

Verify related records still join:

```sql
SELECT COUNT(*) AS BrokenAssignments
FROM [dbo].[UserPlanAssignments] a
LEFT JOIN [dbo].[Plans] p ON p.[Id] = a.[PlanId]
WHERE p.[Id] IS NULL;

SELECT COUNT(*) AS BrokenPrices
FROM [dbo].[PlanBillingPrices] bp
LEFT JOIN [dbo].[Plans] p ON p.[Id] = bp.[PlanId]
WHERE p.[Id] IS NULL;
```

Expected counts: `0`.

## Documentation Checks

- `docs/Product.Name-BRD.md` current tariff matrix uses `Free`, `Pro`, `Business`.
- `docs/Feature-Backlog.md` active/current items for tariff names are updated where they describe present behavior.
- Historical completed specs may keep `Basic`/`Gold` only as pre-FB-042 history.
- Custom-link capability references use canonical `CustomLink`; any `CustomLinks`/`CustomChatLinks` matches are documented as legacy compatibility or removed from active runtime paths.

## Closeout

After successful implementation and verification:

1. Update only `FB-042` in `docs/Feature-Backlog.md` from `[ ]` to `[x]`.
2. Re-run `rg -n "\[ \] \*\*FB-042" docs/Feature-Backlog.md` and expect no match.
3. Record actual command results and any blockers in this quickstart before final handoff.

## Actual Verification Results

- Checklist gate: `requirements.md` PASS, 20/20 completed.
- Branch/config: `git branch --show-current` returned `FB-042-rename-plan-tiers`; `.specify/feature.json` points to `specs/FB-042-rename-plan-tiers`.
- UILib references: `UILib/ecommerce_payments.html`, `UILib/widgets.html`, `UILib/buttons.html`, `UILib/badges_labels.html`, `UILib/toast_notifications.html` all exist.
- Static search:
  - active Portal runtime/UI copy uses `Free`, `Pro`, `Business`;
  - remaining `Basic`/`Gold` matches are FB-042 negative assertions, legacy rename/backfill SQL, the FB-042 historical backlog sentence, and unrelated HTTP Basic auth in `TwilioSmsLinkDeliveryProvider`.
- Build:
  - `dotnet build Portal.sln --no-restore` is blocked in local `dotnet CLI` by missing SSDT targets for `Database/Database.sqlproj`;
  - `dotnet build Portal/Portal.csproj --no-restore` passed;
  - `dotnet build Portal.UiTests/Portal.UiTests.csproj --no-restore` passed;
  - docker compose build for Portal/ChatWebApp passed with existing nullable warnings.
- Backend tests:
  - `dotnet test Portal.Tests/Portal.Tests.csproj --filter "Feature=FB042" -p:StaticWebAssetsEnabled=false` passed: 6/6;
  - `dotnet test Portal.Tests/Portal.Tests.csproj --filter "FullyQualifiedName~Portal.Tests.ChatLinks.ChatLinkValidationTests|FullyQualifiedName~Portal.Tests.ChatLinks.ChatLinkAuthorizationTests" -p:StaticWebAssetsEnabled=false` passed: 15/15;
  - `dotnet test Portal.Tests/Portal.Tests.csproj --filter "FB030|FB032|FB036|FB041|FB042|FIX020|FIX021|FIX022|FIX023|Quota" -p:StaticWebAssetsEnabled=false` passed: 150/150;
  - broad filter with `ChatLink` also ran 57 passing tests but exposed 2 pre-existing `ChatLinkSchemaTests` baseline failures unrelated to FB-042 (`https://chatby.link` seed expectation and `DeletedUtc` formatting expectation).
- UI tests:
  - initial `/Chats` readiness check refused connection, so `docker compose -f Util/docker-compose.yml up --build -d` was used;
  - `/Chats` then returned HTTP 200;
  - `dotnet test Portal.UiTests/Portal.UiTests.csproj --settings Portal.UiTests/portal-ui.local.runsettings --filter FullyQualifiedName~FB_042_rename_plan_tiers` passed: 3/3;
  - compose stack was stopped with `docker compose -f Util/docker-compose.yml down`.
- Safety checks:
  - no FB-042 changes in `Portal/Data/Migrations`, `Database/dbo/Tables/Plans.sql`, `Portal/Data/ApplicationDbContext.cs`, or `.env.example`;
  - feature-specific UI tests use `Portal.UiTests/UiBrowserLauncher.cs`;
  - diagnostics checks cover rename conflict messages and reject Stripe secret/authorization terms in conflict diagnostics;
  - no new runtime per-card seed/repair/migration work was added.
