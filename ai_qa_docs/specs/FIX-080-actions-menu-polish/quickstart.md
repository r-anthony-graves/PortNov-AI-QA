# Quickstart: FIX-080 ActionsMenuButton menu polish

## Branch

- Branch: `FIX-080-actions-menu-polish`
- Expected final commit: `fix(FIX-080): actions-menu-polish`

## Pre-Fix UI Verification

Command:

```powershell
dotnet test Portal.UiTests/Portal.UiTests.csproj --settings Portal.UiTests/portal-ui.local.runsettings --filter FullyQualifiedName~FIX_080_actions_menu_polish
```

Result: failed as expected on 2026-07-24 before production changes.

- Failure: dropdown class was `dropdown-menu dropdown-menu-right actions-menu-button-menu animated fadeInRight m-t-xs show`.
- Failure: `Edit` did not render as one button control.
- Failure: `Delete` computed display was `block`, confirming uneven CSS coverage for form-nested action items.
- Artifact: `Portal.UiTests/TestResults/FIX-080-actions-menu-polish/20260724-215200-FIX_080_actions_menu_polish_UsesStableFadeAndAlignedButtons`.
- Build during test completed with existing nullable warnings only before the UI assertion failed.

## Post-Fix UI Verification

Command:

```powershell
dotnet test Portal.UiTests/Portal.UiTests.csproj --settings Portal.UiTests/portal-ui.local.runsettings --filter FullyQualifiedName~FIX_080_actions_menu_polish
dotnet test Portal.UiTests/Portal.UiTests.csproj --settings Portal.UiTests/portal-ui.local.runsettings --filter FullyQualifiedName~FIX_079_chat_template_actions_menu
```

Result: passed on 2026-07-24 after implementation.

- `FIX_080_actions_menu_polish`: 1/1 passed.
- Artifact: `Portal.UiTests/TestResults/FIX-080-actions-menu-polish/20260724-215918-FIX_080_actions_menu_polish_UsesStableFadeAndAlignedButtons`.
- Adjacent `FIX_079_chat_template_actions_menu`: 1/1 passed.
- Existing compose runtime was rebuilt/recreated with `docker compose -f Util/docker-compose.yml up --build -d` so `/Chats` served the refreshed Razor/CSS.
- Successful readiness check: `http://localhost:64921/Chats` returned `200`.

## Build

Command:

```powershell
dotnet build Portal/Portal.csproj --no-restore -v minimal
```

Result: passed on 2026-07-24.

- Result: success, 0 warnings, 0 errors.
- Note: an earlier parallel build attempt hit `CS2012` file lock while a `dotnet test` build held `Portal.dll`; rerun separately passed cleanly.

## Backend Tests

Command:

```powershell
dotnet test Portal.Tests/Portal.Tests.csproj --filter FullyQualifiedName~Portal.Tests.Chats.ChatTemplate
```

Result: passed on 2026-07-24.

- Result: 12/12 passed.
- Existing nullable warnings in test/app sources were emitted; no test failures.

## Scope Checks

- Database project changes: none in `git status --short` / changed files.
- `.env.example` changes: none in `git status --short` / changed files.
- Direct Playwright launch outside `UiBrowserLauncher`: clean; `rg -n "Chromium\\.LaunchAsync" Portal.UiTests -g "*.cs"` finds only `Portal.UiTests/UiBrowserLauncher.cs`.
- `git diff --check`: passed; only line-ending normalization warnings.
- Compose cleanup: not stopped, because `portal-local-portal` and `portal-local-chatwebapp` were already running before this fix verification.
