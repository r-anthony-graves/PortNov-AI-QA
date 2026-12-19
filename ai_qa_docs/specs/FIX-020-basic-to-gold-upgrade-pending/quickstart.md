# Quickstart: Basic to Gold upgrade remains pending

## Preconditions

- Branch: `FIX-020-basic-to-gold-upgrade-pending`.
- Active spec directory: `specs/FIX-020-basic-to-gold-upgrade-pending`.
- Local Portal UI test URL: `http://localhost:64921/Chats`.
- External diagnostic stand: `https://platform-test.chatby.link`.
- External deployment is owner-controlled; request deployment before post-fix external E2E if platform-test still runs old code.

## Pre-Fix UI Evidence

Before changing production code, add `Portal.UiTests/FIX-020-basic-to-gold-upgrade-pending.cs` and run:

```powershell
dotnet test Portal.UiTests/Portal.UiTests.csproj --settings Portal.UiTests/portal-ui.local.runsettings --filter FullyQualifiedName~FIX_020_basic_to_gold_upgrade_pending
```

Optional external diagnostic:

```powershell
$env:PORTAL_UI_FIX020_BASE_URL="https://platform-test.chatby.link"
dotnet test Portal.UiTests/Portal.UiTests.csproj --settings Portal.UiTests/portal-ui.local.runsettings --filter FullyQualifiedName~FIX_020_basic_to_gold_upgrade_pending
```

Expected pre-fix result:
- fail or diagnostic trace showing Basic -> Gold creates/keeps `PaidUpgrade` pending and plan remains Basic with blocked Gold/plan actions.

Actual pre-fix result:
- 2026-05-24: `http://localhost:64921/Chats` was not reachable, then standard compose stack was started with:

```powershell
docker compose -f Util/docker-compose.yml up --build -d
```

- 2026-05-24: reran the UI filter after `/Chats` returned 200.
  Result: expected FAIL, 0 passed / 1 failed. The test processed a simulated
  `customer.subscription.updated(active)` for a pending Basic -> Gold
  `PaidUpgrade`, then `/Billing/Plans` still rendered no Gold `Active` label.
  Diagnostic artifact:
  `Portal.UiTests/TestResults/FIX-020-basic-to-gold-upgrade-pending/20260524-043428-Provider_confirmed_basic_to_gold_upgrade_renders_gold_as_current_plan`.
- First sandboxed browser attempt failed before Playwright startup with
  `TargetClosedException`; escalated retry reached the expected product failure.

## Backend Tests

Planned filter:

```powershell
dotnet test Portal.Tests/Portal.Tests.csproj --filter "FIX020|FB030|FIX017"
```

Expected coverage:
- Pending `PaidUpgrade` applies Gold on trusted provider confirmation.
- Active subscription webhook without matching paid-upgrade context does not grant wrong plan.
- Existing free-to-paid checkout and retry/downgrade boundaries remain green.

Actual backend result:
- Pre-fix backend trace (2026-05-24): ran
  `dotnet test Portal.Tests/Portal.Tests.csproj --filter "FIX020" --no-restore`
  before production-code changes.
  Result: expected FAIL, 1 failed / 2 passed. Failure showed active assignment
  stayed Basic (`PlanId=2`) instead of Gold (`PlanId=3`) after
  `customer.subscription.updated(active)` for matching `PaidUpgrade`.
- Post-fix targeted result (2026-05-24): ran
  `dotnet test Portal.Tests/Portal.Tests.csproj --filter "FIX020" --no-restore`.
  Result: PASS, 3 passed / 0 failed.
- Post-fix adjacent billing regression (2026-05-24): ran
  `dotnet test Portal.Tests/Portal.Tests.csproj --filter "FIX020|FB030|FIX017" --no-restore`.
  Result: PASS, 24 passed / 0 failed.

## Local Build

```powershell
dotnet build Portal/Portal.csproj
```

Actual build result:
- 2026-05-24: ran `dotnet build Portal/Portal.csproj --no-restore`.
  Result: PASS, 0 warnings / 0 errors.

## UI Test Flow

1. Check readiness:

```powershell
try { (Invoke-WebRequest -UseBasicParsing http://localhost:64921/Chats -TimeoutSec 5).StatusCode } catch { $_.Exception.Message }
```

2. If Portal is not running, start compose:

```powershell
docker compose -f Util/docker-compose.yml up --build -d
```

3. Wait for `/Chats` to respond.

4. Run:

```powershell
dotnet test Portal.UiTests/Portal.UiTests.csproj --settings Portal.UiTests/portal-ui.local.runsettings --filter FullyQualifiedName~FIX_020_basic_to_gold_upgrade_pending
```

5. If compose was started only for this test, stop it:

```powershell
docker compose -f Util/docker-compose.yml down
```

For platform-test:

```powershell
$env:PORTAL_UI_PAYMENT_USER_OVERRIDE="<test user>"
$env:PORTAL_UI_PASSWORD="<test password>"
dotnet test Portal.UiTests/Portal.UiTests.csproj --settings Portal.UiTests/portal-ui.local.runsettings --filter FullyQualifiedName~PlatformTest_FIX020_BasicToGoldUpgrade_CompletesAfterProviderConfirmation
```

## Post-Fix UI Evidence

Repeat the same UI filter after implementation. Expected result: pass.

Actual post-fix result:
- Local post-fix UI result (2026-05-24): ran
  `dotnet test Portal.UiTests/Portal.UiTests.csproj --settings Portal.UiTests/portal-ui.local.runsettings --filter FullyQualifiedName~FIX_020_basic_to_gold_upgrade_pending --no-restore`
  against the compose Portal at `http://localhost:64921`.
  Result: PASS, 1 passed / 0 failed. Diagnostic artifact:
  `Portal.UiTests/TestResults/FIX-020-basic-to-gold-upgrade-pending/20260524-043821-Provider_confirmed_basic_to_gold_upgrade_renders_gold_as_current_plan`.
- External platform-test post-fix result (2026-05-24): owner deployed the pushed
  `main` to `https://platform-test.chatby.link`, then the external diagnostic
  registered and owner-confirmed
  `artem.oganesyan+fix020-202605240502@gmail.com`. Ran:
  `dotnet test Portal.UiTests/Portal.UiTests.csproj --settings Portal.UiTests/portal-ui.local.runsettings --filter FullyQualifiedName~PlatformTest_FIX020_BasicToGoldUpgrade_CompletesAfterProviderConfirmation --no-build --no-restore`
  with `PORTAL_UI_PAYMENT_USER_OVERRIDE=artem.oganesyan+fix020-202605240502@gmail.com`.
  Result: PASS, 1 passed / 0 failed, duration 2m16s. The trace started from
  Free, completed Basic checkout through Stripe test checkout, then upgraded
  Basic -> Gold; poll 2 showed Gold `Active` and `Current plan`. Diagnostic
  artifact:
  `Portal.UiTests/TestResults/PaymentPlatformDiagnostics/20260524-050335-PlatformTest_FIX020_BasicToGoldUpgrade_CompletesAfterProviderConfirmation`.

## Risk / Observability Checks

- Confirm `customer.subscription.created` from initial Basic checkout does not apply unrelated Gold upgrade.
- Confirm `invoice.payment_failed` remains a failure/non-payment path.
- Confirm Debug Panel details remain sanitized and do not include secrets/raw Stripe payloads/card data.
- Confirm no changes under `Database/` and no changes to `Portal/Data/ApplicationDbContext.cs`.

Actual closeout checks:
- 2026-05-24: `Portal.UiTests/FIX-020-basic-to-gold-upgrade-pending.cs` uses
  `UiBrowserLauncher`; `rg "Chromium\.LaunchAsync" Portal.UiTests` shows direct
  launch calls only in `Portal.UiTests/UiBrowserLauncher.cs` and documentation.
- 2026-05-24: `git status --short Database Portal/Data/ApplicationDbContext.cs .env.example`
  returned no changes.
- 2026-05-24: stopped compose stack started only for FIX-020 UI tests with
  `docker compose -f Util/docker-compose.yml down`.
- Security/observability: production change adds no new Debug Panel fields, no
  raw Stripe payload logging and no secrets/card data; matching uses safe
  subscription/user/plan/price identifiers already present in billing records.
- Schema: no changes under `Database/` and no EF model changes.
- External closeout: completed on `platform-test.chatby.link`; no Debug Panel
  secret/raw Stripe/card data was captured in the diagnostic artifacts.

## Closeout

Do not close `FIX-020` in `docs/Bug-Backlog.md` until:
- pre-fix UI/backend evidence is recorded;
- backend tests pass or blocker is documented;
- `dotnet build Portal/Portal.csproj` passes;
- post-fix UI regression passes or deployment blocker is documented;
- risk/security/no-schema checks are complete;
- final commit `fix(FIX-020): basic-to-gold-upgrade-pending` is created on the dedicated branch.

Actual final commit:
- Local implementation commit created on dedicated branch
  `FIX-020-basic-to-gold-upgrade-pending`; final hash is reported in the
  handoff response. External verification was completed after owner deployment
  and recorded above.
