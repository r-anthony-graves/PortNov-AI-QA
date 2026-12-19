# Quickstart: FIX-030 Support chat session history

## Verification Commands

```powershell
dotnet test Portal.UiTests/Portal.UiTests.csproj --settings Portal.UiTests/portal-ui.local.runsettings --filter FullyQualifiedName~FIX_030_support_chat_session_history
dotnet build Portal/Portal.csproj --no-restore
```

For browser-backed UI checks:

1. Check `http://localhost:64921/Chats`.
2. If unavailable, run `docker compose -f Util/docker-compose.yml up --build -d`.
3. If Docker/compose is unavailable, use the documented local fallback:
   `ASPNETCORE_URLS=http://localhost:64921 ASPNETCORE_ENVIRONMENT=Development dotnet run --project Portal/Portal.csproj --no-launch-profile`.
4. Stop compose or the local Portal process if it was started only for tests.

## Expected Client State

- Support chat history is stored in browser `sessionStorage`, not `localStorage`.
- Storage key is scoped to the authenticated Portal user.
- Stored items are bounded and include only role/text/status/timestamp fields.
- Restored messages are rendered into the existing support chat message list and are included by the existing `HistoryJson` builder.

## Actual Results

- Pre-fix UI reproduction: 2026-06-14
  `dotnet test Portal.UiTests/Portal.UiTests.csproj --settings Portal.UiTests/portal-ui.local.runsettings --filter FullyQualifiedName~FIX_030_support_chat_session_history`
  failed as expected, 0/1. `/Chats` was initially unavailable; first sandboxed
  compose run could not access Docker config/API, escalated `docker compose -f
  Util/docker-compose.yml up --build -d` succeeded and `/Chats` returned HTTP
  200. First sandboxed `dotnet test` could not read user `NuGet.Config`; the
  same command rerun with approval reached the real assertion failure:
  `User message was not restored after navigation.`
- Post-fix UI regression: 2026-06-14
  `dotnet test Portal.UiTests/Portal.UiTests.csproj --settings Portal.UiTests/portal-ui.local.runsettings --filter FullyQualifiedName~FIX_030_support_chat_session_history`
  passed, 1/1, after rebuilding compose with the updated JS/Razor files.
- Build: 2026-06-14 `dotnet build Portal/Portal.csproj --no-restore` passed,
  0 warnings, 0 errors.
- Adjacent checks: 2026-06-14
  `dotnet test Portal.UiTests/Portal.UiTests.csproj --settings Portal.UiTests/portal-ui.local.runsettings --filter "FullyQualifiedName~FB_045_support_chat_widget|FullyQualifiedName~FB_046_support_chat_rag"`
  passed, 3/3.
- Playwright launch contract: `rg -n "Chromium\\.LaunchAsync|Playwright\\.CreateAsync|UiBrowserLauncher" Portal.UiTests/FIX-030-support-chat-session-history.cs Portal.UiTests/FB-045-support-chat-widget.cs Portal.UiTests/FB-046-support-chat-rag.cs`
  showed feature tests use `UiBrowserLauncher.LaunchAsync(...)` and no direct
  `playwright.Chromium.LaunchAsync(...)`.
- Compose stack: stopped after UI checks with `docker compose -f
  Util/docker-compose.yml down`.
- Schema/config: no Database, EF model or `.env.example` changes.
- Branch/commit: dedicated branch `FIX-030-support-chat-session-history`; final
  commit is created during closeout and reported in the final response.
