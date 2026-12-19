# Quickstart: FIX-048 chatwebapp list formatting

## Pre-Fix Evidence

- Date: 2026-06-24
- Branch: `FIX-048-chatwebapp-list-formatting`
- Expected defect: ChatWebApp collapses newline-separated booking options in a message bubble instead of preserving each option on a separate line like Portal Sessions.

### UI Regression

Command:

```powershell
dotnet test Portal.UiTests/Portal.UiTests.csproj --settings Portal.UiTests/portal-ui.local.runsettings --filter FullyQualifiedName~FIX_048_chatwebapp_list_formatting
```

Result before production fix:

```text
Failed! - Failed: 1, Passed: 0, Skipped: 0, Total: 1
Assert.Equal() Failure: expected "pre-wrap", actual "normal"
```

Readiness notes:

- `GET http://localhost:64921/Chats` initially refused connection.
- `docker compose -f Util/docker-compose.yml up --build -d` was unavailable because Docker Desktop daemon was not running (`dockerDesktopLinuxEngine` pipe missing).
- Portal local fallback failed because `Portal/obj/Debug/net8.0/Portal.dll` was locked by local compiler server; `dotnet build-server shutdown` released the build lock for test compilation.
- ChatWebApp local fallback required `CHAT_ATTACHMENTS_STORAGE_ROOT`; it was started with a temporary local test storage directory under `Portal.UiTests/TestResults/FIX-048-chatwebapp-list-formatting/attachments`.

Diagnostic artifacts:

- `Portal.UiTests/TestResults/FIX-048-chatwebapp-list-formatting/20260624-185846-ChatWebApp_PreservesNewlineSeparatedBookingOptions/chatwebapp-list-formatting.html`
- `Portal.UiTests/TestResults/FIX-048-chatwebapp-list-formatting/20260624-185846-ChatWebApp_PreservesNewlineSeparatedBookingOptions/chatwebapp-list-formatting.png`

## Post-Fix Verification

### UI Regression

Command:

```powershell
dotnet test Portal.UiTests/Portal.UiTests.csproj --settings Portal.UiTests/portal-ui.local.runsettings --filter FullyQualifiedName~FIX_048_chatwebapp_list_formatting
```

Result after fix:

```text
Passed! - Failed: 0, Passed: 1, Skipped: 0, Total: 1
```

Diagnostic artifacts:

- `Portal.UiTests/TestResults/FIX-048-chatwebapp-list-formatting/20260624-190013-ChatWebApp_PreservesNewlineSeparatedBookingOptions/chatwebapp-list-formatting.html`
- `Portal.UiTests/TestResults/FIX-048-chatwebapp-list-formatting/20260624-190013-ChatWebApp_PreservesNewlineSeparatedBookingOptions/chatwebapp-list-formatting.png`

### Build

Command:

```powershell
dotnet build ChatWebApp/ChatWebApp.csproj --no-restore
```

Result after fix:

```text
Build succeeded.
0 Warning(s)
0 Error(s)
```

## Scope Checks

- Database changes: none (`git status --short -- Database .env.example Portal/.env.example ChatWebApp/.env.example` returned no changes).
- `.env.example` changes: none.
- Security: message text remains rendered through Razor/textContent; no HTML/markdown rendering is introduced.
- Playwright browser launch: `Portal.UiTests/FIX-048-chatwebapp-list-formatting.cs` uses `UiBrowserLauncher`; no direct `Chromium.LaunchAsync` or local browser env overrides.
