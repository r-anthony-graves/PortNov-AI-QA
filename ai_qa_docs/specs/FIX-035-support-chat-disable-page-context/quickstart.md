# Quickstart: FIX-035 Support chat disable page context

## Verification Commands

```powershell
dotnet test Portal.UiTests/Portal.UiTests.csproj --settings Portal.UiTests/portal-ui.local.runsettings --filter FullyQualifiedName~FIX_035_support_chat_disable_page_context
dotnet test Portal.Tests/Portal.Tests.csproj --filter "FullyQualifiedName~FB046|FullyQualifiedName~FIX035|FullyQualifiedName~FIX033|FullyQualifiedName~FIX034"
dotnet build Portal/Portal.csproj --no-restore
```

For browser-backed UI checks:

1. Check `http://localhost:64921/Chats`.
2. If unavailable, run `docker compose -f Util/docker-compose.yml up --build -d`.
3. Stop compose if it was started only for tests.

## Expected Provider State

- Browser still posts `CurrentPage` to Portal for sanitizer/diagnostics.
- Provider `messages` include no current-page system block.
- Serialized provider JSON omits `current_page`.
- Debug Panel request-prepared details show `currentPageProviderContext=false`, `currentPageSystemBlock=false`, `currentPageTopLevel=false`.
- Endpoint/model/API key source/tools/vector store diagnostics remain present.

## Actual Results

- Pre-fix UI diagnostic: failed as expected on 2026-06-14 with `Debug Panel detail 'currentPageProviderContext' was not present`; artifact directory `C:\Users\ArtemOganesyan\AppData\Local\Temp\portal-ui-tests\FIX-035\SupportChat-DebugPanelShowsProviderPageContextDisabled-20260614175722`.
- Backend regression: passed on 2026-06-14, 20/20 tests, command `dotnet test Portal.Tests/Portal.Tests.csproj --filter "FullyQualifiedName~FB046|FullyQualifiedName~FIX035|FullyQualifiedName~FIX033|FullyQualifiedName~FIX034"`.
- Post-fix UI diagnostic: passed on 2026-06-14, 1/1 test, command `dotnet test Portal.UiTests/Portal.UiTests.csproj --settings Portal.UiTests/portal-ui.local.runsettings --filter FullyQualifiedName~FIX_035_support_chat_disable_page_context`.
- Build: passed on 2026-06-14, `dotnet build Portal/Portal.csproj --no-restore`, 0 warnings, 0 errors.
- No-secret check: passed on 2026-06-14 with targeted `rg` scan over FIX-035 docs, support-chat service files, Debug Panel store, backend tests and UI test.
- UI launcher check: passed on 2026-06-14; `Portal.UiTests/FIX-035-support-chat-disable-page-context.cs` uses `UiBrowserLauncher` and has no direct `Chromium.LaunchAsync`.
- Schema/config: no Database/EF or new env variable changes.
- Branch/commit: dedicated branch `FIX-035-support-chat-disable-page-context`; final commit message `fix(FIX-035): support-chat-disable-page-context`.
