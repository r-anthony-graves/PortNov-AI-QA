# Quickstart: Subscription debug messages cleanup

## Preconditions

- Branch: `FIX-014-subscription-debug-messages`.
- Active spec directory: `specs/FIX-014-subscription-debug-messages`.
- Portal UI test URL: `http://localhost:64921/Chats`.
- Debug Panel access for local UI checks uses existing `ServiceDebugPanel__LoginPattern`; no new env variables are introduced.

## Pre-Fix UI Evidence

Before changing production code, add `Portal.UiTests/FIX-014-subscription-debug-messages.cs` and run:

```powershell
dotnet test Portal.UiTests/Portal.UiTests.csproj --settings Portal.UiTests/portal-ui.local.runsettings --filter FullyQualifiedName~FIX_014_subscription_debug_messages
```

Expected pre-fix result:
- fail or diagnostic trace showing `Checkout required`, under-button `.help-block` / `Current plan` duplicate, missing green current border, or missing per-account Debug Panel webhook message.

Record the actual command result, date and diagnostic artifact path here during implementation.

Actual pre-fix result (2026-05-22):
- Started Portal/ChatWebApp via `docker compose -f Util/docker-compose.yml up --build -d` because `http://localhost:64921/Chats` was not initially reachable.
- Ran `dotnet test Portal.UiTests/Portal.UiTests.csproj --settings Portal.UiTests/portal-ui.local.runsettings --filter FullyQualifiedName~FIX_014_subscription_debug_messages`.
- Result: expected FAIL, 2 failed / 0 passed. Both tests failed on visible customer-facing `Checkout required` outside the Debug Panel.
- Artifacts:
  - `Portal.UiTests/TestResults/FIX-014-subscription-debug-messages/20260523-001559-Subscription_cards_are_clean_on_desktop_and_mobile`
  - `Portal.UiTests/TestResults/FIX-014-subscription-debug-messages/20260523-001611-Pending_billing_change_message_stays_out_of_customer_ui`

## Local Build

```powershell
dotnet build Portal/Portal.csproj
```

Actual build result (2026-05-22):
- Ran `dotnet build Portal/Portal.csproj`.
- Result: PASS, 0 warnings / 0 errors.

## Backend Tests

Planned filter:

```powershell
dotnet test Portal.Tests/Portal.Tests.csproj --filter "FB030|FIX014|StripeWebhook|BillingLoggingSafety"
```

Expected coverage:
- Subscription card model/view behavior hides forbidden customer-facing diagnostics.
- `Subscription` debug messages are emitted for pending change, missing price mapping and checkout unavailable.
- Stripe webhook mapped event emits safe account-scoped Debug Panel message.
- Stripe webhook unmapped/invalid paths do not leak to arbitrary Debug Panel users.
- Debug message details do not contain Stripe raw payload, signature, webhook secret, secret key or unrelated PII.

Actual backend result (2026-05-22):
- Ran `dotnet test Portal.Tests/Portal.Tests.csproj --filter "FB030|FIX014|StripeWebhook|BillingLoggingSafety"`.
- Result: PASS, 34 passed / 0 failed.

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
dotnet test Portal.UiTests/Portal.UiTests.csproj --settings Portal.UiTests/portal-ui.local.runsettings --filter FullyQualifiedName~FIX_014_subscription_debug_messages
```

5. If compose was started only for this test, stop it:

```powershell
docker compose -f Util/docker-compose.yml down
```

## Post-Fix UI Evidence

Repeat the same UI filter after implementation. Expected result: pass.

Actual post-fix result (2026-05-22):
- Rebuilt Portal/ChatWebApp via `docker compose -f Util/docker-compose.yml up --build -d`.
- Verified `http://localhost:64921/Chats` returned HTTP 200.
- Ran `dotnet test Portal.UiTests/Portal.UiTests.csproj --settings Portal.UiTests/portal-ui.local.runsettings --filter FullyQualifiedName~FIX_014_subscription_debug_messages`.
- Result: PASS, 2 passed / 0 failed.

Actual follow-up label result (2026-05-22):
- Header badge for the current plan is `Active`.
- Non-current card header change labels `Upgrade`, `Downgrade at period end` and `Move to free at period end` are no longer rendered.
- Ran `dotnet test Portal.Tests/Portal.Tests.csproj --filter "FIX014"`: PASS, 7 passed / 0 failed.
- Ran `dotnet build Portal/Portal.csproj`: PASS.
- Ran UI filter `FullyQualifiedName~FIX_014_subscription_debug_messages|FullyQualifiedName~FB030_SelfServiceCheckout|FullyQualifiedName~FIX013_SubscriptionSettingsUi`: 4 passed / 1 failed due FB-030 seed concurrency. Reran `Portal.UiTests.FB030_SelfServiceCheckout.FB030_DowngradeAction_UsesConfirmationAndMobileHasNoOverflow` alone: PASS, 1 passed / 0 failed.

Post-fix assertions:
- current plan card has green border on desktop/mobile;
- `Checkout required` is absent from card headers;
- forbidden technical strings are absent outside Debug Panel;
- plan action area has no separate under-button help/status text;
- Debug Panel receives sanitized Subscription and mapped Stripe webhook messages when enabled.

Stripe webhook Debug Panel UI note:
- The webhook panel smoke path is covered at backend/live-sink level by `FIX014_Stripe_webhook_mapped_event_uses_service_debug_sink_live_path`; no browser webhook smoke was added because a stable local webhook UI trace would require server-side event injection while the browser session is open.

## Database / Configuration Checks

- Confirm no changes under `Database/`.
- Confirm no changes to `Portal/Data/ApplicationDbContext.cs`.
- Confirm no new `.env.example` variables are required.
- Confirm existing `ServiceDebugPanel__LoginPattern` remains the only debug access setting.

Actual closeout checks (2026-05-22):
- UI screenshot/DOM evidence captured by post-fix UI test:
  - `Portal.UiTests/TestResults/FIX-014-subscription-debug-messages/20260523-002647-Subscription_cards_are_clean_on_desktop_and_mobile`
  - `Portal.UiTests/TestResults/FIX-014-subscription-debug-messages/20260523-002653-Pending_billing_change_message_stays_out_of_customer_ui`
- UI conventions / UILib: kept existing `ibox` card layout, Bootstrap button/form pattern, Font Awesome action icons, antiforgery form and confirmation dialog attributes; did not add notification/toast UI for internal diagnostics.
- Observability/security: `Subscription` and `Stripe Webhook` messages use existing runtime-only `IServiceDebugMessageSink`; backend tests verify account scoping, live notifier path, safe details and no arbitrary routing for unmapped/invalid webhook events.
- Database/config: `git status --short Database Portal/Data/ApplicationDbContext.cs .env.example` returned no changes; `ServiceDebugPanel__LoginPattern` remains the existing debug access setting.
- Playwright launch contract: `Portal.UiTests/FIX-014-subscription-debug-messages.cs` has no direct `Chromium.LaunchAsync` calls and uses `UiBrowserLauncher`.

## Closeout

Do not close `FIX-014` in `docs/Bug-Backlog.md` until:
- pre-fix UI evidence is recorded;
- backend tests pass or blocker is documented;
- `dotnet build Portal/Portal.csproj` passes;
- post-fix UI regression passes or blocker is documented;
- security/no-secret diagnostic checks pass;
- final commit `fix(FIX-014): subscription-debug-messages` is created on `FIX-014-subscription-debug-messages`.

Actual final commit:
- `fix(FIX-014): subscription-debug-messages` created. Exact final hash is reported in the final response because adding this closeout line and amending the commit changes the commit hash.
