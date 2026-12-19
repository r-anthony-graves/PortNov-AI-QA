# Quickstart: FIX-063 Chat link edit modal

Work on branch `FIX-063-chat-link-edit-modal`.

## Scope

- Replace `Edit Link` expanded/collapse table row with a Bootstrap/INSPINIA modal dialog.
- Preserve existing update route, field names, antiforgery token, password switch behavior, button icon/color, and other Actions.
- No Database, `.env`, backend route, or frontend pipeline changes.

## Readiness

1. Check Portal:
   `Invoke-WebRequest -Uri http://localhost:64921/Chats -MaximumRedirection 0`
2. If Portal is not available, run:
   `docker compose -f Util/docker-compose.yml up --build -d`
3. Run UI tests with:
   `dotnet test Portal.UiTests/Portal.UiTests.csproj --settings Portal.UiTests/portal-ui.local.runsettings --filter <filter> --artifacts-path "$env:TEMP\Portal-FIX-063-artifacts"`

## Pre-fix UI trace

- **Readiness**: `Invoke-WebRequest -Uri http://localhost:64921/Chats -MaximumRedirection 0` returned `HTTP 302`.
- **Portal startup note**: Docker daemon was unavailable (`dockerDesktopLinuxEngine` pipe missing), so Portal was started with fallback `ASPNETCORE_URLS=http://localhost:64921 ASPNETCORE_ENVIRONMENT=Development dotnet run --project Portal/Portal.csproj --no-launch-profile`.
- **Command**: `dotnet test Portal.UiTests/Portal.UiTests.csproj --settings Portal.UiTests/portal-ui.local.runsettings --filter FullyQualifiedName~FIX_063_chat_link_edit_modal --logger "trx;LogFileName=FIX-063-prefix.trx" --artifacts-path "$env:TEMP\Portal-FIX-063-artifacts"`.
- **Expected diagnostic**: `FIX_063_chat_link_edit_modal` fails because `Edit Link` still uses `data-toggle="collapse"` and `#edit-link-{id}` instead of modal dialog.
- **Result**: failed as expected, 0 passed / 1 failed. Assertion: expected `data-toggle` = `modal`, actual `collapse`.
- **Artifact**: `Portal.UiTests/TestResults/FIX-063-prefix.trx`.

## Post-fix UI trace

- **Command**: `dotnet test Portal.UiTests/Portal.UiTests.csproj --settings Portal.UiTests/portal-ui.local.runsettings --filter FullyQualifiedName~FIX_063_chat_link_edit_modal --logger "trx;LogFileName=FIX-063-postfix.trx" --artifacts-path "$env:TEMP\Portal-FIX-063-artifacts"`.
- **Expected result**: `FIX_063_chat_link_edit_modal` passes; modal visible after clicking `Edit Link`, form fields are present, and inline expanded row is absent.
- **Result**: passed, 1/1.
- **Artifact**: `Portal.UiTests/TestResults/FIX-063-postfix.trx`.
- **Note**: two earlier post-fix attempts failed on over-strict test assertions (`UpdateLink` literal in conventional route and strict Cancel selector); the test was corrected to assert the actual route pattern `/Links/{linkId}/Update` and modal footer controls.
- **Adjacent UI command**: `dotnet test Portal.UiTests/Portal.UiTests.csproj --settings Portal.UiTests/portal-ui.local.runsettings --filter "FullyQualifiedName~FIX_061_chat_link_password_switch|FullyQualifiedName~FB_062_chat_link_qr_code" --logger "trx;LogFileName=FIX-063-adjacent-ui.trx" --artifacts-path "$env:TEMP\Portal-FIX-063-artifacts"`.
- **Adjacent UI result**: passed, 2/2.
- **Adjacent UI artifact**: `Portal.UiTests/TestResults/FIX-063-adjacent-ui.trx`.
- **FIX-062 layout note**: `Portal.UiTests/FIX-062-chat-link-actions-layout.cs` selector was updated from collapse target to modal target. Full FIX-062 layout run was not mixed into this closeout because the working tree had pre-existing local action label/color edits outside FIX-063 scope.

## Backend/build checks

- **Focused backend command**: `dotnet test Portal.Tests/Portal.Tests.csproj --no-build --filter "FullyQualifiedName~ChatLinkValidation|FullyQualifiedName~ChatLinkAuthorization|FullyQualifiedName~LinkIdentifierGenerator|FullyQualifiedName~FB062_ChatLinkQrCode" --logger "trx;LogFileName=FIX-063-portal-focused.trx"`.
- **Focused backend result**: passed, 28/28.
- **Focused backend artifact**: `Portal.Tests/TestResults/FIX-063-portal-focused.trx`.
- **Build command**: `dotnet build Portal/Portal.csproj --artifacts-path "$env:TEMP\Portal-FIX-063-build-artifacts"`.
- **Build result**: passed, 37 existing nullable warnings / 0 errors.

## Static checks

- `Portal.UiTests/FIX-063-chat-link-edit-modal.cs` must use `UiBrowserLauncher`; no direct `playwright.Chromium.LaunchAsync(...)`.
- `Portal/Views/Chats/_LinksTab.cshtml` must not add native `alert(` or `confirm(`.
- No Database, `.env`, SQL security binding, or schema files should change.
- Result: direct `Chromium.LaunchAsync(...)` found only in `Portal.UiTests/UiBrowserLauncher.cs`; no native alert/confirm matches in changed Links markup; `git diff --name-only` shows no Database/env/schema files.

## Commit

- Branch: `FIX-063-chat-link-edit-modal`
- Expected commit: `fix(FIX-063): chat-link-edit-modal`
