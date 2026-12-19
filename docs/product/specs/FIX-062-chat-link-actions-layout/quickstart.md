# Quickstart: FIX-062 Chat link actions layout

Work on branch `FIX-062-chat-link-actions-layout`.

## Verification Plan

1. Check `http://localhost:64921/Chats`.
2. If Portal is not running, start the compose stack:
   `docker compose -f Util/docker-compose.yml up --build -d`
3. Run pre-fix UI regression:
   `dotnet test Portal.UiTests/Portal.UiTests.csproj --settings Portal.UiTests/portal-ui.local.runsettings --filter FullyQualifiedName~FIX_062_chat_link_actions_layout`
4. Implement Razor/CSS-only action grid fix.
5. Run relevant backend/build checks:
   `dotnet test Portal.Tests/Portal.Tests.csproj --filter "ChatLink"`
   `dotnet build Portal/Portal.csproj --no-restore`
6. Run post-fix UI regression:
   `dotnet test Portal.UiTests/Portal.UiTests.csproj --settings Portal.UiTests/portal-ui.local.runsettings --filter FullyQualifiedName~FIX_062_chat_link_actions_layout`
7. If compose was started only for this fix, stop it:
   `docker compose -f Util/docker-compose.yml down`

## Pre-fix UI Evidence

- **Date.**: 2026-07-08.
- **Readiness**: `Invoke-WebRequest http://localhost:64921/Chats -MaximumRedirection 0` returned HTTP 302, so local Portal was running.
- **Team.**: `dotnet test Portal.UiTests/Portal.UiTests.csproj --settings Portal.UiTests/portal-ui.local.runsettings --filter FullyQualifiedName~FIX_062_chat_link_actions_layout --logger "trx;LogFileName=FIX-062-prefix.trx" --artifacts-path "$env:TEMP\Portal-FIX-062-artifacts"`.
- **Result**: expected fail, 1/1 failed before production change.
- **Fail assertion**: `Actions should render as a dedicated two-column action grid.` because `.chat-link-actions-grid` is absent in the current icon-only inline Actions cell.
- **Artifact**: `Portal.UiTests/TestResults/FIX-062-prefix.trx`.
- **Local note**: default-output `dotnet test` was blocked by existing Visual Studio/IIS Express lock on `Portal/bin/Debug/net8.0/Portal.dll`; the recorded run used `--artifacts-path` outside locked `bin`.

## Post-fix UI Evidence

- **Date.**: 2026-07-08.
- **Team.**: `dotnet test Portal.UiTests/Portal.UiTests.csproj --settings Portal.UiTests/portal-ui.local.runsettings --filter FullyQualifiedName~FIX_062_chat_link_actions_layout --logger "trx;LogFileName=FIX-062-postfix.trx" --artifacts-path "$env:TEMP\Portal-FIX-062-artifacts"`.
- **Result**: passed, 1/1.
- **Artifact**: `Portal.UiTests/TestResults/FIX-062-postfix.trx`.
- **Adjacent UI command**: `dotnet test Portal.UiTests/Portal.UiTests.csproj --settings Portal.UiTests/portal-ui.local.runsettings --filter "FullyQualifiedName~FIX_061_chat_link_password_switch|FullyQualifiedName~FB_062_chat_link_qr_code" --logger "trx;LogFileName=FIX-062-adjacent-ui.trx" --artifacts-path "$env:TEMP\Portal-FIX-062-artifacts"`.
- **Adjacent UI result**: passed, 2/2.
- **Adjacent UI artifact**: `Portal.UiTests/TestResults/FIX-062-adjacent-ui.trx`.

## Backend and Build Checks

- **Focused backend command**: `dotnet test Portal.Tests/Portal.Tests.csproj --no-build --filter "FullyQualifiedName~ChatLinkValidation|FullyQualifiedName~ChatLinkAuthorization|FullyQualifiedName~LinkIdentifierGenerator|FullyQualifiedName~FB062_ChatLinkQrCode" --logger "trx;LogFileName=FIX-062-portal-focused.trx"`.
- **Focused backend result**: passed, 28/28.
- **Focused backend artifact**: `Portal.Tests/TestResults/FIX-062-portal-focused.trx`.
- **Broad ChatLink note**: `dotnet test Portal.Tests/Portal.Tests.csproj --no-build --filter "ChatLink" --logger "trx;LogFileName=FIX-062-portal-tests-nobuild.trx"` ran 50 tests: 48 passed, 2 failed on existing schema string expectations unrelated to FIX-062 (`https://chatby.link` seed string and `[DeletedUtc] DATETIME2(7) NULL` spacing). Artifact: `Portal.Tests/TestResults/FIX-062-portal-tests-nobuild.trx`.
- **Build command**: `dotnet build Portal/Portal.csproj --artifacts-path "$env:TEMP\Portal-FIX-062-build-artifacts"`.
- **Build result**: passed, 37 existing nullable warnings / 0 errors.

## Static and Safety Checks

- `Portal.UiTests/FIX-062-chat-link-actions-layout.cs` uses `UiBrowserLauncher`; direct `Chromium.LaunchAsync(...)` calls remain only in `Portal.UiTests/UiBrowserLauncher.cs`.
- `Portal/Views/Chats/_LinksTab.cshtml` has no native `alert(`, `confirm(` or `window.confirm`.
- No Database project, EF model, `.env.example`, secret/config or logging changes.
- State-changing actions continue to use existing POST forms, antiforgery tokens and shared `data-confirm-form` confirmation dialog.

## Branch and Commit

- Branch: `FIX-062-chat-link-actions-layout`
- Expected commit: `fix(FIX-062): chat-link-actions-layout`
- Final commit hash is reported in the final response.
