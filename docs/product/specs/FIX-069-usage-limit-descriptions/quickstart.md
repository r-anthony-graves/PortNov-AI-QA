# Quickstart: FIX-069 Usage limit descriptions

## Scope

Usage & Limits `Limits` table should show a customer-facing title and short description for every known usage limit/capability, without visible technical keys in the first column.

## Pre-fix UI trace

- **Command**: `dotnet test Portal.UiTests/Portal.UiTests.csproj --no-restore --output TestResults/FIX-069-prefix3/out --results-directory TestResults/FIX-069-prefix3 --settings Portal.UiTests/portal-ui.local.runsettings --filter FullyQualifiedName~FIX_069_usage_limit_descriptions --logger "trx;LogFileName=FIX-069-prefix3.trx"`
- **Date**: 2026-07-22
- **Result**: expected fail, 0/1. Assertion captured visible technical key in the first `Limit` cell: `Monthly chat messages MonthlyMessages ...`.
- **Artifact**: `TestResults/FIX-069-prefix3/FIX-069-prefix3.trx`; diagnostic capture under `Portal.UiTests/TestResults/FIX069/`.
- **Runtime note**: `http://localhost:64921/Chats` returned 200, so compose was not started. Two earlier sandboxed UI attempts failed before page load at `Playwright.CreateAsync()` because Node/Playwright could not access `C:\Users\ArtemOganesyan` (`EPERM`); the accepted pre-fix trace was rerun outside sandbox.

## Post-fix UI trace

- **Command**: `dotnet test Portal.UiTests/Portal.UiTests.csproj --no-restore --output TestResults/FIX-069-postfix3/out --results-directory TestResults/FIX-069-postfix3 --settings Portal.UiTests/portal-ui.local.runsettings --filter FullyQualifiedName~FIX_069_usage_limit_descriptions --logger "trx;LogFileName=FIX-069-postfix3.trx"`
- **Date**: 2026-07-22
- **Result**: passed, 1/1. The table shows approved names and descriptions, and the first column no longer renders internal keys such as `MonthlyMessages`, `CampaignContacts`, `ChatBranding`, `DialogExport`, `EventEmailNotifications`, `EventWebhooks`, or `WebhookExport`.
- **Artifact**: `TestResults/FIX-069-postfix3/FIX-069-postfix3.trx`; diagnostic capture under `Portal.UiTests/TestResults/FIX069/`.

## Backend tests

- **Command**: `dotnet test Portal.Tests/Portal.Tests.csproj --no-restore --filter "UsageLimitOverviewServiceTests|UsageLimitSchemaTests"`
- **Date**: 2026-07-22
- **Result**: passed, 7/7.

## Build

- **Command**: `dotnet build Portal/Portal.csproj --no-restore --output TestResults/FIX-069-build2/out`
- **Date**: 2026-07-22
- **Result**: passed, 0 warnings, 0 errors.

## Verification commands

- `dotnet test Portal.Tests/Portal.Tests.csproj --no-restore --filter "UsageLimitOverviewServiceTests|UsageLimitSchemaTests"`
- `dotnet build Portal/Portal.csproj --no-restore --output TestResults/FIX-069-build2/out`
- `dotnet test Portal.UiTests/Portal.UiTests.csproj --no-restore --output TestResults/FIX-069-postfix3/out --results-directory TestResults/FIX-069-postfix3 --settings Portal.UiTests/portal-ui.local.runsettings --filter FullyQualifiedName~FIX_069_usage_limit_descriptions --logger "trx;LogFileName=FIX-069-postfix3.trx"`

## No-schema/no-config check

- **Browser launch contract**: passed. `rg -n "Chromium\.LaunchAsync|UiBrowserLauncher|Playwright\.CreateAsync" Portal.UiTests/FIX-069-usage-limit-descriptions.cs` finds `UiBrowserLauncher.LaunchAsync(...)` and no direct `Chromium.LaunchAsync(...)`.
- **Database/env check**: passed. `git diff --name-only -- Database/dbo/Tables Database/Database.sqlproj .env.example Portal/.env.example Util/.env.portal.example` returned no changes; only `Database/dbo/PostDeployment/SeedSettings.sql` display copy is in scope.
- **Whitespace check**: passed. `git diff --check` reported no whitespace errors; Git printed line-ending normalization warnings for modified text files.

## Branch and commit

- **Branch**: `FIX-069-usage-limit-descriptions`
- **Expected commit**: `fix(FIX-069): usage limit descriptions`
- **Commit hash**: recorded in final response after commit creation.
