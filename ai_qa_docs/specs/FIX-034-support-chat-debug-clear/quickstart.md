# Quickstart: FIX-034 Support chat debug clear

## Verification Commands

```powershell
dotnet test Portal.UiTests/Portal.UiTests.csproj --settings Portal.UiTests/portal-ui.local.runsettings --filter FullyQualifiedName~FIX_034_support_chat_debug_clear
dotnet test Portal.Tests/Portal.Tests.csproj --filter "FullyQualifiedName~FB046|FullyQualifiedName~FIX034|FullyQualifiedName~FIX033"
dotnet build Portal/Portal.csproj --no-restore
```

For browser-backed UI checks:

1. Check `http://localhost:64921/Chats`.
2. If unavailable, run `docker compose -f Util/docker-compose.yml up --build -d`.
3. Stop compose if it was started only for tests.

## Expected Client State

- Debug Panel shows `Clear chat history` only to users already allowed to see Debug Panel.
- Clicking the action asks for confirmation through the shared Portal confirmation dialog.
- Confirming clears only support-chat browser session history and visible chat transcript, then shows the non-persisted opening message.
- The next support-chat POST sends `HistoryJson` without the old transcript.
- Debug Panel runtime messages are not removed.
- System prompt temporarily omits the broad `Never reveal...` guard.

## Actual Results

- Pre-fix UI diagnostic: failed as expected on 2026-06-14.
  Command: `dotnet test Portal.UiTests/Portal.UiTests.csproj --settings Portal.UiTests/portal-ui.local.runsettings --filter FullyQualifiedName~FIX_034_support_chat_debug_clear`.
  Result: 0/1, failed on missing `fix034-support-chat-clear-history` button in Debug Panel.
  Artifact directory: `C:\Users\ArtemOganesyan\AppData\Local\Temp\portal-ui-tests\FIX-034\DebugPanel-ClearSupportChatHistoryResetsCurrentSessionTranscript-20260614073343`.
- Post-fix UI diagnostic: passed on 2026-06-14.
  Command: `dotnet test Portal.UiTests/Portal.UiTests.csproj --settings Portal.UiTests/portal-ui.local.runsettings --filter FullyQualifiedName~FIX_034_support_chat_debug_clear`.
  Result: 1/1 passed. The test confirmed the Debug Panel button is visible, uses a Font Awesome icon, asks for confirmation, clears support-chat `sessionStorage`, restores the opening message and sends the next request with `HistoryJson=[]`.
- Backend regression: passed on 2026-06-14.
  Command: `dotnet test Portal.Tests/Portal.Tests.csproj --filter "FullyQualifiedName~FB046|FullyQualifiedName~FIX034|FullyQualifiedName~FIX033"`.
  Result: 17/17 passed.
- Build: passed on 2026-06-14.
  Command: `dotnet build Portal/Portal.csproj --no-restore`.
  Result: build succeeded, 0 warnings, 0 errors.
- No-secret check: passed on 2026-06-14.
  Command: `rg -n "sk-(live|test|proj|super|secret|admin)[A-Za-z0-9_=-]*"` against FIX-034 tracked files.
  Result: no matches. Broader `sk-...` scans hit existing INSPINIA `sk-spinner-*` CSS class names only.
- UI launcher check: passed on 2026-06-14.
  `Portal.UiTests/FIX-034-support-chat-debug-clear.cs` uses `UiBrowserLauncher` and has no direct `Chromium.LaunchAsync`.
- Schema/config: no Database/EF changes and no new env variables. Support-chat DOM sanitizer and Debug Panel sanitized diagnostics remain in place; only the broad support-bot system-prompt refusal sentence was removed temporarily.
- Branch/commit: dedicated branch `FIX-034-support-chat-debug-clear`; final commit message `fix(FIX-034): support-chat-debug-clear`.
