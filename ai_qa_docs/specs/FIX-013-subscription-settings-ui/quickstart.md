# Quickstart: Subscription settings UI cleanup

## Pre-fix UI evidence

- Date: 2026-05-22.
- Readiness check `http://localhost:64921/Chats`: initially unavailable; compose stack started with `docker compose -f Util/docker-compose.yml up --build -d`, then `/Chats` returned HTTP 200.
- Command: `dotnet test Portal.UiTests/Portal.UiTests.csproj --settings Portal.UiTests/portal-ui.local.runsettings --filter FullyQualifiedName~FIX_013_subscription_settings_ui`.
- Result: failed as expected, 0/1. First failing assertion: `Subscription link was not visible in the User Settings menu`; current UI only exposes `Billing Plans` as a sidebar item.
- Expected remaining defects captured by the same test after the first assertion is fixed: visible `Current billing`/`Checkout` panels, hidden active test plan rendered, and Free not marked current for a user without active assignment.
- Artifacts: standard xUnit console failure; no separate screenshot artifact created for this pre-fix run.

## Post-fix checks

- Date: 2026-05-22.
- Backend regression `dotnet test Portal.Tests/Portal.Tests.csproj --filter "FB030|FIX013|SettingsDbMapping"` - passed, 22/22.
- Build `dotnet build Portal/Portal.csproj` - passed. Final rerun after equal-height CSS showed existing nullable warnings in Identity/helper files and 0 errors.
- Compose stack rebuilt with `docker compose -f Util/docker-compose.yml up --build -d`; readiness check `http://localhost:64921/Chats` - passed, HTTP 200.
- UI regression `dotnet test Portal.UiTests/Portal.UiTests.csproj --settings Portal.UiTests/portal-ui.local.runsettings --filter FullyQualifiedName~FIX_013_subscription_settings_ui` - passed, 1/1. Final rerun includes owner follow-up assertion that visible subscription plan cards have equal rendered height on desktop layout.
- Adjacent local FB-030 UI regression `dotnet test Portal.UiTests/Portal.UiTests.csproj --settings Portal.UiTests/portal-ui.local.runsettings --filter FullyQualifiedName~Portal.UiTests.FB030_SelfServiceCheckout` - passed, 2/2; rerun after equal-height CSS also passed, 2/2.
- Broad `Feature=FB030` UI filter was not used for closeout because the working tree contains an untracked external `PaymentPlatformCheckoutDiagnostics.cs` test that targets `https://platform-test.chatby.link`; owner confirmed that stand must be updated before platform-test verification.
- Compose stack stop, started by this workflow - completed with `docker compose -f Util/docker-compose.yml down`.
- Browser launch contract check: `rg -n "Chromium\.LaunchAsync" Portal.UiTests/FIX-013-subscription-settings-ui.cs Portal.UiTests/FB-030-self-service-checkout.cs Portal.UiTests/UiBrowserLauncher.cs` shows direct launch only in `UiBrowserLauncher`.
- Database/config check: schema change limited to `Plans.IsVisible`; no new env variables or secrets.
- Final implementation commit: created in dedicated branch with message `fix(FIX-013): subscription-settings-ui`.

## Commands

1. Check readiness: `http://localhost:64921/Chats`.
2. If unavailable, run `docker compose -f Util/docker-compose.yml up --build -d`.
3. Run UI test: `dotnet test Portal.UiTests/Portal.UiTests.csproj --settings Portal.UiTests/portal-ui.local.runsettings --filter FullyQualifiedName~FIX_013_subscription_settings_ui`.
4. Run backend tests: `dotnet test Portal.Tests/Portal.Tests.csproj --filter "FB030|FIX013|SettingsDbMapping"`.
5. Run build: `dotnet build Portal/Portal.csproj`.
6. Stop compose only if this workflow started it.

## Database and config

- Schema change: add `dbo.Plans.IsVisible bit not null default 1`.
- Seed/backfill: only `Free`, `Basic`, `Gold` visible; all other plans hidden.
- `.env.example`: not applicable.
