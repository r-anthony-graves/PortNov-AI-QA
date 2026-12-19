# Quickstart: Scheduled subscription cancellation blocks plan selection

## Preconditions

- Branch: `FIX-021-subscription-cancel-scheduled`.
- Active spec directory: `specs/FIX-021-subscription-cancel-scheduled`.
- Local Portal UI test URL: `http://localhost:64921/Chats`.
- External diagnostic stand: `https://platform-test.chatby.link`.
- External deployment is owner-controlled; request deployment before post-fix external E2E if platform-test still runs old code.

## Pre-Fix UI Evidence

Before changing production code, add `Portal.UiTests/FIX-021-subscription-cancel-scheduled.cs` and run:

```powershell
dotnet test Portal.UiTests/Portal.UiTests.csproj --settings Portal.UiTests/portal-ui.local.runsettings --filter FullyQualifiedName~FIX_021_subscription_cancel_scheduled
```

Optional external diagnostic:

```powershell
$env:PORTAL_UI_FIX021_BASE_URL="https://platform-test.chatby.link"
dotnet test Portal.UiTests/Portal.UiTests.csproj --settings Portal.UiTests/portal-ui.local.runsettings --filter FullyQualifiedName~FIX_021_subscription_cancel_scheduled
```

Expected pre-fix result:
- fail or diagnostic trace showing paid -> Free scheduled cancellation lacks `Cancels on <Date>` and blocks Gold selection with `pendingBillingChange`.

Actual pre-fix result:
- 2026-05-24: `http://localhost:64921/Chats` was not reachable, then standard
  compose stack was started with:

```powershell
docker compose -f Util/docker-compose.yml up --build -d
```

- 2026-05-24: reran the UI filter after `/Chats` returned 200.
  First sandboxed browser attempt failed before Playwright startup with
  `TargetClosedException`; escalated retry reached the expected product failure.
  Result: expected FAIL, 0 passed / 1 failed. The seeded Basic subscription had
  `CancelAtPeriodEnd=true` and period end `2026-06-18`, but `/Billing/Plans`
  rendered no `Cancels on Jun 18, 2026` label under `Current plan`. Diagnostic
  artifact:
  `Portal.UiTests/TestResults/FIX-021-subscription-cancel-scheduled/20260524-052431-Scheduled_paid_to_free_cancellation_shows_date_and_keeps_gold_selectable`.
- Continuation pre-fix backend trace (2026-05-24): after owner reported missing
  orange labels for Basic -> Free and Gold -> Basic, updated FIX-021 backend
  tests to model post-webhook target-plan subscription state and ran:

```powershell
dotnet test Portal.Tests/Portal.Tests.csproj --filter "FIX021" --no-restore
```

  Result: expected FAIL, 2 passed / 2 failed. Both new assertions found
  `ScheduledCancellationLabel` was `<null>` for current Basic after Basic ->
  Free and current Gold after Gold -> Basic, because the subscription row
  pointed at the target plan while the active assignment remained on the current
  paid plan until period end.
- Continuation pre-fix UI trace (2026-05-24): rebuilt/started compose, verified
  `/Chats` returned 200, then ran the updated UI filter. The first sandboxed
  browser attempt failed before Playwright startup with `TargetClosedException`;
  escalated retry reached the expected product failure:

```powershell
dotnet test Portal.UiTests/Portal.UiTests.csproj --settings Portal.UiTests/portal-ui.local.runsettings --filter FullyQualifiedName~FIX_021_subscription_cancel_scheduled --no-restore
```

  Result: expected FAIL, 0 passed / 1 failed. The Basic -> Free post-webhook
  seeded state rendered no `Cancels on Jun 18, 2026` element under `Current
  plan`. Diagnostic artifact:
  `Portal.UiTests/TestResults/FIX-021-subscription-cancel-scheduled/20260524-180645-Scheduled_paid_downgrades_show_current_plan_end_date`.

## Backend Tests

Planned filter:

```powershell
dotnet test Portal.Tests/Portal.Tests.csproj --filter "FIX021|FB030|FIX020|FIX017"
```

Expected coverage:
- Scheduled paid-to-Free cancellation exposes current plan cancellation date.
- Scheduled paid-to-Free cancellation does not block Gold selection.
- Existing free-to-paid checkout, paid upgrade and payment failure boundaries remain green.

Actual backend result:
- Pre-fix backend trace (2026-05-24): ran
  `dotnet test Portal.Tests/Portal.Tests.csproj --filter "FIX021" --no-restore`
  before production-code changes.
  Result: expected FAIL, 0 passed / 2 failed. Failures showed Gold
  `CanStartCheckout=false` and `StartAsync` returned failure instead of starting
  the paid Stripe subscription change because the scheduled paid-to-Free
  downgrade was treated as a blocking pending intent.
- Post-fix targeted result (2026-05-24): ran
  `dotnet test Portal.Tests/Portal.Tests.csproj --filter "FIX021" --no-restore`.
  Result: PASS, 2 passed / 0 failed.
- Post-fix adjacent billing regression (2026-05-24): ran
  `dotnet test Portal.Tests/Portal.Tests.csproj --filter "FIX021|FB030|FIX020|FIX017" --no-restore`.
  Result: PASS, 26 passed / 0 failed.
- Continuation post-fix targeted result (2026-05-24): ran
  `dotnet test Portal.Tests/Portal.Tests.csproj --filter "FIX021" --no-restore`.
  Result: PASS, 4 passed / 0 failed.
- Continuation adjacent billing regression (2026-05-24): ran
  `dotnet test Portal.Tests/Portal.Tests.csproj --filter "FIX021|FB030|FIX020|FIX017" --no-restore`.
  Result: PASS, 28 passed / 0 failed.

## Local Build

```powershell
dotnet build Portal/Portal.csproj
```

Actual build result:
- 2026-05-24: ran `dotnet build Portal/Portal.csproj --no-restore`.
  Result: PASS, 0 warnings / 0 errors.
- Continuation build result (2026-05-24): ran
  `dotnet build Portal/Portal.csproj --no-restore`.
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
dotnet test Portal.UiTests/Portal.UiTests.csproj --settings Portal.UiTests/portal-ui.local.runsettings --filter FullyQualifiedName~FIX_021_subscription_cancel_scheduled
```

5. If compose was started only for this test, stop it:

```powershell
docker compose -f Util/docker-compose.yml down
```

For platform-test after owner deployment:

```powershell
$env:PORTAL_UI_FIX021_BASE_URL="https://platform-test.chatby.link"
dotnet test Portal.UiTests/Portal.UiTests.csproj --settings Portal.UiTests/portal-ui.local.runsettings --filter FullyQualifiedName~PlatformTest_FIX021_SubscriptionCancellation_AllowsGoldSelection
```

## Post-Fix UI Evidence

Repeat the same UI filter after implementation. Expected result: pass.

Actual post-fix result:
- Local post-fix UI result (2026-05-24): rebuilt the compose Portal with
  `docker compose -f Util/docker-compose.yml up --build -d`, waited for
  `/Chats` to return 200, then ran
  `dotnet test Portal.UiTests/Portal.UiTests.csproj --settings Portal.UiTests/portal-ui.local.runsettings --filter FullyQualifiedName~FIX_021_subscription_cancel_scheduled --no-restore`
  against `http://localhost:64921`.
  Result: PASS, 1 passed / 0 failed. The Basic current plan card rendered
  `Cancels on Jun 18, 2026` under `Current plan`, and the Gold card exposed
  enabled `Select plan`. Diagnostic artifact:
  `Portal.UiTests/TestResults/FIX-021-subscription-cancel-scheduled/20260524-053000-Scheduled_paid_to_free_cancellation_shows_date_and_keeps_gold_selectable`.
- External platform-test post-fix result: pending owner deployment of
  `FIX-021-subscription-cancel-scheduled` to `https://platform-test.chatby.link`.
- Continuation local post-fix UI result (2026-05-24): rebuilt the compose Portal
  with `docker compose -f Util/docker-compose.yml up --build -d`, waited for
  `/Chats` to return 200, then ran the updated UI filter against
  `http://localhost:64921`:

```powershell
dotnet test Portal.UiTests/Portal.UiTests.csproj --settings Portal.UiTests/portal-ui.local.runsettings --filter FullyQualifiedName~FIX_021_subscription_cancel_scheduled --no-restore
```

  Result: PASS, 1 passed / 0 failed. The Basic current card rendered `Cancels on
  Jun 18, 2026` after Basic -> Free, Gold remained selectable in that state, and
  the Gold current card rendered `Cancels on Jun 18, 2026` after Gold -> Basic.
  Diagnostic artifact:
  `Portal.UiTests/TestResults/FIX-021-subscription-cancel-scheduled/20260524-181049-Scheduled_paid_downgrades_show_current_plan_end_date`.

## Risk / Observability Checks

- Confirm scheduled cancellation to Free does not become a broad bypass for true unresolved pending provider confirmations.
- Confirm selecting Gold uses existing standard Stripe flow and does not create duplicate/conflicting Free cancellation state.
- Confirm Debug Panel details remain sanitized and do not include secrets/raw Stripe payloads/card data.
- Confirm no changes under `Database/` and no changes to `Portal/Data/ApplicationDbContext.cs`.

Actual closeout checks:
- 2026-05-24: `Portal.UiTests/FIX-021-subscription-cancel-scheduled.cs` uses
  `UiBrowserLauncher`; `rg "Chromium\.LaunchAsync" Portal.UiTests` shows direct
  launch calls only in `Portal.UiTests/UiBrowserLauncher.cs` and documentation.
- 2026-05-24: `git status --short -- Database Portal/Data/ApplicationDbContext.cs .env.example Portal/.env.example`
  returned no changes.
- 2026-05-24: stopped compose stack started only for FIX-021 UI tests with
  `docker compose -f Util/docker-compose.yml down`.
- Security/observability: production change adds no new raw provider payload
  logging, no secrets/card data, and suppresses misleading `pendingBillingChange`
  Debug Panel warning for the confirmed scheduled paid-to-Free cancellation
  while preserving true pending-provider blockers.
- Schema: no changes under `Database/` and no EF model changes.
- External closeout: blocked until owner deploys this branch to
  `platform-test.chatby.link`.
- Continuation no-schema check (2026-05-24):
  `git status --short -- Database Portal/Data/ApplicationDbContext.cs .env.example Portal/.env.example`
  returned no changes.
- Continuation browser-launch check (2026-05-24): `rg "Chromium\.LaunchAsync"
  Portal.UiTests` shows direct launch calls only in
  `Portal.UiTests/UiBrowserLauncher.cs` and documentation; the updated FIX-021
  UI test still uses `UiBrowserLauncher`.
- Continuation security/observability check: the production change reads
  existing scheduled intent metadata for the current assignment, adds no raw
  Stripe payload logging, no secrets/card data, no Database/EF changes, and
  avoids classifying confirmed scheduled period-end downgrades as unresolved
  pending provider changes in the Debug Panel.
- Continuation compose cleanup (2026-05-24): stopped the compose stack started
  only for FIX-021 UI tests with
  `docker compose -f Util/docker-compose.yml down`.

## Closeout

Do not close `FIX-021` in `docs/Bug-Backlog.md` until:
- pre-fix UI/backend evidence is recorded;
- backend tests pass or blocker is documented;
- `dotnet build Portal/Portal.csproj` passes;
- post-fix UI regression passes or deployment blocker is documented;
- risk/security/no-schema checks are complete;
- final commit `fix(FIX-021): subscription-cancel-scheduled` is created on the dedicated branch.

Actual final commit:
- Local implementation commit created on dedicated branch
  `FIX-021-subscription-cancel-scheduled`: `61a8df3`.
- External closeout commit remains pending until owner deploys this branch to
  `platform-test.chatby.link` and the external UI diagnostic is recorded.
- Continuation implementation commit for Basic -> Free and Gold -> Basic label
  regression created on dedicated branch
  `FIX-021-subscription-cancel-scheduled`: `cc09f59`.
