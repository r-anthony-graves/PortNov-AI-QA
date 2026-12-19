# Quickstart: FIX-079 Chat Templates actions menu

## Branch

- Branch: `FIX-079-chat-template-actions-menu`
- Expected final commit: `fix(FIX-079): chat-template-actions-menu`

## Pre-Fix UI Verification

Command:

```powershell
dotnet test Portal.UiTests/Portal.UiTests.csproj --settings Portal.UiTests/portal-ui.local.runsettings --filter FullyQualifiedName~FIX_079_chat_template_actions_menu
```

Result: failed as expected on 2026-07-24 before production changes.

- Failure: `/Chats` row did not render `[data-actions-menu-button]`.
- Diagnostic: legacy standalone action counts `Edit=1`, `Delete=1`.
- Artifact: `Portal.UiTests/TestResults/FIX-079-chat-template-actions-menu/20260724-212327-FIX_079_chat_template_actions_menu_RendersDropdownActions`.
- Build during test completed with existing nullable warnings only before the UI assertion failed.

## Post-Fix UI Verification

Command:

```powershell
dotnet test Portal.UiTests/Portal.UiTests.csproj --settings Portal.UiTests/portal-ui.local.runsettings --filter FullyQualifiedName~FIX_079_chat_template_actions_menu
```

Result: passed on 2026-07-24 after implementation.

- Result: 1/1 passed.
- The first post-fix attempt failed against a stale `portal-local-portal` container still serving old markup; existing compose runtime was rebuilt/recreated with `docker compose -f Util/docker-compose.yml up --build -d`.
- The successful run used refreshed `/Chats` readiness `200`.

## Build

Command:

```powershell
dotnet build Portal/Portal.csproj --no-restore -v minimal
```

Result: passed on 2026-07-24.

- Result: success with existing nullable warnings; 0 errors.

## Backend Tests

Command:

```powershell
dotnet test Portal.Tests/Portal.Tests.csproj --filter FullyQualifiedName~Portal.Tests.Chats.ChatTemplate
```

Result: passed on 2026-07-24.

- Result: 12/12 passed.
- Existing nullable warnings in test sources were emitted; no test failures.

## Scope Checks

- Database project changes: none in `git diff --name-only`.
- `.env.example` changes: none in `git diff --name-only`.
- Direct Playwright launch outside `UiBrowserLauncher`: clean; `rg -n "Chromium\\.LaunchAsync" Portal.UiTests -g "*.cs"` finds only `Portal.UiTests/UiBrowserLauncher.cs`.
- `git diff --check`: passed; only line-ending normalization warnings.
- UI docs: `ActionsMenuButton` documented in `docs/Portal-UI-Conventions.md`.
- Compose cleanup: not stopped, because `portal-local-portal` and `portal-local-chatwebapp` were already running before this fix verification.
