# Quickstart: FIX-082 ActionsMenuButton dropdown overlay

## Branch

- Branch: `FIX-082-actions-menu-overlay`
- Expected final commit: `fix(FIX-082): actions-menu-overlay`

## Pre-Fix UI Verification

Command:

```powershell
dotnet test Portal.UiTests/Portal.UiTests.csproj --settings Portal.UiTests/portal-ui.local.runsettings --filter FullyQualifiedName~FIX_082_actions_menu_overlay
```

Result: failed as expected on 2026-07-24 before production changes.

- Failure: opened `ActionsMenuButton` menu is still rendered inside `.table-responsive`.
- Failure: opened menu increased table-responsive `scrollHeight` from 125 to 224.
- Failure: opened menu uses `position: absolute` and parent `DIV` instead of body-level fixed overlay.
- Artifact: `Portal.UiTests/TestResults/FIX-082-actions-menu-overlay/20260724-224506-FIX_082_actions_menu_overlay_RendersOutsideTableOverflow`.
- Build during test completed with existing nullable warnings only before the UI assertion failed.

## Post-Fix UI Verification

Command:

```powershell
dotnet test Portal.UiTests/Portal.UiTests.csproj --settings Portal.UiTests/portal-ui.local.runsettings --filter FullyQualifiedName~FIX_082_actions_menu_overlay
```

Result: passed on 2026-07-24.

- Final artifact: `Portal.UiTests/TestResults/FIX-082-actions-menu-overlay/20260724-225907-FIX_082_actions_menu_overlay_RendersOutsideTableOverflow`.
- Verified opened menu is attached to `BODY`.
- Verified opened menu uses fixed overlay positioning.
- Verified opened menu is outside `.table-responsive`.
- Verified opened menu does not increase table-responsive scrollable dimensions.

Adjacent menu UI command:

```powershell
dotnet test Portal.UiTests/Portal.UiTests.csproj --settings Portal.UiTests/portal-ui.local.runsettings --filter "FullyQualifiedName~FIX_079_chat_template_actions_menu|FullyQualifiedName~FIX_080_actions_menu_polish|FullyQualifiedName~FIX_081_chat_link_actions_menu|FullyQualifiedName~FIX_062_chat_link_actions_layout|FullyQualifiedName~FB014_SendLinkTemplates|FullyQualifiedName~FB_062_chat_link_qr_code|FullyQualifiedName~FIX_060_qr_preview_error_message"
```

Result: passed 8/8 on 2026-07-24 after updating tests to target the body-level overlay menu by trigger menu id.

## Build

Command:

```powershell
dotnet build Portal/Portal.csproj --no-restore -v minimal
```

Result: passed on 2026-07-24 with existing nullable warnings only.

## Backend Tests

Command:

```powershell
dotnet test Portal.Tests/Portal.Tests.csproj --filter FullyQualifiedName~Portal.Tests.Chats.ChatTemplate
```

Result: passed 12/12 on 2026-07-24 with existing test-project nullable warnings only.

## Scope Checks

- Database project changes: none.
- `.env.example` changes: none.
- Direct Playwright launch outside `UiBrowserLauncher`: clean; `rg -n "Chromium\.LaunchAsync" Portal.UiTests -g "*.cs"` returns only `Portal.UiTests/UiBrowserLauncher.cs`.
- `git diff --check`: passed; only line-ending warnings reported by Git.
- Compose runtime: refreshed through `docker compose -f Util/docker-compose.yml up --build -d`; the stack was already running and was left running.
