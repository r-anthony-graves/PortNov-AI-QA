# Quickstart: FIX-075 Tour tip action row and compact Links URL actions

## Pre-Fix UI Trace

- **Status**: expected fail captured on 2026-07-23.
- **Command**: `dotnet test Portal.UiTests/Portal.UiTests.csproj --no-restore --output TestResults/FIX-075-prefix-escalated/out --results-directory TestResults/FIX-075-prefix-escalated --settings Portal.UiTests/portal-ui.local.runsettings --filter FullyQualifiedName~FIX_075_tour_links_actions --logger "trx;LogFileName=FIX-075-prefix.trx"`.
- **Result**: failed 1/1 with product diagnostics: multi-step actions rendered as `Prev, Next, OK`; `OK` was on a separate row (`37.2px` Y delta); duplicate standalone Links URL was present; icon-only open action was missing.
- **Artifact**: `TestResults/FIX-075-prefix-escalated/FIX-075-prefix.trx`.
- **Note**: an earlier sandboxed run failed before browser startup with `Microsoft.Playwright.TargetClosedException`; the valid trace above was run outside the sandbox because Playwright needs Windows profile/temp path access.

## Post-Fix UI Trace

- **Status**: passed on 2026-07-23.
- **Command**: `dotnet test Portal.UiTests/Portal.UiTests.csproj --no-restore --output TestResults/FIX-075-postfix-2/out --results-directory TestResults/FIX-075-postfix-2 --settings Portal.UiTests/portal-ui.local.runsettings --filter FullyQualifiedName~FIX_075_tour_links_actions --logger "trx;LogFileName=FIX-075-postfix.trx"`.
- **Result**: passed 1/1 after compose rebuild/restart loaded fresh Portal code.
- **Artifact**: `TestResults/FIX-075-postfix-2/FIX-075-postfix.trx`.

## Adjacent UI Trace

- **Batch command**: `dotnet test Portal.UiTests/Portal.UiTests.csproj --no-restore --output TestResults/FIX-075-adjacent/out --results-directory TestResults/FIX-075-adjacent --settings Portal.UiTests/portal-ui.local.runsettings --filter "FullyQualifiedName~FB_067_onboarding_tour|FullyQualifiedName~FIX_073_onboarding_tour_popover_polish|FullyQualifiedName~FIX_074_chat_template_tour_polish|FullyQualifiedName~FB_062_chat_link_qr_code" --logger "trx;LogFileName=FIX-075-adjacent.trx"`.
- **Batch result**: 4/6 passed. `FB_067_onboarding_tour` passed 3/3 and `FIX_074_chat_template_tour_polish` passed 1/1. `FIX_073` hit parallel onboarding DB seed concurrency; `FB_062` hit active tour overlay interference.
- **Rerun FIX-073**: `dotnet test Portal.UiTests/Portal.UiTests.csproj --no-restore --output TestResults/FIX-075-adjacent-FIX073/out --results-directory TestResults/FIX-075-adjacent-FIX073 --settings Portal.UiTests/portal-ui.local.runsettings --filter FullyQualifiedName~FIX_073_onboarding_tour_popover_polish --logger "trx;LogFileName=FIX-075-adjacent-FIX073.trx"` passed 1/1.
- **Rerun FB-062**: `dotnet test Portal.UiTests/Portal.UiTests.csproj --no-restore --output TestResults/FIX-075-adjacent-FB062-2/out --results-directory TestResults/FIX-075-adjacent-FB062-2 --settings Portal.UiTests/portal-ui.local.runsettings --filter FullyQualifiedName~FB_062_chat_link_qr_code --logger "trx;LogFileName=FIX-075-adjacent-FB062.trx"` passed 1/1 after local test cleanup removed active tour DOM before QR clicks.

## Build

- **Status**: passed on 2026-07-23.
- **Command**: `dotnet build Portal/Portal.csproj --no-restore --output TestResults/FIX-075-build/out`.
- **Result**: 0 warnings, 0 errors.

## Additional Checks

- **Compose refresh**: `docker compose -f Util/docker-compose.yml up --build -d` completed; `/Chats` returned HTTP 200 before post-fix rerun.
- **Browser launch contract**: `rg -n "Chromium\.LaunchAsync|UiBrowserLauncher|Playwright\.CreateAsync" Portal.UiTests/FIX-075-tour-links-actions.cs Portal.UiTests/FB-062-chat-link-qr-code.cs Portal.UiTests/FB-067-onboarding-tour.cs Portal.UiTests/FIX-073-onboarding-tour-popover-polish.cs Portal.UiTests/FIX-074-chat-template-tour-polish.cs` shows `Playwright.CreateAsync` plus `UiBrowserLauncher.LaunchAsync`; no direct `Chromium.LaunchAsync`.
- **No schema/env changes**: `git diff --name-only | rg '^(Database/|.*\.sql$|.*\.sqlproj$|.*\.env|.*appsettings|.*env-template|\.env\.example$)'` returned no matches.
- **Whitespace**: `git diff --check` passed.

## Closeout

- **Branch**: `FIX-075-tour-links-actions`.
- **Expected commit**: `fix(FIX-075): tour links actions`.
