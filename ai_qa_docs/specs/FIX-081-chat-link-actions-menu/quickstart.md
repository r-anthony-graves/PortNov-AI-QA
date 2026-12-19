# Quickstart: FIX-081 Chat Template Links actions menu

## Branch

- Branch: `FIX-081-chat-link-actions-menu`
- Expected final commit: `fix(FIX-081): chat-link-actions-menu`

## Pre-Fix UI Verification

Command:

```powershell
dotnet test Portal.UiTests/Portal.UiTests.csproj --settings Portal.UiTests/portal-ui.local.runsettings --filter FullyQualifiedName~FIX_081_chat_link_actions_menu
```

Result: failed as expected on 2026-07-24 before production changes.

- Failure: Links row Actions cell still renders legacy `.chat-link-actions-grid`.
- Failure: Links row Actions cell still renders 6 legacy action buttons.
- Failure: Links row Actions cell does not render a reusable `ActionsMenuButton` trigger.
- Artifact: `Portal.UiTests/TestResults/FIX-081-chat-link-actions-menu/20260724-221152-FIX_081_chat_link_actions_menu_RendersLinksActionsMenu`.
- Build during test completed with existing nullable warnings only before the UI assertion failed.

## Post-Fix UI Verification

Command:

```powershell
dotnet test Portal.UiTests/Portal.UiTests.csproj --settings Portal.UiTests/portal-ui.local.runsettings --filter FullyQualifiedName~FIX_081_chat_link_actions_menu
```

Result: passed on 2026-07-24.

- Artifact: `Portal.UiTests/TestResults/FIX-081-chat-link-actions-menu/20260724-222321-FIX_081_chat_link_actions_menu_RendersLinksActionsMenu`.
- Verified one reusable `ActionsMenuButton` in the Links row Actions cell.
- Verified no legacy `.chat-link-actions-grid` remains in the Links row Actions cell.
- Verified dropdown items for `Send Link`, `Create QR`, `Edit Link`, `Regenerate`, `Disable Link` and `Delete Link`.

Adjacent Links action UI command:

```powershell
dotnet test Portal.UiTests/Portal.UiTests.csproj --settings Portal.UiTests/portal-ui.local.runsettings --filter "FullyQualifiedName~FB014_SendLinkTemplates|FullyQualifiedName~FB_062_chat_link_qr_code|FullyQualifiedName~FIX_060_qr_preview_error_message|FullyQualifiedName~FIX_062_chat_link_actions_layout"
```

Result: passed 5/5 on 2026-07-24.

## Build

Command:

```powershell
dotnet build Portal/Portal.csproj --no-restore -v minimal
```

Result: passed on 2026-07-24 with 0 warnings / 0 errors.

## Backend Tests

Focused chat template command:

```powershell
dotnet test Portal.Tests/Portal.Tests.csproj --filter FullyQualifiedName~Portal.Tests.Chats.ChatTemplate
```

Result: passed 12/12 on 2026-07-24.

Focused chat link command:

```powershell
dotnet test Portal.Tests/Portal.Tests.csproj --filter "FullyQualifiedName~Portal.Tests.ChatLinks.FB062|FullyQualifiedName~Portal.Tests.ChatLinks.ChatLinkValidation|FullyQualifiedName~Portal.Tests.ChatLinks.LinkIdentifier"
```

Result: passed 20/20 on 2026-07-24.

Additional note: a broader `FullyQualifiedName~ChatLink` backend filter was also tried and failed 4/50 in unrelated existing schema/security snapshot tests. The failures were not caused by the Links actions menu change.

## Scope Checks

- Database project changes: none.
- `.env.example` changes: none.
- Direct Playwright launch outside `UiBrowserLauncher`: clean; `rg -n "Chromium\.LaunchAsync" Portal.UiTests -g "*.cs"` returns only `Portal.UiTests/UiBrowserLauncher.cs`.
- `git diff --check`: passed; only line-ending warnings reported by Git.
