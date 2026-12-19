# Quickstart: FIX-073 Onboarding tour popover polish

## Scope

Onboarding tour popovers must use a lighter modal backdrop, anchor Create-page tips to field labels/title elements, fully clean up on final `Next`, render opt-out as warning link `Do not show this tips`, and show a wider centered `OK` button.

Owner updates during implementation:
- `Prev`/`Next` and `OK` must be on different action rows.
- `Prev` and `Next` must be spread left/right within the navigation row.

## Pre-fix UI trace

- **Command**: `dotnet test Portal.UiTests/Portal.UiTests.csproj --no-restore --output TestResults/FIX-073-prefix/out --results-directory TestResults/FIX-073-prefix --settings Portal.UiTests/portal-ui.local.runsettings --filter FullyQualifiedName~FIX_073_onboarding_tour_popover_polish --logger "trx;LogFileName=FIX-073-prefix.trx"`
- **Date**: 2026-07-23
- **Result**: expected fail, 0/1. Assertion captured all owner-reported defects: backdrop opacity `0.62` (> expected `0.45`), Create anchors on `.form-group`, visible `End Tour` button with no `Do not show this tips` link, narrow/right-aligned `OK`, and final `Next` left one visible `.tour-backdrop` after hiding the popover.
- **Artifact**: `TestResults/FIX-073-prefix/FIX-073-prefix.trx`.
- **Runtime note**: `http://localhost:64921/Chats` was down, so compose stack was started with `docker compose -f Util/docker-compose.yml up --build -d`; readiness then returned HTTP 200. UI tests must run outside the filesystem sandbox in this Windows context because Playwright's bundled Node driver needs to resolve `C:\Users\ArtemOganesyan`.

## Separate-row update trace

- **Command**: `dotnet test Portal.UiTests/Portal.UiTests.csproj --no-restore --output TestResults/FIX-073-row-prefix/out --results-directory TestResults/FIX-073-row-prefix --settings Portal.UiTests/portal-ui.local.runsettings --filter FullyQualifiedName~FIX_073_onboarding_tour_popover_polish --logger "trx;LogFileName=FIX-073-row-prefix.trx"`
- **Date**: 2026-07-23
- **Result**: expected fail, 0/1. Extended assertion captured `OK` on the same row as navigation: navigation bottom `446.7`, `OK` top `417.5`.
- **Artifact**: `TestResults/FIX-073-row-prefix/FIX-073-row-prefix.trx`.

## Prev/Next spread update trace

- **Command**: `dotnet test Portal.UiTests/Portal.UiTests.csproj --no-restore --output TestResults/FIX-073-nav-prefix/out --results-directory TestResults/FIX-073-nav-prefix --settings Portal.UiTests/portal-ui.local.runsettings --filter FullyQualifiedName~FIX_073_onboarding_tour_popover_polish --logger "trx;LogFileName=FIX-073-nav-prefix.trx"`
- **Date**: 2026-07-23
- **Result**: expected fail, 0/1. Extended assertion captured `Next` far from the right side (`233.1px` right gap) and only `5px` gap between `Prev` and `Next`.
- **Artifact**: `TestResults/FIX-073-nav-prefix/FIX-073-nav-prefix.trx`.

## Post-fix UI trace

- **Command**: `dotnet test Portal.UiTests/Portal.UiTests.csproj --no-restore --output TestResults/FIX-073-postfix/out --results-directory TestResults/FIX-073-postfix --settings Portal.UiTests/portal-ui.local.runsettings --filter FullyQualifiedName~FIX_073_onboarding_tour_popover_polish --logger "trx;LogFileName=FIX-073-postfix.trx"`
- **Date**: 2026-07-23
- **Result**: passed, 1/1. `/Chats/Create` multi-step tour now uses opacity `0.38`, anchors the three Create tips to `<label>` elements, renders warning link `Do not show this tips`, puts `Prev`/`Next` and centered wider `OK` on separate rows, aligns `Prev` left and `Next` right, and removes both popover and backdrop when `Next` is clicked on the final tip.
- **Artifact**: `TestResults/FIX-073-postfix/FIX-073-postfix.trx`.
- **Runtime note**: compose stack was rebuilt after JS/Razor/CSS changes so post-fix UI tests ran against the updated Portal container.

## Adjacent UI regression

- **Command**: `dotnet test Portal.UiTests/Portal.UiTests.csproj --no-restore --output TestResults/FIX-073-adjacent-FIX071/out --results-directory TestResults/FIX-073-adjacent-FIX071 --settings Portal.UiTests/portal-ui.local.runsettings --filter FullyQualifiedName~FIX_071_onboarding_tour_tip_styles --logger "trx;LogFileName=FIX-073-adjacent-FIX071.trx"`
- **Result**: passed, 1/1. Progress/highlight suppression remains intact; target controls are covered by either the modal backdrop or the tour popover after label-anchor repositioning.
- **Artifact**: `TestResults/FIX-073-adjacent-FIX071/FIX-073-adjacent-FIX071.trx`.
- **Command**: `dotnet test Portal.UiTests/Portal.UiTests.csproj --no-restore --output TestResults/FIX-073-adjacent-FB067/out --results-directory TestResults/FIX-073-adjacent-FB067 --settings Portal.UiTests/portal-ui.local.runsettings --filter FullyQualifiedName~FB_067_onboarding_tour --logger "trx;LogFileName=FIX-073-adjacent-FB067.trx"`
- **Result**: passed, 3/3. First-login/sidebar, single-step `/Chats`, Create multi-step state preservation/button order, opt-out persistence and mobile cleanup still pass with the warning link.
- **Artifact**: `TestResults/FIX-073-adjacent-FB067/FIX-073-adjacent-FB067.trx`.

## Backend tests

- **Command**: `dotnet test Portal.Tests/Portal.Tests.csproj --no-restore --filter "FB067|OnboardingTour"`
- **Date**: 2026-07-23
- **Result**: passed, 15/15. Existing nullable warnings only.

## Build

- **Command**: `dotnet build Portal/Portal.csproj --no-restore --output TestResults/FIX-073-build/out`
- **Date**: 2026-07-23
- **Result**: passed, 0 warnings, 0 errors.

## Verification commands

- `dotnet test Portal.UiTests/Portal.UiTests.csproj --settings Portal.UiTests/portal-ui.local.runsettings --filter FullyQualifiedName~FIX_073_onboarding_tour_popover_polish --logger "trx;LogFileName=FIX-073.trx"`
- `dotnet test Portal.UiTests/Portal.UiTests.csproj --settings Portal.UiTests/portal-ui.local.runsettings --filter FullyQualifiedName~FIX_071_onboarding_tour_tip_styles`
- `dotnet test Portal.UiTests/Portal.UiTests.csproj --settings Portal.UiTests/portal-ui.local.runsettings --filter FullyQualifiedName~FB_067_onboarding_tour`
- `dotnet test Portal.Tests/Portal.Tests.csproj --no-restore --filter "FB067|OnboardingTour"`
- `dotnet build Portal/Portal.csproj --no-restore --output TestResults/FIX-073-build/out`

## No-schema/no-config check

- **Browser launch contract**: passed. `rg -n "Chromium\.LaunchAsync|UiBrowserLauncher|Playwright\.CreateAsync" Portal.UiTests/FIX-073-onboarding-tour-popover-polish.cs Portal.UiTests/FIX-071-onboarding-tour-tip-styles.cs Portal.UiTests/FB-067-onboarding-tour.cs` shows `Playwright.CreateAsync` and `UiBrowserLauncher.LaunchAsync`; no direct `Chromium.LaunchAsync`.
- **Database/env check**: passed. `git diff --name-only -- Database .env.example Portal/.env.example Util/.env.portal.example Util/.env.chatwebapp.example` returned no files.
- **Whitespace check**: passed. `git diff --check` returned exit code 0 with existing Git CRLF normalization warnings only.

## Branch and commit

- **Branch**: `FIX-073-onboarding-tour-popover-polish`
- **Expected commit**: `fix(FIX-073): onboarding tour popover polish`
- **Commit hash**: pending final commit.
