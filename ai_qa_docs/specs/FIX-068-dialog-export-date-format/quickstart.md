# Quickstart: FIX-068 Dialog Export date format

## Scope

Dialog Export preview and downloaded local timestamp columns should use compact browser-local formatting: `MM/dd/yyyy h:mm tt (TZ)`, e.g. `09/07/2026 4:38 AM (PDT)`. Explicit UTC audit columns remain unchanged.

## Pre-fix UI trace

- **Command**: `dotnet test Portal.UiTests/Portal.UiTests.csproj --no-restore --output TestResults/FIX-068-prefix3/out --results-directory TestResults/FIX-068-prefix3 --settings Portal.UiTests/portal-ui.local.runsettings --filter FullyQualifiedName~FIX_068_dialog_export_date_format --logger "trx;LogFileName=FIX-068-prefix3.trx"`
- **Date**: 2026-07-22
- **Result**: expected fail, 0/1. Assertion captured old long timestamp format: expected `09/07/2026 4:38 AM (PDT)`, actual `Sep 7, 2026, 4:38 AM PDT (UTC-07:00)`.
- **Artifact**: `TestResults/FIX-068-prefix3/FIX-068-prefix3.trx`.
- **Runtime note**: `http://localhost:64921/Chats` was initially unavailable; compose stack was started with `docker compose -f Util/docker-compose.yml up --build -d`, then `/Chats` returned HTTP 200. Two earlier attempts were infrastructure/test-helper issues (`NetworkIdle` timeout and overly broad `T` detection in `PDT`), not accepted as bug evidence.

## Post-fix UI trace

- **Command**: `dotnet test Portal.UiTests/Portal.UiTests.csproj --no-restore --output TestResults/FIX-068-postfix/out --results-directory TestResults/FIX-068-postfix --settings Portal.UiTests/portal-ui.local.runsettings --filter FullyQualifiedName~FIX_068_dialog_export_date_format --logger "trx;LogFileName=FIX-068-postfix.trx"`
- **Date**: 2026-07-22
- **Result**: passed, 1/1.
- **Artifact**: `TestResults/FIX-068-postfix/FIX-068-postfix.trx`.
- **Runtime note**: compose stack was rebuilt after production changes so the post-fix UI test used updated Razor/JS assets; stack was stopped with `docker compose -f Util/docker-compose.yml down` after UI verification.

## Backend tests

- **Command**: `dotnet test Portal.Tests/Portal.Tests.csproj --no-restore --output TestResults/FIX-068-backend/out --results-directory TestResults/FIX-068-backend --filter "FullyQualifiedName~FB064_DialogExportLocalColumns|FullyQualifiedName~FB064_TimeContext" --logger "trx;LogFileName=FIX-068-backend.trx"`
- **Date**: 2026-07-22
- **Result**: passed, 7/7. Existing nullable warnings appeared during compile; no test failures.
- **Artifact**: `TestResults/FIX-068-backend/FIX-068-backend.trx`.

## Build

- **Command**: `dotnet build Portal/Portal.csproj --no-restore --output TestResults/FIX-068-build/out`
- **Date**: 2026-07-22
- **Result**: passed, 0 warnings / 0 errors.

## Verification commands

- `dotnet test Portal.Tests/Portal.Tests.csproj --no-restore --filter "FullyQualifiedName~FB064_DialogExportLocalColumns"`
- `dotnet build Portal/Portal.csproj --no-restore`
- `dotnet test Portal.UiTests/Portal.UiTests.csproj --settings Portal.UiTests/portal-ui.local.runsettings --filter FullyQualifiedName~FIX_068_dialog_export_date_format`

## No-schema/no-config check

- **Browser launch contract**: `rg -n "Chromium\.LaunchAsync|UiBrowserLauncher|Playwright\.CreateAsync" Portal.UiTests/FIX-068-dialog-export-date-format.cs` showed the test creates Playwright and launches through `UiBrowserLauncher`; no direct `Chromium.LaunchAsync` call.
- **Database/env check**: `git diff --name-only -- Database .env.example Portal/.env.example Util/.env.portal.example` returned no files.
- **Whitespace check**: `git diff --check` passed with line-ending warnings only.

## Branch and commit

- **Branch**: `FIX-068-dialog-export-date-format`
- **Expected commit**: `fix(FIX-068): dialog export date format`
- **Commit hash**: recorded in the final Codex response after commit creation.
