# Quickstart: Tariffs and quotas

## 1. Local assembly

```powershell
dotnet build Portal/Portal.csproj --no-restore
```

If the environment contains SSDT/MSBuild tooling for `Database.sqlproj`, perform:

```powershell
dotnet build Portal.sln
```

If `Database.sqlproj` is not going locally due to the lack of an SSDT, fix this as a result and perform SQL/schema text checks.

## 2. Backend tests

```powershell
dotnet test Portal.Tests/Portal.Tests.csproj --no-restore
```

Minimum set of new checks:

- effective default plan assignment
- fourth active plan is supported
- deactivated plan cannot be newly assigned
- existing assignment to deactivated plan remains valid
- UTC calendar month boundaries
- allowed/blocked quota decisions
- consume does not happen for rejected/failed operation
- reset usage preserves usage events
- temporary override changes effective limit until expiration
- concurrent consume cannot exceed effective limit

## 3. Database project checks

Check that schema changes are added only through the `Database` project:

- `Database/dbo/Tables/UserPlanAssignments.sql`
- `Database/dbo/Tables/QuotaUsageCounters.sql`
- `Database/dbo/Tables/QuotaUsageEvents.sql`
- `Database/dbo/Tables/QuotaAdjustments.sql`

Check out constraints/indexes:

- one effective active assignment per user
- unique counter per `(UserId, QuotaKey, PeriodStartUtc, PeriodEndUtc)`
- non-negative counter values
- positive usage event quantities
- valid adjustment types
- FKs to `AspNetUsers` and `Plans`

## 4. Schema compare / sync

Before sync with remote target database:

1. Do backup/snapshot or confirm rollback plan.
2. Perform schema compare.
3. Make sure that diff adds quota tables/indexes/constraints and does not delete Identity, `UserProfile`, `Plans`, `PlanLimits`, `PlanCapabilities`, `SystemLimits`.
4. Check the backfill plan for existing users on the default active plan.
5. Perform sync only after manual diff check.

After sync:

```sql
SELECT Code, Name, IsActive FROM dbo.Plans ORDER BY SortOrder;
SELECT COUNT(*) AS AssignmentCount FROM dbo.UserPlanAssignments;
SELECT TOP (20) * FROM dbo.QuotaUsageCounters ORDER BY UpdatedAtUtc DESC;
```

## 5. SQL template verification

Open [sql-templates.md] (sql-templates.md) and execute on a test base:

- View active/deactivated tariffs
- fourth-rate
- Limit change/capability
- tariff-deactivation
- tariffing
- View usage by user/period
- reset usage
- temporary override
- audit trail

Each template should use placeholders, pre-check SELECT, transaction wrapper, expected result, and rollback guidance.

## 6. Manual runtime scenarios

1. Assign the test user Free.
2. Execute quota check for `MonthlyMessages` within the limit.
3. Bring usage to the limit.
4. Check that the next consume is blocked before the action is performed.
5. Perform `ResetUsage`.
6. Check that the action is allowed again and the usage events are saved.
7. Apply `TemporaryOverride`.
8. Check that the effective limit is changed only to expiration/deactivation.

## 7. UI/navigation checks

Check that FB-004 has not added:

- new items sidebar/topbar/breadcrumb/profile/search
- New Admin UI Pages
- new forms of tariff editing
- New front-end framework, icon pack or build pipeline

## 8. Observability checks

Check out Serilog events:

- quota allowed/blocked
- quota consumed
- plan assigned
- plan deactivated / legacy assignment used
- reset usage applied
- temporary override applied/expired
- configuration error
- concurrency conflict

Logs should not contain secrets, tokens, full end-customer messages, real-world SQL-template emails, or extra PII.

## 9. Actual local inspection 2026-04-29

- `dotnet test Portal.Tests/Portal.Tests.csproj --no-restore`: PASS, 82 tests passed. Sandbox needed to run with increased permissions because dotnet first-run was trying to create a `.dotnet` profile directory.
- `dotnet build Portal/Portal.csproj --no-restore`: PASS, 0 warnings, 0 errors. The sandbox required a run with increased rights for the same reason dotnet first-run/profile write.
- `dotnet build Portal.sln --no-restore`: FAIL only on `Database/Database.sqlproj`, because `SSDT/Microsoft.Data.Tools.Schema.SqlTasks.targets` is not available for dotnet CLI in the current environment; `Portal`, `ChatWebApp` and `Portal.Tests` were successfully assembled.
- UI/navigation check: No new sidebar/topbar/layout entries were added for tariffs/quota.
- EF migrations check: no EF migrations directories for ZZXPH0ZZ/ZZXPH1ZZ were added.
- Remote Database schema compare/sync and post-sync SQL-template dry run at the time required Visual Studio/SSDT and target database owner; executed later, see section 10.

## 10. Actual Database schema sync and SQL-template Verification 2026-04-30

Target test database: local SQL Server, catalog `portal`. Connection string is not stored in the repository and is not documented.

- `MSBuild.exe Database/Database.sqlproj /p:Configuration=Debug /p:Platform="Any CPU" /v:minimal`: PASS, created by `Database/bin/Output/Database.dacpac`.
- `SqlPackage.exe /Action:DeployReport /SourceFile:Database/bin/Output/Database.dacpac /TargetConnectionString:<local portal db> /OutputPath:Database/bin/Output/FB004.DeployReport.xml /p:BlockOnPossibleDataLoss=True`: PASS.
- Deploy report creates `dbo.UserPlanAssignments`, `dbo.QuotaUsageCounters`, `dbo.QuotaUsageEvents`, `dbo.QuotaAdjustments`, their indexes/defaults/FKs/check constraints.
- The Deploy report also showed the existing drift outside of FB-004: rebuild the empty `dbo.UserProfile` table and recreate the ZZXPH1ZZ/ZZXPH2ZZ; `dbo.UserProfile` contained 0 lines, publish executed with `BlockOnPossibleDataLoss=True`.
- `SqlPackage.exe /Action:Publish /SourceFile:Database/bin/Output/Database.dacpac /TargetConnectionString:<local portal db> /p:BlockOnPossibleDataLoss=True /p:IgnoreColumnOrder=True`: PASS.
- Post-sync verification: all 4 quota tables exist; PK/unique indexes/FKs/check constraints are checked, including `UX_UserPlanAssignments_OneActivePerUser`, `UX_QuotaUsageCounters_UserQuotaPeriod`, FKs to ZZXPH2ZZ/ZZXPH3ZZ, period/value constraints.
- SQL-template dry run is executed in one transaction with `ROLLBACK`: a test tariff is created, a limit is updated, capabilities are added, a tariff is assigned to the test user, use counter/event is created, reset usage is performed, temporary override is created, audit trail is checked, the tariff is deactivated.
- Dry-run result before rollback: `CreatedPlans=1`, `ActiveLimits=4`, `ActiveCapabilities=5`, `ActiveAssignments=1`, `UsedQuantityAfterReset=0`, `UsageEvents=1`, `Adjustments=2`, `ActiveOverrides=1`Z, ZZXPH8Z.
- Dry-run result after rollback: `PlansAfterRollback=0`, `UsersAfterRollback=0`, `AdjustmentsAfterRollback=0`.
