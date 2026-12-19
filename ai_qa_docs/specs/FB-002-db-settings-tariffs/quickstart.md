# Quickstart: Settings, tariffs and limits in the database

## 1. Build

```powershell
dotnet build Portal.sln
```

In the current environment, `dotnet build Portal.sln` was executed 2026-04-29. `Portal`, `ChatWebApp` and `Portal.Tests` were assembled successfully, but the solution build ended with the environment blocker on `Database/Database.sqlproj`: no SSDT target `Microsoft.Data.Tools.Schema.SqlTasks.targets` for the dotnet CLI/MSBuild environment.

Available local check:

```powershell
dotnet test Portal.Tests\Portal.Tests.csproj
```

Result 2026-04-29: 34 passed, 0 failed.

## 2. Database Project Checks

1. Check that all schema changes FB-002 are in `Database` and not in EF migrations.
2. Check for tables/constraints/indexes/reference data for tariffs, limits, capabilities, link generation rules, provider settings and runtime settings.
3. Check baseline data Free/Basic/Gold.
4. Verify that schema diff does not contain drop/alter operations with the risk of losing existing `dbo` or `chat` data.
5. Environment blocker: `Database.sqlproj` requires Visual Studio/SSDT or MSBuild compatible with SSDT targets; dotnet CLI in the current environment cannot collect SQL project.

## 3. Suggested SQL Verification Queries

```sql
-- Active plans
SELECT Code, Name, IsActive
FROM dbo.Plans
WHERE IsActive = 1;

-- Limits by plan
SELECT p.Code, l.LimitKey, l.NumericValue, l.Unit
FROM dbo.Plans p
JOIN dbo.PlanLimits l ON l.PlanId = p.Id
WHERE p.Code IN ('Free', 'Basic', 'Gold') AND p.IsActive = 1 AND l.IsActive = 1;

-- Capabilities by plan
SELECT p.Code, c.CapabilityKey, c.IsEnabled
FROM dbo.Plans p
JOIN dbo.PlanCapabilities c ON c.PlanId = p.Id
WHERE p.Code IN ('Free', 'Basic', 'Gold') AND p.IsActive = 1 AND c.IsActive = 1;

-- Random link baseline rule
SELECT RuleKey, SlugLength, AllowedCharacters, MaxUniquenessAttempts, IsActive
FROM dbo.LinkGenerationRules
WHERE IsActive = 1;

-- System limits baseline
SELECT LimitKey, NumericValue, Unit, IsActive
FROM dbo.SystemLimits
WHERE LimitKey IN ('MaxAttachmentSizeMb', 'MaxMessagesPerSession', 'MaxValidationRetryAttempts')
  AND IsActive = 1;
```

Object names may be specified in the implementation, but verification must cover the same business facts.

## 4. Runtime Checks

1. Check out the active code plan.
2. Check out plan limit and capability.
3. Read the link generation rule.
4. Check out the provider/runtime setting.
5. Check that missing/inactive required baseline setting returns configuration error.
6. Check that missing/inactive optional provider setting is treated as disabled provider capability.
7. Check for duplicate and invalid value errors.
8. Make sure that secrets are not returned as plaintext or written in Serilog.

## 5. UI No-Change Checks

1. Make sure that the `Portal` sidebar/topbar/breadcrumb/profile/search does not receive new items.
2. Make sure the existing default route `Portal` is maintained.
3. Make sure FB-002 has not added forms/pages/modals/drawers to manage settings.

## 6. Remote Schema Sync

The Owner has updated the FB-002 scheme via schema compare/update. The same process is used for further updates to the Database project. Before each of the following uses:

1. Perform schema compare.
2. Check diff for no unexpected destructive changes.
3. Use sync only after review.
4. Perform post-sync SQL checks for objects/reference data.
5. Verify that existing Identity/UserProfile data in `dbo` and `chat` foundation objects are stored.

## 7. Security/Secrets Check

The FB-002 seed data test showed that the new `Database/dbo/PostDeployment/SeedSettings.sql` strings do not contain plaintext provider secrets; only non-secret values and secret-reference fields are used.

Existing blocker outside FB-002 scope:

- `Portal/Program.cs` contains legacy Elasticsearch credential in the URI.
- `Portal/appsettings.json` contains legacy SQL connection string with username/password.
- `Portal/Data/ApplicationDbContext.cs` contains legacy SQL connection string with username/password.

These values refer to the pre-existing status of the project and must be determined within the framework of the `FB-021`.
