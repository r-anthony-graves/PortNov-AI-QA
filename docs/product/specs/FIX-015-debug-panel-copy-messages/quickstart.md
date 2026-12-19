# Quickstart: Debug Panel copy all messages

## Preconditions

- Branch: `FIX-015-debug-panel-copy-messages`.
- Active spec directory: `specs/FIX-015-debug-panel-copy-messages`.
- Portal UI test URL: `http://localhost:64921/Chats`.
- Debug Panel access for UI checks uses existing `ServiceDebugPanel__LoginPattern`; local compose env should match `PORTAL_UI_EMAIL`.

## Pre-Fix UI Evidence

Before changing production code, add `Portal.UiTests/FIX-015-debug-panel-copy-messages.cs` and run:

```powershell
dotnet test Portal.UiTests/Portal.UiTests.csproj --settings Portal.UiTests/portal-ui.local.runsettings --filter FullyQualifiedName~FIX_015_debug_panel_copy_messages
```

Expected pre-fix result:
- fail or diagnostic trace showing footer toggle text `Service debug`, missing copy-all button, or missing copied clipboard text.

Actual pre-fix result:
- Started Portal/ChatWebApp via `docker compose -f Util/docker-compose.yml up --build -d` because `http://localhost:64921/Chats` was not initially reachable.
- Ran `dotnet test Portal.UiTests/Portal.UiTests.csproj --settings Portal.UiTests/portal-ui.local.runsettings --filter FullyQualifiedName~FIX_015_debug_panel_copy_messages`.
- Result: expected FAIL, 1 failed / 0 passed. The accepted pre-fix trace failed on footer toggle text `Service debug 4` not containing `Debug Panel`.
- Artifact:
  - `Portal.UiTests/TestResults/FIX-015-debug-panel-copy-messages/20260524-001441-Debug_panel_footer_label_and_copy_all_messages_action_work`

## Local Build

```powershell
dotnet build Portal/Portal.csproj
```

Actual build result:
- Ran `dotnet build Portal/Portal.csproj`.
- Result: PASS, 38 warnings / 0 errors. Warnings are existing nullable warnings in Identity/HtmlHelpers files, not introduced by `FIX-015`.

## Backend Tests

No dedicated backend tests are planned for `FIX-015` because behavior is Razor/JS-only and does not change service/data branching.

## UI Test Flow

1. Check readiness:

```powershell
try { (Invoke-WebRequest -UseBasicParsing http://localhost:64921/Chats -TimeoutSec 5).StatusCode } catch { $_.Exception.Message }
```

2. If Portal is not running, start compose:

```powershell
docker compose -f Util/docker-compose.yml up --build -d
```

3. Wait for `/Chats` to respond.

4. Run:

```powershell
dotnet test Portal.UiTests/Portal.UiTests.csproj --settings Portal.UiTests/portal-ui.local.runsettings --filter FullyQualifiedName~FIX_015_debug_panel_copy_messages
```

5. If compose was started only for this test, stop it:

```powershell
docker compose -f Util/docker-compose.yml down
```

## Post-Fix UI Evidence

Repeat the same UI filter after implementation. Expected result: pass.

Actual post-fix result:
- Rebuilt Portal/ChatWebApp via `docker compose -f Util/docker-compose.yml up --build -d`.
- Verified `http://localhost:64921/Chats` returned HTTP 200.
- Ran `dotnet test Portal.UiTests/Portal.UiTests.csproj --settings Portal.UiTests/portal-ui.local.runsettings --filter FullyQualifiedName~FIX_015_debug_panel_copy_messages`.
- Result: PASS, 1 passed / 0 failed.
- Artifact:
  - `Portal.UiTests/TestResults/FIX-015-debug-panel-copy-messages/20260524-001910-Debug_panel_footer_label_and_copy_all_messages_action_work`

Post-fix assertions:
- footer toggle text is `Debug Panel`;
- `Service debug` is absent;
- copy button is visible with `fa-copy`;
- clicking copy button writes all visible debug messages into clipboard stub;
- mobile viewport has no horizontal overflow.

## Database / Configuration Checks

- Confirm no changes under `Database/`.
- Confirm no changes to `Portal/Data/ApplicationDbContext.cs`.
- Confirm no new `.env.example` variables are required.
- Confirm existing `ServiceDebugPanel__LoginPattern` remains the only debug access setting.

Actual closeout checks:
- UI screenshot/DOM evidence captured by post-fix UI test at the artifact path above.
- UI conventions / UILib: followed `UILib/clipboard.html` (`btn btn-white` + `fa-copy`) and `UILib/buttons.html` compact button patterns; no new frontend dependency or pipeline was added.
- Observability/security: copy is browser-local, reads only already-rendered sanitized Debug Panel messages, makes no server request, creates no DB persistence and keeps existing `ServiceDebugPanel__LoginPattern` access gate.
- Database/config: `git status --short Database Portal/Data/ApplicationDbContext.cs Portal/.env.example .env.example` returned no changes; no new `.env.example` variables are required.
- Playwright launch contract: `Portal.UiTests/FIX-015-debug-panel-copy-messages.cs` uses `UiBrowserLauncher` and `rg "Chromium\\.LaunchAsync|playwright\\.Chromium\\.LaunchAsync" Portal.UiTests/FIX-015-debug-panel-copy-messages.cs` returned no matches.
- Compose stack started for UI tests was stopped with `docker compose -f Util/docker-compose.yml down`.

## Closeout

Do not close `FIX-015` in `docs/Bug-Backlog.md` until:
- pre-fix UI evidence is recorded;
- `dotnet build Portal/Portal.csproj` passes or blocker is documented;
- post-fix UI regression passes or blocker is documented;
- no-schema/config/security checks pass;
- final commit `fix(FIX-015): debug-panel-copy-messages` is created on `FIX-015-debug-panel-copy-messages`.

Actual final commit:
- `fix(FIX-015): debug-panel-copy-messages` is created during closeout. Exact final hash is reported in the final response because adding this closeout line before the commit means the hash is not known yet.
