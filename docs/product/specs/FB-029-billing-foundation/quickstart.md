# Quickstart: FB-029 Billing Foundation and Payment Provider

## 1. Pre-checks

```powershell
git branch --show-current
Get-Content .specify/feature.json
```

Expected:

- branch is `FB-029-billing-foundation`
- feature directory is `specs/FB-029-billing-foundation`

## 2. Build

```powershell
dotnet build Portal.sln
```

If `Database.sqlproj` requires unavailable SSDT/MSBuild tooling, record the blocker and still run project-level builds/tests that are available.

## 3. Backend tests

Planned focused test areas:

```powershell
dotnet test Portal.Tests/Portal.Tests.csproj --filter Billing
```

Minimum coverage:

- Stripe configuration validation for `Enabled`, `WebhooksEnabled`, `CheckoutEnabled`, `CustomerPortalEnabled`, `TestMode`.
- Missing `Billing__Stripe__SecretKey` / `Billing__Stripe__WebhookSecret` returns safe configuration failure.
- `ProviderMode` persisted and included in lookup/idempotency.
- Valid supported events map to normalized billing records:
  - `checkout.session.completed`
  - `customer.subscription.created`
  - `customer.subscription.updated`
  - `customer.subscription.deleted`
  - `invoice.paid`
  - `invoice.payment_failed`
- Duplicate provider event id does not mutate state twice.
- Valid unsupported event is stored as `Unsupported`/`Ignored`.
- Invalid signature does not persist trusted event rows.
- FB-029 webhook/status flows do not create or update `UserPlanAssignments`.
- Missing plan price mapping is a safe configuration failure.

## 4. `.env.example` checks

Check root and Portal env samples:

```powershell
rg -n "Billing__Stripe__(SecretKey|WebhookSecret)" .env.example Portal/.env.example
rg -n "sk_live|sk_test|whsec_" .env.example Portal/.env.example Portal Util
```

Expected:

- placeholders exist for `Billing__Stripe__SecretKey` and `Billing__Stripe__WebhookSecret`.
- no real Stripe secret values are tracked.

## 5. Database project checks

Expected Database changes:

- `Database/dbo/Tables/BillingCustomers.sql`
- `Database/dbo/Tables/BillingSubscriptions.sql`
- `Database/dbo/Tables/BillingPayments.sql`
- `Database/dbo/Tables/BillingProviderEvents.sql`
- `Database/dbo/Tables/PlanBillingPrices.sql`
- `Database/Database.sqlproj` includes those files.
- `Database/dbo/PostDeployment/SeedSettings.sql` seeds `StripeBilling` provider settings/flags with safe values and secret references only.

Manual/schema review checklist:

- No EF migrations added.
- New tables are in `dbo`.
- Foreign keys to `AspNetUsers`, `Plans`, and billing tables are present.
- Unique constraints include `ProviderKey + ProviderMode + provider id`.
- `ProviderMode` has check constraint for `Test`/`Live`.
- Existing `Plans`, `UserPlanAssignments`, quotas and Identity tables are not dropped or destructively altered.

## 6. Schema sync / remote target verification

Before sync:

1. Review schema compare diff.
2. Stop if diff drops existing tariff/quota/user data.
3. Confirm backup/snapshot or rollback plan for the remote target DB.

After sync, run verification queries equivalent to:

```sql
SELECT COUNT(*) FROM dbo.Plans;
SELECT COUNT(*) FROM dbo.UserPlanAssignments;
SELECT ProviderKey, SettingKey, ValueType, IsSecretReference
FROM dbo.ProviderSettings
WHERE ProviderKey = N'StripeBilling';
SELECT name FROM sys.tables WHERE name LIKE N'Billing%';
```

Then insert test records in a non-production DB to verify:

- same provider event id can exist separately for `Test` and `Live`;
- duplicate `(ProviderKey, ProviderMode, ProviderEventId)` is rejected;
- plan price mapping uniqueness works by `PlanId + ProviderKey + ProviderMode + PriceLookupKey`.

## 7. UI checks

FB-029 has no new UI. Feature-specific Playwright tests are not required unless implementation changes startup/routing or visible error behavior.

If a smoke check is needed:

1. Check `GET http://localhost:64921/Chats`.
2. If Portal is not running, start compose:

```powershell
docker compose -f Util/docker-compose.yml up --build -d
```

3. Run a relevant smoke/filter through `Portal.UiTests` using existing runsettings and `UiBrowserLauncher`.
4. Stop compose if it was started only for tests:

```powershell
docker compose -f Util/docker-compose.yml down
```

## 8. Documentation checks

Verify:

- `docs/StripeDoc.md` remains linked from `docs/Feature-Backlog.md`, `docs/Product.Name-BRD.md`, and `spec.md`.
- `FB-029` docs continue to say concrete Stripe module + normalized records, not generic gateway abstraction.
- `AGENTS.md` points to `specs/FB-029-billing-foundation/plan.md`.

## 9. Implementation verification results

Commands run after implementation:

```powershell
dotnet test Portal.Tests/Portal.Tests.csproj --filter Billing
dotnet build Portal.sln
dotnet build Portal/Portal.csproj
rg -n "Billing__Stripe__(SecretKey|WebhookSecret)|sk_live|sk_test|whsec_" .env.example Portal/.env.example Portal Util
rg -n "price_[A-Za-z0-9]|sk_live|sk_test|whsec_|ProviderPriceId\s*=\s*\"" Portal -g "*.cs" -g "!bin/**" -g "!obj/**"
Get-ChildItem -Recurse -Directory -Filter Migrations
rg -n "Chromium\.LaunchAsync|playwright\.Chromium\.LaunchAsync" Portal.UiTests
docker compose -f Util/docker-compose.yml up --build -d
Invoke-WebRequest -Uri http://localhost:64921/Chats -UseBasicParsing -TimeoutSec 5
docker compose -f Util/docker-compose.yml down
git diff --check
```

Observed results:

- `dotnet test Portal.Tests/Portal.Tests.csproj --filter Billing` passed: 36 tests, 0 failed.
- `dotnet build Portal.sln` compiled available .NET projects, then failed on `Database/Database.sqlproj` because CLI MSBuild cannot import unavailable SSDT targets (`Microsoft.Data.Tools.Schema.SqlTasks.targets`). Use Visual Studio/MSBuild with SSDT for the database project build/schema compare.
- `dotnet build Portal/Portal.csproj` passed: 0 warnings, 0 errors.
- Stripe env samples contain only placeholders for `Billing__Stripe__SecretKey` and `Billing__Stripe__WebhookSecret`; no tracked live/test secret values were found in the checked production paths.
- No hardcoded Stripe price ids, secret literals, or hardcoded `ProviderPriceId = "..."` values were found in production Portal code.
- No EF `Migrations` directories were added; `Database/` remains the schema source of truth.
- The only direct `playwright.Chromium.LaunchAsync(...)` matches are in `Portal.UiTests/UiBrowserLauncher.cs` and its README guidance.
- Compose smoke succeeded: `GET http://localhost:64921/Chats` returned `200`; compose was stopped afterwards because it was started only for this check.
- `git diff --check` passed; only normal CRLF conversion warnings were reported by Git.

Manual items still required outside this local implementation context:

- Run Database schema compare/sync against the approved non-production/target DB using Visual Studio/MSBuild with SSDT.
- Confirm the diff adds billing tables/settings only and does not destructively change `Plans`, `UserPlanAssignments`, quota, or Identity tables.
- After sync, run the verification SQL in section 6 against the target DB after confirming backup/snapshot or rollback plan.
