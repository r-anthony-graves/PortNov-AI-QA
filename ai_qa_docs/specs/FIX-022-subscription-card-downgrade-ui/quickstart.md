# Quickstart: Subscription card downgrade UI labels and actions

## Preconditions

- Branch: `FIX-022-subscription-card-downgrade-ui`.
- Active spec directory: `specs/FIX-022-subscription-card-downgrade-ui`.
- Local Portal UI test URL: `http://localhost:64921/Chats`.

## Pre-Fix UI Evidence

Before changing production code, add `Portal.UiTests/FIX-022-subscription-card-downgrade-ui.cs` and run:

```powershell
dotnet test Portal.UiTests/Portal.UiTests.csproj --settings Portal.UiTests/portal-ui.local.runsettings --filter FullyQualifiedName~FIX_022_subscription_card_downgrade_ui
```

Expected pre-fix result:
- fail or diagnostic trace showing scheduled Gold -> Basic still marks Gold as `Active`, renders cancellation under button, uses old action labels, and Free renders a button.

Actual pre-fix result:
- Failed as expected on 2026-05-24 with old UI: Basic did not have the new
  `fix022-plan-status-label` `Active` marker after scheduled Gold -> Basic.
- Artifact:
  `Portal.UiTests/TestResults/FIX-022-subscription-card-downgrade-ui/20260524-185557-Scheduled_downgrades_render_target_plan_active_and_source_warning_label`.

## Backend Tests

Planned filter:

```powershell
dotnet test Portal.Tests/Portal.Tests.csproj --filter "FIX022|FIX021|FB030" --no-restore
```

Expected coverage:
- Scheduled Gold -> Basic target Basic is presentation-active; outgoing Gold has warning cancellation label.
- Scheduled Basic -> Free target Free is presentation-active; outgoing Basic has warning cancellation label.
- Free card has no action button.
- Paid action labels are only `Subscribe` and `Cancel Subscription`.
- Existing FIX-021/FB-030 billing flow remains green.

Actual backend result:
- `dotnet test Portal.Tests/Portal.Tests.csproj --filter "Feature=FIX022"`:
  Passed 3/3.
- `dotnet test Portal.Tests/Portal.Tests.csproj --filter "FullyQualifiedName~Billing"`:
  Passed 75/75.

## Local Build

```powershell
dotnet build Portal/Portal.csproj --no-restore
```

Actual build result:
- `dotnet build Portal/Portal.csproj --no-restore -v minimal`: Passed.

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
dotnet test Portal.UiTests/Portal.UiTests.csproj --settings Portal.UiTests/portal-ui.local.runsettings --filter FullyQualifiedName~FIX_022_subscription_card_downgrade_ui
```

5. If compose was started only for this test, stop it:

```powershell
docker compose -f Util/docker-compose.yml down
```

## Post-Fix UI Evidence

Repeat the same UI filter after implementation. Expected result: pass.

Actual post-fix result:
- `dotnet test Portal.UiTests/Portal.UiTests.csproj --settings Portal.UiTests/portal-ui.local.runsettings --filter "Feature=FIX022"`:
  Passed 1/1.
- `dotnet test Portal.UiTests/Portal.UiTests.csproj --settings Portal.UiTests/portal-ui.local.runsettings --filter "Feature=FIX021|Feature=FIX022"`:
  Passed 2/2.
- Additional local Subscription UI checks:
  - `FullyQualifiedName~FIX_020_basic_to_gold_upgrade_pending`: Passed 1/1.
  - `Feature=FIX013|Feature=FIX014`: Passed 3/3.
- Artifact:
  `Portal.UiTests/TestResults/FIX-022-subscription-card-downgrade-ui/20260524-190453-Scheduled_downgrades_render_target_plan_active_and_source_warning_label`.

## Risk / Observability Checks

- Confirm Stripe integration, webhook processing and intent status transitions remain unchanged.
- Confirm target `Active` is presentation-only and does not apply entitlements early.
- Confirm Debug Panel details remain sanitized and do not include secrets/raw Stripe payloads/card data.
- Confirm no changes under `Database/` and no changes to `Portal/Data/ApplicationDbContext.cs`.

Actual closeout checks:
- Stripe integration code, webhook handlers and intent status transitions were not changed.
- No `Database/` changes, no `Portal/Data/ApplicationDbContext.cs` changes, and
  `Get-ChildItem -Recurse -Directory -Filter Migrations` returned no entries.
- Security-sensitive controller/auth/config files were not changed.
- UI test uses `UiBrowserLauncher`; no direct `Chromium.LaunchAsync` was added.

## Closeout

Do not close `FIX-022` in `docs/Bug-Backlog.md` until:
- pre-fix UI/backend evidence is recorded;
- backend tests pass or blocker is documented;
- `dotnet build Portal/Portal.csproj` passes;
- post-fix UI regression passes;
- risk/security/no-schema checks are complete;
- final commit `fix(FIX-022): subscription-card-downgrade-ui` is created on the dedicated branch.

Actual final commit:
- Included in closeout commit `fix(FIX-022): subscription-card-downgrade-ui`.
