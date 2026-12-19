# Quickstart: FIX-028 Restore plan card seed data

## Verification Commands

```powershell
dotnet test Portal.UiTests/Portal.UiTests.csproj --settings Portal.UiTests/portal-ui.local.runsettings --filter FullyQualifiedName~FIX_028_restore_plan_card_seed
dotnet test Portal.Tests/Portal.Tests.csproj --filter "FB042|FIX028|PlanRenameSeed|PlanLimitReader" -p:StaticWebAssetsEnabled=false
dotnet build Portal/Portal.csproj --no-restore
dotnet build Portal.UiTests/Portal.UiTests.csproj --no-restore
dotnet test Portal.UiTests/Portal.UiTests.csproj --settings Portal.UiTests/portal-ui.local.runsettings --filter FullyQualifiedName~FB_042_rename_plan_tiers
```

For browser-backed UI checks:

1. Check `http://localhost:64921/Chats`.
2. If unavailable, run `docker compose -f Util/docker-compose.yml up --build -d`.
3. Stop compose with `docker compose -f Util/docker-compose.yml down` if it was started only for tests.

## Expected Database State

Provider settings seed:

- inserts missing default rows;
- does not overwrite existing active `ProviderSettings.Value`;
- does not reset `StripeBilling.Enabled` or `StripeBilling.CheckoutEnabled` to `false`.

Plan data seed:

- visible active plans are `Free`, `Pro`, `Business`;
- each plan has six canonical limits: `MonthlyMessages`, `ActiveChats`, `MonthlyChatLinkSends`, `MonthlySmsMessages`, `CampaignContacts`, `CampaignParallelThreads`;
- canonical values are `Free`: 250 monthly messages, 3 active chats, 10 monthly chat-link sends, 0 monthly SMS messages, 5 campaign contacts, 1 campaign parallel thread; `Pro`: 3000 monthly messages, 10 active chats, 50 monthly chat-link sends, 50 monthly SMS messages, 300 campaign contacts, 5 campaign parallel threads; `Business`: 25000 monthly messages, 50 active chats, unlimited monthly chat-link sends (`2147483647` in DB), 200 monthly SMS messages, 1500 campaign contacts, 20 campaign parallel threads;
- capabilities use canonical runtime keys and render as owner-requested labels/order: Free includes `Chat History` and `Chat Events Email Notifications`; Pro additionally includes `Attachments`, `Dialog Export (CSV, JSON, XLSX)`, `Chat Events Webhooks`, and `SMS Messages`; Business additionally includes `Personalized Chat Links` and `Chat Branding`;
- Free price renders as `$0`;
- plan card titles are larger and color-coded: Free red, Pro yellow, Business green;
- hidden legacy `Basic`/`Gold` rows do not block canonical limit repair.

## Actual Results

- Pre-fix UI test: `dotnet test Portal.UiTests/Portal.UiTests.csproj --settings Portal.UiTests/portal-ui.local.runsettings --filter FullyQualifiedName~FIX_028_restore_plan_card_seed` failed as expected, 22/22 failing diagnostics. Failures covered destructive FB-042 provider-setting seed, dummy price overwrite, partial limit matrix, provider setting value overwrite in post-deploy SQL, and over-broad conflict handling.
- Post-fix UI diagnostics: same FIX-028 filter passed, 22/22.
- Backend tests: `dotnet test Portal.Tests/Portal.Tests.csproj --filter "FB042|FIX028|PlanRenameSeed" -p:StaticWebAssetsEnabled=false` passed, 9/9.
- Build: `dotnet build Portal/Portal.csproj --no-restore` passed; `dotnet build Portal.UiTests/Portal.UiTests.csproj --no-restore` passed.
- UI regression: `/Chats` was initially unavailable; `docker compose -f Util/docker-compose.yml up --build -d` started Portal/ChatWebApp, `/Chats` returned HTTP 200, and `dotnet test Portal.UiTests/Portal.UiTests.csproj --settings Portal.UiTests/portal-ui.local.runsettings --filter FullyQualifiedName~FB_042_rename_plan_tiers` passed, 3/3, including rendered canonical limits assertion. Compose was stopped with `docker compose -f Util/docker-compose.yml down`.
- Local DB repair: after the old seed damage was identified, a temporary EF-based repair test was run once and then removed from source. It restored active `StripeBilling.Enabled=true`, `StripeBilling.CheckoutEnabled=true`, `StripeBilling.TestMode=true` in the local dev DB from `portal-ui.local.runsettings`, and executed the same dummy `fb042_%` price-id repair logic now present in `SeedSettings.sql`. No secret values were printed.
- Notes: `sqlcmd` local diagnostics were blocked by local ODBC encryption negotiation; PowerShell direct `Microsoft.Data.SqlClient` diagnostics hit assembly initialization issues. EF-based Portal.UiTests access to the same DB succeeded and was used for the repair.
- Continuation 2026-06-03: restored the approved canonical limits matrix to seed data, backend fixtures and docs: `Free` 250/3/10/0/5/1, `Pro` 3000/10/50/50/300/5, `Business` 25000/50/unlimited/200/1500/20. `Business.MonthlyChatLinkSends` is stored as `2147483647` in DB so the billing catalog renders it as `Unlimited`. Verification passed: backend `FB042|FIX028|PlanRenameSeed|PlanLimitReader` 27/27, FB-042 UI regression 3/3, FIX-028 UI diagnostics 22/22. Compose was started for the UI checks and stopped afterwards.
- Continuation 2026-06-03 tariff-card UI: aligned cards with the owner-provided capability table, rendered Free price as `$0`, added scoped header colors/title sizing, and aligned Free event-email fallback with the updated seed. Initial sandboxed Playwright run failed before browser launch because bundled Node could not `lstat C:\Users\ArtemOganesyan`; rerun outside sandbox succeeded. Verification passed: backend/card/event-capability tests `FB030|FB042|FIX028|PlanCapabilityReader|FIX010_EventEmailCapability` 41/41, FIX-028 static UI diagnostics 46/46, `dotnet build Portal/Portal.csproj --no-restore -p:UseSharedCompilation=false`, `dotnet build Portal.UiTests/Portal.UiTests.csproj --no-restore -p:UseSharedCompilation=false`, and after no-cache Portal image rebuild/restart, FB-042 browser UI regression 3/3. Compose stack was already serving `/Chats`; it was rebuilt/restarted for fresh-code UI verification and left running.
