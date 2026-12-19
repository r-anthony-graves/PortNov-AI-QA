# Quickstart: Gold event email capability fallback

## Pre-fix UI evidence

- Date: 2026-05-17
- Command:
  `dotnet test Portal.UiTests/Portal.UiTests.csproj --settings Portal.UiTests/portal-ui.local.runsettings --filter FullyQualifiedName~FIX_010_gold_event_email_capability`
- Expected before fix: failing diagnostic because seeded Gold user without active `EventEmailNotifications` capability row sees `Email event notifications are not available on the current plan.`
- Result: failed as expected. `GoldPlanWithoutEventEmailCapabilityRow_AllowsEventsTab` found one disabled-plan message instead of zero.
- Artifacts: `Portal.UiTests/TestResults/FIX-010-gold-event-email-capability/20260517-234552-GoldPlanWithoutEventEmailCapabilityRow_AllowsEventsTab`.

## Post-fix checks

- Date: 2026-05-17.
- `dotnet build Portal/Portal.csproj` - passed with existing nullable warnings.
- Backend regression `dotnet test Portal.Tests/Portal.Tests.csproj --filter "FB012|FIX010"` - passed, 16/16.
- Readiness check `http://localhost:64921/Chats` - passed, HTTP 200.
- UI regression `dotnet test Portal.UiTests/Portal.UiTests.csproj --settings Portal.UiTests/portal-ui.local.runsettings --filter FullyQualifiedName~FIX_010_gold_event_email_capability` - passed, 1/1.
- Post-fix artifacts: `Portal.UiTests/TestResults/FIX-010-gold-event-email-capability/20260517-235038-GoldPlanWithoutEventEmailCapabilityRow_AllowsEventsTab`.
- Compose stack stop, if started by this workflow - completed.
- Final implementation commit - created from `FIX-010-gold-event-email-capability` after these checks.

## Environment

1. Check `http://localhost:64921/Chats`.
2. If Portal is not running, use `docker compose -f Util/docker-compose.yml up --build -d`.
3. Use `PORTAL_UI_BASE_URL` when Portal is not at `http://localhost:64921`.
4. Stop compose only if this workflow started it.

## Database and config

- Database schema changes: not applicable.
- `.env.example` changes: not applicable.
- Recommended data state after regular Database seed/sync:
  - `Free.EventEmailNotifications = false`
  - `Basic.EventEmailNotifications = true`
  - `Gold.EventEmailNotifications = true`
- FIX-010 runtime behavior covers old/dev/test DBs where this capability row has not been inserted yet. Explicit active rows still override fallback.
