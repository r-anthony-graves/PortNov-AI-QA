# Quickstart: FIX-065 Calendar tabs style

## Scope

Calendar detail tabs should match `Chat Templates -> Edit template` visual style, and the main `Calendar` tab should not render a redundant `ibox-title`.

## Pre-fix UI trace

- **Command**: `dotnet test Portal.UiTests/Portal.UiTests.csproj --no-restore --output TestResults/FIX-065-prefix/out --settings Portal.UiTests/portal-ui.local.runsettings --filter FullyQualifiedName~FIX_065_calendar_tabs_style --logger "trx;LogFileName=FIX-065-prefix.trx"`
- **Date**: 2026-07-15
- **Result**: expected fail, 0/1. Assertion captured active Calendar tab background `rgb(213, 217, 225)` instead of Chat Template contract `rgba(255, 255, 255, 0.4)`.
- **Artifact**: `Portal.UiTests/TestResults/FIX-065-prefix.trx`
- **Note**: initial sandboxed run was blocked by access to user `NuGet.Config`; first escalated run reached build but was blocked by Visual Studio/IIS Express lock on `Portal/bin/.../Portal.dll`. The recorded pre-fix trace used a separate output directory under `TestResults/`.

## Post-fix UI trace

- **Command**: `dotnet test Portal.UiTests/Portal.UiTests.csproj --no-restore --output TestResults/FIX-065-postfix/out --settings Portal.UiTests/portal-ui.local.runsettings --filter FullyQualifiedName~FIX_065_calendar_tabs_style --logger "trx;LogFileName=FIX-065-postfix.trx"`
- **Date**: 2026-07-15
- **Result**: passed, 1/1.
- **Artifact**: `Portal.UiTests/TestResults/FIX-065-postfix.trx`

## Adjacent UI regression

- **Command**: `dotnet test Portal.UiTests/Portal.UiTests.csproj --no-restore --output TestResults/FIX-065-adjacent/out --settings Portal.UiTests/portal-ui.local.runsettings --filter "FullyQualifiedName~FIX_049_calendar_tab_polish|FullyQualifiedName~FB054_CalendarMonthView" --logger "trx;LogFileName=FIX-065-adjacent.trx"`
- **Date**: 2026-07-15
- **Result**: passed, 3/3.
- **Artifact**: `Portal.UiTests/TestResults/FIX-065-adjacent.trx`

## Build

- **Command**: `dotnet build Portal/Portal.csproj --no-restore --output TestResults/FIX-065-build/out`
- **Date**: 2026-07-15
- **Result**: passed, 37 existing nullable warnings / 0 errors.
- **Reason for output override**: local IIS Express/Visual Studio held the normal `Portal/bin/.../Portal.dll`.

## Verification commands

- `dotnet build Portal/Portal.csproj --no-restore`
- `dotnet test Portal.UiTests/Portal.UiTests.csproj --settings Portal.UiTests/portal-ui.local.runsettings --filter FullyQualifiedName~FIX_065_calendar_tabs_style`
- Adjacent if feasible: `dotnet test Portal.UiTests/Portal.UiTests.csproj --settings Portal.UiTests/portal-ui.local.runsettings --filter "FullyQualifiedName~FIX_049_calendar_tab_polish|FullyQualifiedName~FB054_CalendarMonthView"`

## No-schema/no-config check

- `git diff --name-only -- Database .env.example Portal/.env.example Util/.env.portal.example` returned no files.
- Browser launch scan found `Playwright.CreateAsync` plus `UiBrowserLauncher.LaunchAsync` and no direct `Chromium.LaunchAsync` in `Portal.UiTests/FIX-065-calendar-tabs-style.cs`.
- No new runtime logging or Debug Panel messages.

## Branch and commit

- **Branch**: `FIX-065-calendar-tabs-style`
- **Expected commit**: `fix(FIX-065): calendar-tabs-style`
- **Commit hash**: will be reported in final response after commit creation.
