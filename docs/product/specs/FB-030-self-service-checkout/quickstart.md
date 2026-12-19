# Quickstart: FB-030 Fee selection and self-service checkout

## 1. Branch and docs

```powershell
git branch --show-current
Get-Content .specify/feature.json
```

Expected:
- branch is `FB-030-self-service-checkout`
- active spec directory is `specs/FB-030-self-service-checkout`

## 2. Build

```powershell
dotnet build Portal/Portal.csproj
```

Also run solution build when SSDT targets are available locally:

```powershell
dotnet build Portal.sln
```

Known local caveat from FB-029: `Database.sqlproj` may fail on machines without Visual Studio/SSDT MSBuild targets. If that happens, keep `Portal/Portal.csproj` build result and run Database project/schema checks through the available SSDT path.

## 3. Backend tests

```powershell
dotnet test Portal.Tests/Portal.Tests.csproj --filter FB030
```

Feature-specific test names must contain `FB030`. For broader regression after the FB030 run, run the billing suite:

```powershell
dotnet test Portal.Tests/Portal.Tests.csproj --filter Billing
```

Expected coverage:
- plan catalog builds page model without Stripe API calls
- missing price/config produces safe failure
- checkout intent is created before provider redirect
- return routes do not mutate `UserPlanAssignments`
- trusted provider confirmation applies upgrade once
- voluntary downgrade is scheduled for `CurrentPeriodEndUtc`
- internal normalized non-payment/no-paid-entitlement state immediately downgrades to selected target or Free
- plan rank is classified from `Plans.SortOrder`
- duplicate provider confirmation is idempotent

## 4. UI tests

Check whether Portal is already available:

```powershell
try { (Invoke-WebRequest -UseBasicParsing http://localhost:64921/Chats -TimeoutSec 10).StatusCode } catch { $_.Exception.Message }
```

If Portal is not running and Docker compose is available:

```powershell
docker compose -f Util/docker-compose.yml up --build -d
```

Wait for `/Chats` to respond, then run:

```powershell
dotnet test Portal.UiTests/Portal.UiTests.csproj --settings Portal.UiTests/portal-ui.local.runsettings --filter FB030
```

If compose was started only for this test run:

```powershell
docker compose -f Util/docker-compose.yml down
```

Expected UI checks:
- authorized test user can open `/Billing/Plans`
- sidebar contains the billing/plans entry
- current status block renders
- Free/Basic/Gold plan cards render
- current plan is marked and not selectable as a paid change
- unavailable Stripe/config state shows safe notification
- pending/cancelled/failed/non-payment downgrade states show safe notifications
- downgrade confirmation dialog renders and explains period-end timing
- desktop/mobile screenshots have no overlapping plan-card/status/button text
- feature-specific test uses `Portal.UiTests/UiBrowserLauncher.cs`
- feature-specific class/test method names contain `FB030`

Verify no feature-specific direct browser launch calls were added:

```powershell
rg -n "Chromium\\.LaunchAsync|playwright\\.Chromium\\.LaunchAsync" Portal.UiTests
```

Expected: only shared launcher/helper files contain direct launch calls.

## 5. Stripe config and secret checks

```powershell
rg -n "Billing__Stripe__(SecretKey|WebhookSecret)" .env.example
rg -n "sk_live|sk_test|whsec_|card_number|cardNumber|PaymentElement" Portal Database Util specs/FB-030-self-service-checkout --glob "!quickstart.md"
rg -n "price_[A-Za-z0-9]" Portal Database Util specs/FB-030-self-service-checkout --glob "!quickstart.md"
```

Expected:
- only safe placeholder references for existing FB-029 Stripe secrets
- `Portal/.env.example` is not present in this checkout; FB-030 does not add new env placeholders
- no hardcoded live/test secret values
- no hardcoded Stripe price ids in production code
- provider price ids come from `PlanBillingPrices`

No new FB-030 publishable key or card form config is expected because checkout is Stripe-hosted redirect.

## 6. Database project checks

Required objects:
- `Database/dbo/Tables/BillingCheckoutIntents.sql`
- `Database.sqlproj` includes `BillingCheckoutIntents.sql`
- `Portal/Models/Billing/BillingModels.cs` includes matching entity/enums
- `Portal/Data/ApplicationDbContext.cs` maps table, relationships, indexes and check constraints

Check no EF migrations were added:

```powershell
rg --files | rg "Migrations|\\.Designer\\.cs$"
```

Schema compare/sync:
1. Build Database project using local SSDT/Visual Studio path.
2. Compare Database project to target remote DB.
3. Confirm diff only includes FB-030-approved objects/constraints/indexes.
4. Apply sync through the approved schema workflow.
5. Verify post-sync:

```sql
SELECT name FROM sys.tables WHERE name = N'BillingCheckoutIntents';
SELECT name FROM sys.indexes WHERE object_id = OBJECT_ID(N'dbo.BillingCheckoutIntents');
SELECT COUNT(*) AS PlansCount FROM dbo.Plans;
SELECT COUNT(*) AS AssignmentsCount FROM dbo.UserPlanAssignments;
SELECT COUNT(*) AS QuotaCountersCount FROM dbo.QuotaUsageCounters;
SELECT COUNT(*) AS ChatSessionsCount FROM dbo.ChatSessions;
SELECT COUNT(*) AS ChatMessagesCount FROM dbo.ChatMessages;
SELECT COUNT(*) AS ChatSessionAttachmentsCount FROM dbo.ChatSessionAttachments;
```

## 7. Manual checkout smoke in Stripe test mode

Preconditions:
- Stripe billing settings enabled in DB-backed `ProviderSettings`
- `Billing__Stripe__SecretKey` and `Billing__Stripe__WebhookSecret` configured locally
- active test-mode `PlanBillingPrices` exist for Basic and Gold

Flow:
1. Log in as a test user on Free.
2. Open `/Billing/Plans`.
3. Select Basic.
4. Confirm browser redirects to Stripe-hosted Checkout.
5. Complete checkout with Stripe test card.
6. Return to Portal and confirm page shows pending/confirmed messaging.
7. Process trusted provider event and confirm provider data is first persisted to normalized billing records before `UserPlanAssignments` changes.
8. Attempt Basic to Gold upgrade and confirm immediate assignment after provider confirmation.
9. Attempt Gold to Basic or paid to Free downgrade and confirm current paid plan remains active until current paid period end while paid entitlement remains sufficient.
10. Simulate normalized non-payment/no-paid-entitlement state after paid period end and confirm immediate downgrade to selected target or Free.

## 8. Backlog closeout

After implementation and all required checks pass:
1. Update exactly the FB-030 row in `docs/Feature-Backlog.md` from `[ ]` to `[x]`.
2. Do not close FB-031/FB-032/FB-033/FB-034/FB-037.
3. Commit only FB-030-related files.

If a blocker remains, keep FB-030 open and document the blocker in the final report.

## 9. Actual verification results

Run on 2026-05-18:

```powershell
dotnet build Portal/Portal.csproj --no-restore /p:UseSharedCompilation=false
dotnet test Portal.Tests/Portal.Tests.csproj --no-restore --filter FB030 /p:UseSharedCompilation=false
dotnet test Portal.Tests/Portal.Tests.csproj --no-restore --filter FullyQualifiedName~Billing /p:UseSharedCompilation=false
dotnet build Portal.UiTests/Portal.UiTests.csproj --no-restore /p:UseSharedCompilation=false
dotnet test Portal.UiTests/Portal.UiTests.csproj --no-restore --settings Portal.UiTests/portal-ui.local.runsettings --filter FB030
```

Results:
- `Portal/Portal.csproj`: passed.
- `Portal.Tests --filter FB030`: passed, 7 tests.
- `Portal.Tests --filter FullyQualifiedName~Billing`: passed, 43 tests.
- `Portal.UiTests/Portal.UiTests.csproj`: passed.
- `Portal.UiTests --filter FB030`: passed, 2 tests, after starting `docker compose -f Util/docker-compose.yml up --build -d`; compose stack was stopped afterwards with `docker compose -f Util/docker-compose.yml down`.
- `dotnet build Portal.sln --no-restore`: blocked by local SSDT tooling, `Database.sqlproj` import `Microsoft.Data.Tools.Schema.SqlTasks.targets` missing under dotnet CLI.
- `/Chats` readiness: initially unavailable; compose made `http://localhost:64921/Chats` return HTTP 200 during UI verification; after cleanup it is unavailable again as expected.
- No feature-specific direct `Chromium.LaunchAsync` calls in `Portal.UiTests/FB-030-self-service-checkout.cs`; UI tests use `UiBrowserLauncher`.
- No EF migration/designer files were added; the only `Migrations` scan hit is the existing `Portal.Tests/Settings/NoEfMigrationsTests.cs`.
- No hardcoded Stripe secrets/card fields/Payment Element usage were found in `Portal`, `Database`, `Util` or FB-030 specs. No hardcoded `price_...` ids were found outside this quickstart command text.
