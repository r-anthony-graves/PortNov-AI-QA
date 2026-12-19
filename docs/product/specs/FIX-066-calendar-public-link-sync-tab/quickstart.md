# Quickstart: FIX-066 Calendar Public Link Sync tab

## Scope

Calendar detail should expose Public Link controls through a dedicated `Sync` tab. Existing Public Link behavior remains unchanged.

## Pre-fix UI trace

- **Command**: `dotnet test Portal.UiTests/Portal.UiTests.csproj --no-restore --output TestResults/FIX-066-prefix/out --settings Portal.UiTests/portal-ui.local.runsettings --filter FullyQualifiedName~FIX_066_calendar_public_link_sync_tab --logger "trx;LogFileName=FIX-066-prefix.trx"`
- **Date**: 2026-07-15
- **Result**: expected fail, 0/1. Assertion captured missing `Sync` tab on `/Calendars/{id}?tab=sync`; rendered tab bar contained `Calendar`, `Events`, `Settings`, `Add event`.
- **Artifact**: `Portal.UiTests/TestResults/FIX-066-prefix.trx`
- **Note**: first sandboxed run failed before browser initialization with `Playwright.TargetClosedException`; escalated rerun produced the recorded UI assertion trace.

## Post-fix UI trace

- **Command**: `dotnet test Portal.UiTests/Portal.UiTests.csproj --no-restore --output TestResults/FIX-066-postfix/out --results-directory TestResults/FIX-066-postfix --filter FullyQualifiedName~FIX_066_calendar_public_link_sync_tab --logger "trx;LogFileName=FIX-066-postfix.trx"` with `PORTAL_UI_BASE_URL=http://localhost:64922` and required DB/login environment variables.
- **Date**: 2026-07-15
- **Result**: passed, 1/1. A user-requested rerun also passed, 1/1, with the same filter.
- **Artifact**: `TestResults/FIX-066-postfix/FIX-066-postfix.trx`; rerun artifact `TestResults/FIX-066-rerun/FIX-066-rerun.trx`.
- **Runtime note**: existing `http://localhost:64921` served stale runtime code from Visual Studio/IIS Express while Razor markup hot-loaded, so the final post-fix trace used a fresh temporary Portal on `http://localhost:64922` from `TestResults/FIX-066-build/out`.

## Adjacent UI regression

- **Command**: `dotnet test Portal.UiTests/Portal.UiTests.csproj --no-restore --output TestResults/FIX-066-adjacent/out --results-directory TestResults/FIX-066-adjacent --filter FullyQualifiedName~FB058_CalendarPublicIcs --logger "trx;LogFileName=FIX-066-adjacent.trx"` with `PORTAL_UI_BASE_URL=http://localhost:64922` and required DB/login environment variables.
- **Date**: 2026-07-15
- **Result**: passed, 1/1, after updating the FB-058 UI route from `tab=settings` to `tab=sync`.
- **Artifact**: `TestResults/FIX-066-adjacent/FIX-066-adjacent.trx`.

## Build

- **Command**: `dotnet build Portal/Portal.csproj --no-restore --output TestResults/FIX-066-build/out`
- **Date**: 2026-07-15
- **Result**: passed, 37 existing nullable warnings / 0 errors.
- **Reason for output override**: keep verification output isolated from any local Visual Studio/IIS Express locks on the normal build output.

## Verification commands

- `dotnet build Portal/Portal.csproj --no-restore`
- `dotnet test Portal.UiTests/Portal.UiTests.csproj --settings Portal.UiTests/portal-ui.local.runsettings --filter FullyQualifiedName~FIX_066_calendar_public_link_sync_tab`
- Adjacent if feasible: `dotnet test Portal.UiTests/Portal.UiTests.csproj --settings Portal.UiTests/portal-ui.local.runsettings --filter FullyQualifiedName~FB058_CalendarPublicIcs`

## No-schema/no-config check

- **Browser launch contract**: `rg -n "Chromium\.LaunchAsync|UiBrowserLauncher|Playwright\.CreateAsync" Portal.UiTests/FIX-066-calendar-public-link-sync-tab.cs Portal.UiTests/FB-058-calendar-public-ics.cs` showed both tests create Playwright and launch through `UiBrowserLauncher`; no direct launch in feature-specific tests.
- **Database/env check**: `git diff --name-only -- Database .env.example Portal/.env.example Util/.env.portal.example` returned no files.
- **Whitespace check**: `git diff --check` passed with line-ending warnings only.
- **Docker note**: compose rebuild was attempted per standard UI-test order but could not bind `64921` because the local Visual Studio/IIS Express Portal process already owned that port; final traces used the fresh `64922` instance instead.

## Branch and commit

- **Branch**: `FIX-066-calendar-public-link-sync-tab`
- **Expected commit**: `fix(FIX-066): calendar-public-link-sync-tab`
- **Commit hash**: Recorded in the final Codex response after commit creation.
