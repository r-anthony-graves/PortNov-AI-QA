# Quickstart: Technical support chat

## Local Build

```powershell
dotnet build Portal.sln
```

Result for FB-045 verification:

- `dotnet build Portal.sln --no-restore` was attempted, but the .NET CLI build cannot load the `Database.sqlproj` SSDT targets in this environment.
- Visual Studio MSBuild was used for the full solution build:

```powershell
& 'C:\Program Files\Microsoft Visual Studio\18\Enterprise\MSBuild\Current\Bin\MSBuild.exe' Portal.sln /p:VisualStudioVersion=18.0 /m
```

- Result: passed with `Build succeeded. 0 Warning(s) 0 Error(s)`.

## Backend Tests

Run focused tests after implementation:

```powershell
dotnet test Portal.Tests/Portal.Tests.csproj --filter "FullyQualifiedName~FB045|FullyQualifiedName~SupportChat"
```

Expected coverage:

- `SupportChatController` has `[Authorize]`.
- POST action has `[ValidateAntiForgeryToken]`.
- empty/whitespace message returns validation failure.
- message over 1000 characters returns validation failure.
- valid message returns JSON response `Message received`.
- no `ApplicationDbContext`/Database persistence is introduced.
- logs use sanitized metadata only.

Result for FB-045 verification:

```powershell
dotnet test Portal.Tests/Portal.Tests.csproj --no-restore --filter "FullyQualifiedName~SupportChat"
```

- Result: passed, 8/8 tests.
- Notes: existing unrelated warnings from other Portal.Tests files remained unchanged.

## UI Test Readiness

Check Portal availability:

```powershell
try { (Invoke-WebRequest -UseBasicParsing http://localhost:64921/Chats -TimeoutSec 5).StatusCode } catch { $_.Exception.Message }
```

If Portal is not running, start the compose stack:

```powershell
docker compose -f Util/docker-compose.yml up --build -d
```

Wait until `/Chats` returns an HTTP response.

Result for FB-045 verification:

- Initial `http://localhost:64921/Chats` readiness check failed because Portal was not running.
- `docker compose -f Util/docker-compose.yml up --build -d` was started for UI verification.
- `/Chats` returned HTTP 200 before Playwright tests were run.

## UI Tests

```powershell
dotnet test Portal.UiTests/Portal.UiTests.csproj --settings Portal.UiTests/portal-ui.local.runsettings --filter "FullyQualifiedName~FB_045_support_chat_widget"
```

Expected UI coverage:

- login reaches authorized `/Chats`;
- launcher is visible in lower-left corner;
- panel expands/collapses without layout shift;
- valid message creates one user message and one support reply;
- reply text is exactly `Message received`;
- empty and too-long validation appear inline;
- desktop and mobile viewport checks confirm no overlap/overflow;
- test uses `Portal.UiTests/UiBrowserLauncher.cs`.

If compose was started only for this verification:

```powershell
docker compose -f Util/docker-compose.yml down
```

Result for FB-045 verification:

```powershell
dotnet test Portal.UiTests/Portal.UiTests.csproj --no-restore --settings Portal.UiTests/portal-ui.local.runsettings --filter "FullyQualifiedName~FB_045_support_chat_widget"
```

- Result: passed, 2/2 tests.
- Covered authenticated valid send, exact `Message received` response within 1 second, empty and too-long validation, lower-left desktop/mobile placement, no overlap/overflow diagnostics, keyboard access, current-page history after collapse/reopen, and anonymous account pages without the widget.
- Test file uses `Portal.UiTests/UiBrowserLauncher.cs`; no direct `playwright.Chromium.LaunchAsync(...)` calls were added.
- Cleanup result: `docker compose -f Util/docker-compose.yml down` completed after the UI test run.

## Database Checks

No schema sync is expected. Verify implementation did not modify Database project or EF model mappings:

```powershell
git diff -- Database Portal/Data Portal/Models --stat
```

Expected result: no Database project schema changes for FB-045.

Result for FB-045 verification:

- `git diff --name-only -- Database Portal/Data .env.example Portal/.env.example Util/.env.portal.example` returned no files.
- No Database project, EF model mapping, schema, or environment template changes were made for FB-045.

## Environment Checks

No `.env.example` update is expected because FB-045 adds no external service, provider, secret, token, or bootstrap runtime variable.

Result for FB-045 verification:

- Confirmed: no external bot endpoint, SignalR support-chat integration, queue, operator inbox, attachment flow, persistence, secret, token, or env variable was introduced.
- Logging remains metadata-only for accepted/rejected support-chat outcomes and does not include raw user message text, request bodies, secrets, or tokens.

## Feature Backlog Closeout

After implementation and successful checks, update only `FB-045` in `docs/Feature-Backlog.md` from `[ ]` to `[x]` before final commit. If any required verification is blocked, leave `[ ]` and document the blocker.

Result for FB-045 verification:

- All required backend, UI, build, readiness, cleanup, no-Database/no-env, security, and UX diagnostics passed.
- `FB-045` is ready to be marked complete in `docs/Feature-Backlog.md`.
