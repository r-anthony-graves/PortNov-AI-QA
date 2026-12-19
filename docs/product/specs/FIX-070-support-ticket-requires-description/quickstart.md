# Quickstart: FIX-070 Support ticket requires description

## Scope

Help & Technical support chat must ask for the new problem description when a user starts a support ticket after ordinary support-chat history. Old non-ticket messages must not become the new ticket problem description.

## Pre-fix UI trace

- **Command**: `dotnet test Portal.UiTests/Portal.UiTests.csproj --no-restore --output TestResults/FIX-070-prefix2/out --results-directory TestResults/FIX-070-prefix2 --settings Portal.UiTests/portal-ui.local.runsettings --filter FullyQualifiedName~FIX_070_support_ticket_requires_description --logger "trx;LogFileName=FIX-070-prefix2.trx"`
- **Date**: 2026-07-22
- **Result**: expected fail, 0/1. Assertion captured that after a normal support-chat question and then `create ticket`, the UI did not show `describe the problem`, proving old non-ticket history was reused as problem description.
- **Artifact**: `TestResults/FIX-070-prefix2/FIX-070-prefix2.trx`.
- **Runtime note**: `http://localhost:64921/Chats` was not running, so compose stack was started with `docker compose -f Util/docker-compose.yml up --build -d`. One earlier sandboxed UI attempt failed before page interaction at `Playwright.CreateAsync()` with `TargetClosedException`; accepted pre-fix trace was rerun outside sandbox.

## Post-fix UI trace

- **Command**: `dotnet test Portal.UiTests/Portal.UiTests.csproj --no-restore --output TestResults/FIX-070-postfix/out --results-directory TestResults/FIX-070-postfix --settings Portal.UiTests/portal-ui.local.runsettings --filter FullyQualifiedName~FIX_070_support_ticket_requires_description --logger "trx;LogFileName=FIX-070-postfix.trx"`
- **Date**: 2026-07-22
- **Result**: passed, 1/1. After a normal support-chat question and then `create ticket`, the UI shows a fresh problem-description prompt instead of asking for criticality.
- **Artifact**: `TestResults/FIX-070-postfix/FIX-070-postfix.trx`.
- **Runtime note**: compose stack was stopped after post-fix UI verification with `docker compose -f Util/docker-compose.yml down`.

## Backend tests

- **Command**: `dotnet test Portal.Tests/Portal.Tests.csproj --no-restore --filter "FB066|FIX070"`
- **Date**: 2026-07-22
- **Result**: passed, 35/35. Existing nullable warnings only.

## Build

- **Command**: `dotnet build Portal/Portal.csproj --no-restore --output TestResults/FIX-070-build/out`
- **Date**: 2026-07-22
- **Result**: passed, 0 warnings, 0 errors.

## Verification commands

- `dotnet test Portal.Tests/Portal.Tests.csproj --no-restore --filter "FB066|FIX070"`
- `dotnet build Portal/Portal.csproj --no-restore --output TestResults/FIX-070-build/out`
- `dotnet test Portal.UiTests/Portal.UiTests.csproj --settings Portal.UiTests/portal-ui.local.runsettings --filter FullyQualifiedName~FIX_070_support_ticket_requires_description --logger "trx;LogFileName=FIX-070.trx"`

## No-schema/no-config check

- **Browser launch contract**: passed. `rg -n "Chromium\.LaunchAsync|UiBrowserLauncher|Playwright\.CreateAsync" Portal.UiTests/FIX-070-support-ticket-requires-description.cs` shows `Playwright.CreateAsync` and `UiBrowserLauncher.LaunchAsync`; no direct `Chromium.LaunchAsync`.
- **Database/env check**: passed. `git diff --name-only -- Database .env.example Portal/.env.example Util/.env.portal.example` returned no files.
- **Whitespace check**: passed. `git diff --check` returned exit code 0 with existing Git CRLF normalization warnings only.

## Branch and commit

- **Branch**: `FIX-070-support-ticket-requires-description`
- **Expected commit**: `fix(FIX-070): support ticket requires description`
- **Commit hash**: recorded in the final Codex response after commit creation.
