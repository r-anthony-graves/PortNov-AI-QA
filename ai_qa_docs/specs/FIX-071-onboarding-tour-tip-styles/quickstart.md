# Quickstart: FIX-071 Onboarding tour tip styles

## Scope

All onboarding tour tips must render without the Bootstrap Tour green progress bar/progress text and without a white target highlight/background. Existing popover copy, buttons, navigation and per-user state behavior remain unchanged.

## Pre-fix UI trace

- **Command**: `dotnet test Portal.UiTests/Portal.UiTests.csproj --no-restore --output TestResults/FIX-071-prefix/out --results-directory TestResults/FIX-071-prefix --settings Portal.UiTests/portal-ui.local.runsettings --filter FullyQualifiedName~FIX_071_onboarding_tour_tip_styles --logger "trx;LogFileName=FIX-071-prefix.trx"`
- **Date**: 2026-07-22
- **Result**: expected fail, 0/1. Assertion captured two progress elements inside the onboarding popover (`.progress` and `.progress-bar`), proving the Bootstrap Tour progress UI is rendered before the fix.
- **Artifact**: `TestResults/FIX-071-prefix/FIX-071-prefix.trx`.
- **Runtime note**: `http://localhost:64921/Chats` was not running, so compose stack was started with `docker compose -f Util/docker-compose.yml up --build -d`; readiness then returned HTTP 200.

## Post-fix UI trace

- **Command**: `dotnet test Portal.UiTests/Portal.UiTests.csproj --no-restore --output TestResults/FIX-071-postfix/out --results-directory TestResults/FIX-071-postfix --settings Portal.UiTests/portal-ui.local.runsettings --filter FullyQualifiedName~FIX_071_onboarding_tour_tip_styles --logger "trx;LogFileName=FIX-071-postfix.trx"`
- **Date**: 2026-07-22
- **Result**: passed, 1/1. `/Chats/Create` multi-step onboarding tour rendered without progress bar/progress text and without visible target highlight/background on the Title, Bot initiator and Opening message steps.
- **Artifact**: `TestResults/FIX-071-postfix/FIX-071-postfix.trx`.
- **Runtime note**: compose stack was rebuilt after the JS/CSS fix and stopped after final UI verification with `docker compose -f Util/docker-compose.yml down`.

## Modal backdrop follow-up trace

- **Owner report**: after the first FIX-071 commit, the modal background appeared and immediately disappeared, leaving underlying page controls available while the tip was visible.
- **Pre-fix command**: `dotnet test Portal.UiTests/Portal.UiTests.csproj --no-restore --output TestResults/FIX-071-modal-prefix/out --results-directory TestResults/FIX-071-modal-prefix --settings Portal.UiTests/portal-ui.local.runsettings --filter FullyQualifiedName~FIX_071_onboarding_tour_tip_styles --logger "trx;LogFileName=FIX-071-modal-prefix.trx"`
- **Date**: 2026-07-22
- **Pre-fix result**: expected fail, 0/1. Strengthened assertion captured `.tour-backdrop:visible` count 0, reproducing the missing modal backdrop/page-blocking regression.
- **Pre-fix artifact**: `TestResults/FIX-071-modal-prefix/FIX-071-modal-prefix.trx`.
- **Post-fix command**: `dotnet test Portal.UiTests/Portal.UiTests.csproj --no-restore --output TestResults/FIX-071-modal-postfix/out --results-directory TestResults/FIX-071-modal-postfix --settings Portal.UiTests/portal-ui.local.runsettings --filter FullyQualifiedName~FIX_071_onboarding_tour_tip_styles --logger "trx;LogFileName=FIX-071-modal-postfix.trx"`
- **Post-fix result**: passed, 1/1. The tour keeps a visible modal `.tour-backdrop`, underlying target controls are covered by the backdrop, progress UI remains absent, and `.tour-highlight` / `.tour-highlight-element` are not visible/applied.
- **Post-fix artifact**: `TestResults/FIX-071-modal-postfix/FIX-071-modal-postfix.trx`.

## Adjacent UI regression

- **Command**: `dotnet test Portal.UiTests/Portal.UiTests.csproj --no-restore --output TestResults/FIX-071-adjacent/out --results-directory TestResults/FIX-071-adjacent --settings Portal.UiTests/portal-ui.local.runsettings --filter FullyQualifiedName~FB_067_onboarding_tour --logger "trx;LogFileName=FIX-071-adjacent-FB067.trx"`
- **Date**: 2026-07-22
- **Result**: passed, 3/3. Existing first-login/sidebar, `/Chats`, Create-page multi-step, mobile viewport and cleanup checks still pass.
- **Follow-up command**: `dotnet test Portal.UiTests/Portal.UiTests.csproj --no-restore --output TestResults/FIX-071-modal-adjacent/out --results-directory TestResults/FIX-071-modal-adjacent --settings Portal.UiTests/portal-ui.local.runsettings --filter FullyQualifiedName~FB_067_onboarding_tour --logger "trx;LogFileName=FIX-071-modal-adjacent-FB067.trx"`
- **Follow-up result**: passed, 3/3 after restoring modal backdrop and suppressing only target highlight.

## Backend tests

- **Command**: `dotnet test Portal.Tests/Portal.Tests.csproj --no-restore --filter "FB067|OnboardingTour"`
- **Date**: 2026-07-22
- **Result**: passed, 15/15. Existing nullable warnings only.
- **Follow-up result**: passed again, 15/15 after modal-backdrop adjustment. Existing nullable warnings only.

## Build

- **Command**: `dotnet build Portal/Portal.csproj --no-restore --output TestResults/FIX-071-build/out`
- **Date**: 2026-07-22
- **Result**: passed, 0 warnings, 0 errors.
- **Follow-up command**: `dotnet build Portal/Portal.csproj --no-restore --output TestResults/FIX-071-modal-build/out`
- **Follow-up result**: passed, 0 warnings, 0 errors.

## Verification commands

- `dotnet test Portal.Tests/Portal.Tests.csproj --no-restore --filter "FB067|OnboardingTour"`
- `dotnet build Portal/Portal.csproj --no-restore --output TestResults/FIX-071-build/out`
- `dotnet test Portal.UiTests/Portal.UiTests.csproj --settings Portal.UiTests/portal-ui.local.runsettings --filter FullyQualifiedName~FIX_071_onboarding_tour_tip_styles --logger "trx;LogFileName=FIX-071.trx"`
- `dotnet test Portal.UiTests/Portal.UiTests.csproj --settings Portal.UiTests/portal-ui.local.runsettings --filter FullyQualifiedName~FB_067_onboarding_tour`

## No-schema/no-config check

- **Browser launch contract**: passed. `rg -n "Chromium\.LaunchAsync|UiBrowserLauncher|Playwright\.CreateAsync" Portal.UiTests/FIX-071-onboarding-tour-tip-styles.cs` shows `Playwright.CreateAsync` and `UiBrowserLauncher.LaunchAsync`; no direct `Chromium.LaunchAsync`.
- **Database/env check**: passed. `git diff --name-only -- Database .env.example Portal/.env.example Util/.env.portal.example` returned no files.
- **Whitespace check**: passed. `git diff --check` returned exit code 0 with existing Git CRLF normalization warnings only.

## Branch and commit

- **Branch**: `FIX-071-onboarding-tour-tip-styles`
- **Expected commit**: `fix(FIX-071): onboarding tour tip styles`
- **Commit hash**: pending final commit.
