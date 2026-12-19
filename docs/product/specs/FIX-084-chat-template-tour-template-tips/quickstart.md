# Quickstart: FIX-084 Chat Template tour template tips

## Pre-Fix UI Trace

- **Status**: expected fail captured on 2026-07-25.
- **Command**: `dotnet test Portal.UiTests/Portal.UiTests.csproj --no-restore --output TestResults/FIX-084-prefix/out --results-directory TestResults/FIX-084-prefix --settings Portal.UiTests/portal-ui.local.runsettings --filter FullyQualifiedName~FIX_084_chat_template_tour_template_tips --logger "trx;LogFileName=FIX-084-prefix.trx"`.
- **Result**: failed 1/1 with product diagnostics: after `Chat initiator`, current product showed `Save chat template` instead of the requested `Prompt templates` tip.
- **Artifact**: `TestResults/FIX-084-prefix/FIX-084-prefix.trx`.
- **Note**: run outside the filesystem sandbox because Playwright needs Windows browser/profile/temp path access.

## Post-Fix UI Trace

- **Status**: passed on 2026-07-25.
- **Command**: `dotnet test Portal.UiTests/Portal.UiTests.csproj --no-restore --output TestResults/FIX-084-postfix/out --results-directory TestResults/FIX-084-postfix --settings Portal.UiTests/portal-ui.local.runsettings --filter FullyQualifiedName~FIX_084_chat_template_tour_template_tips --logger "trx;LogFileName=FIX-084-postfix.trx"`.
- **Result**: passed 1/1 after adding `Prompt templates` and `User prompts` tour tips before `Save chat template`.
- **Artifact**: `TestResults/FIX-084-postfix/FIX-084-postfix.trx`.

## Backend And Build

- **Focused backend/resource tests**: passed 15/15 on 2026-07-25.
- **Backend command**: `dotnet test Portal.Tests/Portal.Tests.csproj --no-restore --output TestResults/FIX-084-backend/out --results-directory TestResults/FIX-084-backend --filter FullyQualifiedName~Onboarding --logger "trx;LogFileName=FIX-084-backend.trx"`.
- **Backend artifact**: `TestResults/FIX-084-backend/FIX-084-backend.trx`.
- **Portal build**: passed 0 warnings/0 errors on 2026-07-25.
- **Build command**: `dotnet build Portal/Portal.csproj --no-restore --output TestResults/FIX-084-build/out`.
- **Browser launch contract**: `rg -n "Chromium\.LaunchAsync|UiBrowserLauncher|Playwright\.CreateAsync" Portal.UiTests/FIX-084-chat-template-tour-template-tips.cs` shows `Playwright.CreateAsync` plus `UiBrowserLauncher.LaunchAsync`; no direct `Chromium.LaunchAsync`.
- **No schema/env changes**: `git diff --name-only` scan returned `NO_SCHEMA_ENV_DIFF`.
- **Whitespace**: `git diff --check` passed.
- **Compose refresh**: `docker compose -f Util/docker-compose.yml up --build -d` completed before post-fix UI trace; `/Chats` returned HTTP 200.

## Closeout

- **Branch**: `FIX-084-chat-template-tour-template-tips`.
- **Expected commit**: `fix(FIX-084): chat template tour template tips`.
- **Commit**: final branch commit `fix(FIX-084): chat template tour template tips`.
