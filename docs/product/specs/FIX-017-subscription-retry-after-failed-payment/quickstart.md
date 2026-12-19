# Quickstart: Subscription retry after failed payment

## Preconditions

- Branch: `FIX-017-subscription-retry-after-failed-payment`.
- Active spec directory: `specs/FIX-017-subscription-retry-after-failed-payment`.
- Portal UI test URL: `http://localhost:64921/Chats`.
- UI tests require a running Portal with test DB access and checkout configuration sufficient for `Subscription` action buttons.

## Pre-Fix UI Evidence

Before changing production code, add `Portal.UiTests/FIX-017-subscription-retry-after-failed-payment.cs` and run:

```powershell
dotnet test Portal.UiTests/Portal.UiTests.csproj --settings Portal.UiTests/portal-ui.local.runsettings --filter FullyQualifiedName~FIX_017_subscription_retry_after_failed_payment
```

Expected pre-fix result:
- fail or diagnostic trace showing a retryable `FreeToPaidCheckout` pending intent keeps the target plan action disabled.

Actual pre-fix result:
- 2026-05-24: `http://localhost:64921/Chats` locally not reachable.
- Attempted local `dotnet run --project Portal/Portal.csproj --no-launch-profile` with test-only billing env. Sandbox blocked default NuGet config access; escalated run timed out while trying to host Portal.
- Owner confirmed local verification is not available in this context and will deploy/run app separately if UI test is needed.
- UI test scaffold exists at `Portal.UiTests/FIX-017-subscription-retry-after-failed-payment.cs`; pre-fix browser trace remains blocked until Portal is running at `http://localhost:64921` with checkout-enabled test config.
- Backend pre-fix trace below captured the same blocking condition before production-code changes.

## Backend Tests

Planned filter:

```powershell
dotnet test Portal.Tests/Portal.Tests.csproj --filter "FIX017|FB030"
```

Expected coverage:
- Catalog does not block plan card action for retryable free-to-paid pending intent.
- `StartAsync` supersedes retryable free-to-paid intents and creates a new checkout attempt.
- `ScheduledDowngrade` remains blocking.
- Unpaid checkout session webhook marks the intent as `Failed`.

Actual backend result:
- Pre-fix backend trace (2026-05-24): ran `dotnet test Portal.Tests/Portal.Tests.csproj --filter "FIX017"` before production-code changes.
  Result: expected FAIL, 3 failed / 1 passed. Failures showed paid plan action disabled by retryable pending intent, `StartAsync` rejecting retry, and unpaid checkout session leaving intent `PendingConfirmation`.
- Post-fix targeted result (2026-05-24): ran `dotnet test Portal.Tests/Portal.Tests.csproj --filter "FIX017"`.
  Result: PASS, 4 passed / 0 failed.
- Post-fix adjacent billing regression (2026-05-24): ran `dotnet test Portal.Tests/Portal.Tests.csproj --filter "FIX017|FB030"`.
  Result: PASS, 18 passed / 0 failed.
- Post-fix adjacent billing/debug regression (2026-05-24): ran `dotnet test Portal.Tests/Portal.Tests.csproj --filter "FIX014|FIX017|FB030"`.
  Result: PASS, 25 passed / 0 failed.

## Local Build

```powershell
dotnet build Portal/Portal.csproj
```

Actual build result:
- 2026-05-24: ran `dotnet build Portal/Portal.csproj`.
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
dotnet test Portal.UiTests/Portal.UiTests.csproj --settings Portal.UiTests/portal-ui.local.runsettings --filter FullyQualifiedName~FIX_017_subscription_retry_after_failed_payment
```

5. If compose was started only for this test, stop it:

```powershell
docker compose -f Util/docker-compose.yml down
```

If compose cannot provide checkout availability for this specific UI test, local fallback is allowed by project instructions:

```powershell
ASPNETCORE_URLS=http://localhost:64921 ASPNETCORE_ENVIRONMENT=Development dotnet run --project Portal/Portal.csproj --no-launch-profile
```

with safe test-only billing secret environment values set for the temporary process.

## Post-Fix UI Evidence

Repeat the same UI filter after implementation. Expected result: pass.

Actual post-fix result:
- 2026-05-24: owner confirmed the fix was verified by test on a running Portal instance.
- Local UI execution in this Codex context remained unavailable, but the post-fix UI gate is owner-confirmed as passed.

## Risk / Observability Checks

- Confirm `ScheduledDowngrade` and paid subscription changes are not treated as retryable.
- Confirm Debug Panel details remain sanitized and do not include secrets/raw Stripe payloads.
- Confirm old retryable intents are not deleted, only status-transitioned.
- Confirm no changes under `Database/` and no changes to `Portal/Data/ApplicationDbContext.cs`.

Actual closeout checks:
- 2026-05-24: `Portal.UiTests/FIX-017-subscription-retry-after-failed-payment.cs` uses `UiBrowserLauncher` and contains no direct `Chromium.LaunchAsync`.
- 2026-05-24: `git status --short Database Portal/Data/ApplicationDbContext.cs .env.example` returned no changes.
- 2026-05-24: no running `Portal` process remained after stopping the temporary process created during the local UI attempt.
- Security/observability: new details/logs use intent ids/status/provider mode only; no Stripe secrets/raw payloads or additional PII are added.
- Risk status: `ScheduledDowngrade` remains blocking by backend regression. Retry is limited to free-to-paid checkout statuses `Created`, `Redirected`, `PendingConfirmation`. Full late-webhook/payment reconciliation remains residual `FB-037` scope.

## Closeout

Do not close `FIX-017` in `docs/Bug-Backlog.md` until:
- pre-fix UI evidence is recorded;
- backend tests pass or blocker is documented;
- `dotnet build Portal/Portal.csproj` passes;
- post-fix UI regression passes or blocker is documented;
- risk/security/no-schema checks are complete;
- final commit `fix(FIX-017): subscription-retry-after-failed-payment` is created on the dedicated branch.

Actual final commit:
- Implementation commit: `b6f99c2 fix(FIX-017): subscription-retry-after-failed-payment`.
- Closeout commit: `b170e68 docs(FIX-017): close subscription retry bug` before trace amend; final amended hash is reported in the final response.
