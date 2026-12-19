# Quickstart: FIX-067 Usage summary card heights

## Scope

Usage & Limits top summary cards should be equal height on desktop while preserving existing data and behavior.

## Pre-fix UI trace

- **Command**: `dotnet test Portal.UiTests/Portal.UiTests.csproj --no-restore --output TestResults/FIX-067-prefix3/out --results-directory TestResults/FIX-067-prefix3 --settings Portal.UiTests/portal-ui.local.runsettings --filter FullyQualifiedName~FIX_067_usage_summary_card_heights --logger "trx;LogFileName=FIX-067-prefix3.trx"`
- **Date**: 2026-07-20
- **Result**: expected fail, 0/1. Geometry assertion captured unequal heights: `Current plan=147.3`, `Current period=156.89`, `Email notifications=128`.
- **Artifact**: `TestResults/FIX-067-prefix3/FIX-067-prefix3.trx`; diagnostic capture under `Portal.UiTests/TestResults/FIX067/`.
- **Runtime note**: `http://localhost:64921/Chats` was initially unavailable; Docker compose was attempted but Docker Desktop daemon was not running, so pre-fix trace used the documented local `dotnet run` fallback on `http://localhost:64921`. Two earlier attempts were infrastructure-only timeouts caused by overly strict `networkidle` waits, not accepted as bug evidence.

## Post-fix UI trace

- **Command**: `dotnet test Portal.UiTests/Portal.UiTests.csproj --no-restore --output TestResults/FIX-067-postfix/out --results-directory TestResults/FIX-067-postfix --settings Portal.UiTests/portal-ui.local.runsettings --filter FullyQualifiedName~FIX_067_usage_summary_card_heights --logger "trx;LogFileName=FIX-067-postfix.trx"`
- **Date**: 2026-07-20
- **Result**: passed, 1/1.
- **Artifact**: `TestResults/FIX-067-postfix/FIX-067-postfix.trx`; diagnostic capture under `Portal.UiTests/TestResults/FIX067/`.

## Build

- **Command**: `dotnet build Portal/Portal.csproj --no-restore --output TestResults/FIX-067-build/out`
- **Date**: 2026-07-20
- **Result**: passed, 0 warnings / 0 errors.
- **Reason for output override**: keep verification output isolated from the temporary local Portal dev server on the normal build output.

## Verification commands

- `dotnet build Portal/Portal.csproj --no-restore`
- `dotnet test Portal.UiTests/Portal.UiTests.csproj --settings Portal.UiTests/portal-ui.local.runsettings --filter FullyQualifiedName~FIX_067_usage_summary_card_heights`

## No-schema/no-config check

- **Browser launch contract**: `rg -n "Chromium\.LaunchAsync|UiBrowserLauncher|Playwright\.CreateAsync" Portal.UiTests/FIX-067-usage-summary-card-heights.cs` showed the test creates Playwright and launches through `UiBrowserLauncher`; no direct `Chromium.LaunchAsync` call.
- **Database/env check**: `git diff --name-only -- Database .env.example Portal/.env.example Util/.env.portal.example` returned no files.
- **Whitespace check**: `git diff --check` passed with line-ending warnings only.

## Branch and commit

- **Branch**: `FIX-067-usage-summary-card-heights`
- **Expected commit**: `fix(FIX-067): usage summary card heights`
- **Commit hash**: recorded in the final Codex response after commit creation.
