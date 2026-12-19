# Quickstart: ChatWebApp message scroll

## Pre-fix UI evidence

- Date: 2026-05-12
- Command:
  `dotnet test Portal.UiTests/Portal.UiTests.csproj --settings Portal.UiTests/portal-ui.local.runsettings --filter FullyQualifiedName~FIX_004_chatwebapp_message_scroll`
- Expected before fix: failing diagnostic for page-level vertical scroll or hidden header/composer after long transcript injection.
- Result: failed as expected after test DTO correction. Assertion: `Page-level vertical scroll should not appear. Document=5167, Client=844`.
- Artifacts: `Portal.UiTests/TestResults/FIX-004-chatwebapp-message-scroll/20260512-045808-MobileLongTranscript_ScrollsOnlyMessagesAndKeepsChromeVisible`

## Post-fix checks

- Date: 2026-05-12
- `dotnet build ChatWebApp/ChatWebApp.csproj` - passed.
- `docker compose -f Util/docker-compose.yml up --build -d` - passed for refreshed ChatWebApp image; existing Portal warnings only.
- `dotnet test Portal.UiTests/Portal.UiTests.csproj --settings Portal.UiTests/portal-ui.local.runsettings --filter FullyQualifiedName~FIX_004_chatwebapp_message_scroll` - passed, 1/1.

## Environment

1. Check `http://localhost:64921/Chats`.
2. If Portal/ChatWebApp are not running, use `docker compose -f Util/docker-compose.yml up --build -d`.
3. Use `CHATWEBAPP_UI_BASE_URL` when ChatWebApp is not at `http://localhost:2515`.
4. Stop compose only if this workflow started it.

## Database and config

- Database schema changes: not applicable.
- `.env.example` changes: not applicable.
