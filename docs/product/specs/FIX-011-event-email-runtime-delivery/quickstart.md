# Quickstart: Runtime email event notification delivery

## Pre-fix UI evidence

- Date: 2026-05-18.
- Command:
  `dotnet test Portal.UiTests/Portal.UiTests.csproj --settings Portal.UiTests/portal-ui.local.runsettings --filter FullyQualifiedName~FIX_011_event_email_runtime_delivery`
- Expected before fix: failing diagnostic because accepted Portal internal notifications for `SessionStarted` and `ClientAttachmentUploaded` do not create FB-012 delivery attempts.
- Result: failed as expected. `PortalInternalRuntimeEvents_CreateFb012DeliveryAttempts` accepted both internal notifications, but `EventNotificationDeliveryAttempts` remained empty.
- Artifacts: `Portal.UiTests/TestResults/FIX-011-event-email-runtime-delivery/20260518-001147-PortalInternalRuntimeEvents_CreateFb012DeliveryAttempts`.

## Post-fix checks

- Date: 2026-05-18.
- `dotnet build Portal/Portal.csproj` - passed with existing nullable warnings.
- `dotnet build ChatWebApp/ChatWebApp.csproj` - passed.
- Backend regression `dotnet test Portal.Tests/Portal.Tests.csproj --filter "FB012|FIX011|FB026"` - passed, 19/19.
- Readiness check `http://localhost:64921/Chats` - passed, HTTP 200.
- UI regression `dotnet test Portal.UiTests/Portal.UiTests.csproj --settings Portal.UiTests/portal-ui.local.runsettings --filter FullyQualifiedName~FIX_011_event_email_runtime_delivery` - passed, 1/1.
- Post-fix artifacts: `Portal.UiTests/TestResults/FIX-011-event-email-runtime-delivery/20260518-001530-PortalInternalRuntimeEvents_CreateFb012DeliveryAttempts`.
- Compose stack stop, if started by this workflow - completed.
- Final implementation commit - created from `FIX-011-event-email-runtime-delivery` after these checks.

## Environment

1. Check `http://localhost:64921/Chats`.
2. If Portal is not running, use `docker compose -f Util/docker-compose.yml up --build -d`.
3. Use `PORTAL_UI_BASE_URL` when Portal is not at `http://localhost:64921`.
4. Stop compose only if this workflow started it.

## Database and config

- Database schema changes: not applicable.
- `.env.example` changes: not applicable; FIX-011 avoids requiring duplicated SMTP secrets in ChatWebApp.
- Expected data state:
  - confirmed `EventNotificationRecipient`
  - enabled email settings for `ChatStarted` and `AttachmentUploaded`
  - Portal-side provider configuration remains the source of real email delivery
