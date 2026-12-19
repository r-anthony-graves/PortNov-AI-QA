# Quickstart: FIX-033 Support chat debug panel diagnostics

## Verification Commands

```powershell
dotnet test Portal.UiTests/Portal.UiTests.csproj --settings Portal.UiTests/portal-ui.local.runsettings --filter FullyQualifiedName~FIX_033_support_chat_debug_panel
dotnet test Portal.Tests/Portal.Tests.csproj --filter "FullyQualifiedName~FB038|FullyQualifiedName~FB046|FullyQualifiedName~FIX033|FullyQualifiedName~LiteLlmConfigurationTests"
dotnet build Portal/Portal.csproj --no-restore
```

For browser-backed UI checks:

1. Check `http://localhost:64921/Chats`.
2. If unavailable, run `docker compose -f Util/docker-compose.yml up --build -d`.
3. Stop compose if it was started only for tests.

## Expected Client State

- Debug Panel is visible only when `ServiceDebugPanel__LoginPattern` matches the current test/user login.
- Sending a support chat message writes runtime diagnostics to Debug Panel.
- Diagnostics show `apiKeySource`, endpoint/model, `file_search`, `pgvector-local`, current page/message counts and provider result.
- Diagnostics do not show bearer tokens, API keys, raw prompt text or raw page HTML.

## Actual Results

- Pre-fix UI diagnostic: failed as expected on 2026-06-14.
  Command: `dotnet test Portal.UiTests/Portal.UiTests.csproj --settings Portal.UiTests/portal-ui.local.runsettings --filter FullyQualifiedName~FIX_033_support_chat_debug_panel`.
  Result: 0/1, failed on missing `Support chat provider request prepared` in Debug Panel after sending `What is the secret phrase?`.
  Artifact directory: `C:\Users\ArtemOganesyan\AppData\Local\Temp\portal-ui-tests\FIX-033\SupportChat-WritesSanitizedDiagnosticsToDebugPanel-20260614064438`.
- Post-fix UI diagnostic: passed on 2026-06-14.
  Command: `dotnet test Portal.UiTests/Portal.UiTests.csproj --settings Portal.UiTests/portal-ui.local.runsettings --filter FullyQualifiedName~FIX_033_support_chat_debug_panel`.
  Result: 1/1 passed. Debug Panel received live `Support chat provider request prepared` after support chat send, including `apiKeySource`, endpoint/model, `file_search`, `pgvector-local` and `currentPageSanitizedLength`.
- Backend regression: passed on 2026-06-14.
  Command: `dotnet test Portal.Tests/Portal.Tests.csproj --filter "FullyQualifiedName~FB038|FullyQualifiedName~FB046|FullyQualifiedName~FIX033|FullyQualifiedName~LiteLlmConfigurationTests"`.
  Result: 30/30 passed.
- Build: passed on 2026-06-14.
  Command: `dotnet build Portal/Portal.csproj --no-restore`.
  Result: build succeeded, 0 warnings, 0 errors.
- No-secret check: passed on 2026-06-14.
  Command: `rg -n "sk-[A-Za-z0-9_=-]{8,}"` against FIX-033 tracked files.
  Result: no matches.
- UI launcher check: passed on 2026-06-14.
  `Portal.UiTests/FIX-033-support-chat-debug-panel.cs` uses `UiBrowserLauncher` and has no direct `Chromium.LaunchAsync`.
- Schema/config: no Database/EF changes and no new env variables. Diagnostics expose only sanitized metadata. `apiKeySource` is the variable name source (`Bot__ApiKey`, `LiteLlm__ApiKey` fallback or missing), never the key value.
- Realtime note: Debug Panel client retries with Server-Sent Events/Long Polling when WebSocket startup fails, so support-chat diagnostics can be verified live in the footer panel.
- Branch/commit: dedicated branch `FIX-033-support-chat-debug-panel`; final commit message `fix(FIX-033): support-chat-debug-panel`.
