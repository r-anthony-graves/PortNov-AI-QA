# Quickstart: FIX-036 Support chat semantic page context

## Verification Commands

```powershell
dotnet test Portal.UiTests/Portal.UiTests.csproj --settings Portal.UiTests/portal-ui.local.runsettings --filter FullyQualifiedName~FIX_036_support_chat_semantic_page_context
dotnet test Portal.Tests/Portal.Tests.csproj --filter "FullyQualifiedName~FB046|FullyQualifiedName~FIX036|FullyQualifiedName~FIX035|FullyQualifiedName~FIX033|FullyQualifiedName~FB038"
dotnet build Portal/Portal.csproj --no-restore
```

For browser-backed UI checks:

1. Check `http://localhost:64921/Chats`.
2. If unavailable, run `docker compose -f Util/docker-compose.yml up --build -d`.
3. Stop compose if it was started only for tests.

## Expected Provider State

- Browser posts semantic `CurrentPage` snapshot, not raw full HTML.
- Provider `messages` include optional current-page semantic system block.
- Serialized provider JSON omits top-level `current_page`.
- Debug Panel request-prepared details show `currentPageProviderContext=true`, `currentPageSystemBlock=true`, `currentPageTopLevel=false`.
- Debug Panel request-prepared details include bounded `outgoingMessages`.
- Debug Panel response-completed details include bounded `incomingMessage`.
- Endpoint/model/API key source/tools/vector store diagnostics remain present.

## Actual Results

- Pre-fix UI diagnostic: failed as expected on 2026-06-14 with missing `currentPageProviderContext true` / outgoing messages; artifact directory `C:\Users\ArtemOganesyan\AppData\Local\Temp\portal-ui-tests\FIX-036\SupportChat-DebugPanelShowsSemanticContextAndProviderMessages-20260614183200`.
- Post-fix UI diagnostic: passed on 2026-06-14; `FIX_036_support_chat_semantic_page_context` 1/1 passed.
- Backend regression: passed on 2026-06-14; targeted `FB046|FIX036|FIX035|FIX033|FB038` filter 27/27 passed.
- Build: passed on 2026-06-14; `dotnet build Portal/Portal.csproj --no-restore`.
- No-secret check: passed on 2026-06-14; targeted `sk-*` scan returned no matches.
- UI launcher check: passed on 2026-06-14; FIX-036 UI test uses `UiBrowserLauncher` and has no direct `Chromium.LaunchAsync`.
- Schema/config: no Database/EF or new env variable changes expected.
- Branch/commit: dedicated branch `FIX-036-support-chat-semantic-page-context`; final commit message `fix(FIX-036): support-chat-semantic-page-context`.
