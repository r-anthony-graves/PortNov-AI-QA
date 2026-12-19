# Quickstart: FIX-031 Support chat opening message and scroll

## Verification Commands

```powershell
dotnet test Portal.UiTests/Portal.UiTests.csproj --settings Portal.UiTests/portal-ui.local.runsettings --filter FullyQualifiedName~FIX_031_support_chat_opening_scroll
dotnet test Portal.UiTests/Portal.UiTests.csproj --settings Portal.UiTests/portal-ui.local.runsettings --filter "FullyQualifiedName~FB_045_support_chat_widget|FullyQualifiedName~FB_046_support_chat_rag|FullyQualifiedName~FIX_030_support_chat_session_history"
dotnet build Portal/Portal.csproj --no-restore
```

For browser-backed UI checks:

1. Check `http://localhost:64921/Chats`.
2. If unavailable, run `docker compose -f Util/docker-compose.yml up --build -d`.
3. If Docker/compose is unavailable, use the documented local fallback:
   `ASPNETCORE_URLS=http://localhost:64921 ASPNETCORE_ENVIRONMENT=Development dotnet run --project Portal/Portal.csproj --no-launch-profile`.
4. Stop compose or the local Portal process if it was started only for tests.

## Expected Client State

- Empty chat shows exactly: `Need help? Ask your question or leave feedback. I can also create a support ticket and escalate it to our helpdesk team.`
- Opening message uses local non-persisted status and does not enter `sessionStorage` or `HistoryJson`.
- Long restored session history opens at the last message.
- New user/support messages and streaming tokens keep the message list at the bottom.

## Actual Results

- Pre-fix UI reproduction: 2026-06-14
  `dotnet test Portal.UiTests/Portal.UiTests.csproj --settings Portal.UiTests/portal-ui.local.runsettings --filter FullyQualifiedName~FIX_031_support_chat_opening_scroll`
  failed as expected, 0/1. `/Chats` was initially unavailable, so compose was
  started with `docker compose -f Util/docker-compose.yml up --build -d` and
  readiness returned HTTP 200. The UI trace reached the real diagnostic failure:
  `Support chat opening message was not visible in an empty chat.`
- Post-fix UI regression: 2026-06-14
  `dotnet test Portal.UiTests/Portal.UiTests.csproj --settings Portal.UiTests/portal-ui.local.runsettings --filter FullyQualifiedName~FIX_031_support_chat_opening_scroll`
  passed, 1/1, after rebuilding compose with the updated `script.js`.
- Adjacent support chat UI regressions: 2026-06-14
  `dotnet test Portal.UiTests/Portal.UiTests.csproj --settings Portal.UiTests/portal-ui.local.runsettings --filter "FullyQualifiedName~FB_045_support_chat_widget|FullyQualifiedName~FB_046_support_chat_rag|FullyQualifiedName~FIX_030_support_chat_session_history"`
  passed, 4/4.
- Build: 2026-06-14 `dotnet build Portal/Portal.csproj --no-restore` passed,
  0 warnings, 0 errors.
- In-app Browser smoke: 2026-06-14 `/Chats` login/open-widget check confirmed
  panel active, exact opening text, `data-status=opening` and
  `atBottom=true`.
- Playwright launch contract: `rg -n "Chromium\\.LaunchAsync|Playwright\\.CreateAsync|UiBrowserLauncher" Portal.UiTests/FIX-031-support-chat-opening-scroll.cs Portal.UiTests/FB-045-support-chat-widget.cs Portal.UiTests/FB-046-support-chat-rag.cs Portal.UiTests/FIX-030-support-chat-session-history.cs`
  showed feature tests use `UiBrowserLauncher.LaunchAsync(...)` and no direct
  `playwright.Chromium.LaunchAsync(...)`.
- Compose stack: stopped after UI checks with `docker compose -f
  Util/docker-compose.yml down`.
- Schema/config: no Database, EF model, backend contract or `.env.example`
  changes.
- Branch/commit: dedicated branch `FIX-031-support-chat-opening-scroll`; final commit is created during closeout and reported in the final response.
