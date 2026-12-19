# Quickstart: FIX-088 Pro Custom Link Entitlement

## Pre-Fix UI Trace

- **Status**: failed as expected on 2026-07-26.
- **Command**: `dotnet test Portal.UiTests/Portal.UiTests.csproj --settings Portal.UiTests/portal-ui.local.runsettings --filter FullyQualifiedName~FIX_088_pro_custom_link_entitlement`.
- **Observed result**: failed with `Pro owner must not be able to select Custom identifier.` while active `Pro.CustomLinks=true` legacy data was present.
- **Artifact**: `Portal.UiTests/TestResults/FIX088/20260726-181205-ProLinksTab_DisablesCustomIdentifierOption`.

## Data Verification

- **Pre-fix local DB finding**: `Pro.CustomLink=false`, but `Pro.CustomLinks=true` active legacy row existed.
- **Post-fix local DB cleanup**: deleted 1 active legacy plural custom-link capability row.
- **Post-fix custom-link capabilities**: `Free.CustomLink=false`, `Pro.CustomLink=false`, `Business.CustomLink=true`; no `CustomLinks`/`CustomChatLinks` rows remain.
- **Plan cleanup re-check**: local DB has only `Free`, `Pro` and `Business`; active `PlanLimits` count is 18, including `Pro.MonthlyMessages=3000`.

## Post-Fix UI Trace

- **Status**: passed on 2026-07-26.
- **Command**: `dotnet test Portal.UiTests/Portal.UiTests.csproj --settings Portal.UiTests/portal-ui.local.runsettings --filter FullyQualifiedName~FIX_088_pro_custom_link_entitlement`.
- **Result**: passed 1/1 after rebuilding the local compose Portal container from the current branch; the diagnostic temporarily seeded `Pro.CustomLinks=true` and removed it in cleanup.
- **Artifact**: `Portal.UiTests/TestResults/FIX088/20260726-182516-ProLinksTab_DisablesCustomIdentifierOption`.

## Backend And Build

- **Focused backend tests**: `dotnet test Portal.Tests/Portal.Tests.csproj --filter FullyQualifiedName~Portal.Tests.ChatLinks.ChatLinkValidationTests` passed 7/7.
- **Portal build**: `dotnet build Portal/Portal.csproj --no-restore` passed with 0 warnings and 0 errors.
- **No schema/env changes**: `git diff --name-only -- Database .env .env.example Portal/.env Portal/.env.example Portal.UiTests/UiBrowserLauncher.cs` returned no files.
- **Playwright launcher check**: direct `playwright.Chromium.LaunchAsync(...)` calls remain only in `Portal.UiTests/UiBrowserLauncher.cs`.

## Closeout

- **Branch**: `FIX-088-pro-custom-link-entitlement`.
- **Commit**: `fix(FIX-088): restrict custom links to business`.
