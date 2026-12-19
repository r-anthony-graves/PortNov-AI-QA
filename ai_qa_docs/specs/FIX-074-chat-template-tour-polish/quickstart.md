# Quickstart: FIX-074 Chat Template edit and onboarding tour follow-ups

## Scope

Fix Chat Template editor validation/help, onboarding tour copy/steps/Escape behavior, disabled tab hover guidance, clickable Links URLs, wrapper refresh animation, and Chat Templates list delete action.

## Pre-fix UI trace

- **Command**: `dotnet test Portal.UiTests/Portal.UiTests.csproj --no-restore --output TestResults/FIX-074-prefix/out --results-directory TestResults/FIX-074-prefix --settings Portal.UiTests/portal-ui.local.runsettings --filter FullyQualifiedName~FIX_074_chat_template_tour_polish --logger "trx;LogFileName=FIX-074-prefix.trx"`.
- **Date**: 2026-07-23.
- **Result**: expected fail, 0/1. Diagnostic captured current defects: Bot Edit still requires Opening message; Opening/Completion inline help buttons are missing; Links URL is not clickable; Chat Templates list lacks row Delete; unsaved additional tabs lack hover text; requested wrappers still have `animated fadeInRight`; requested tour copy/new steps are missing or unavailable.
- **Artifact**: `TestResults/FIX-074-prefix/FIX-074-prefix.trx`.
- **Runtime note**: `http://localhost:64921/Chats` was down, so compose stack was started with `docker compose -f Util/docker-compose.yml up --build -d`; readiness then returned HTTP 200. Playwright UI tests were run outside the filesystem sandbox because the Windows browser/Node driver needs profile path access.

## Post-fix UI trace

- **Command**: `dotnet test Portal.UiTests/Portal.UiTests.csproj --no-restore --output TestResults/FIX-074-postfix-escalated-3/out --results-directory TestResults/FIX-074-postfix-escalated-3 --settings Portal.UiTests/portal-ui.local.runsettings --filter FullyQualifiedName~FIX_074_chat_template_tour_polish --logger "trx;LogFileName=FIX-074-postfix.trx"`.
- **Date**: 2026-07-23.
- **Result**: passed, 1/1, duration 1m 9s.
- **Artifact**: `TestResults/FIX-074-postfix-escalated-3/FIX-074-postfix.trx`.
- **Runtime note**: the first non-escalated Playwright run failed before browser startup with `TargetClosedException`, so the final UI trace was run outside the filesystem sandbox. An intermediate diagnostic race in tour-state reseeding was fixed before the final green trace.

## Backend tests

- **Command**: `dotnet test Portal.Tests/Portal.Tests.csproj --no-restore --filter "FullyQualifiedName~ChatTemplateValidationTests|FullyQualifiedName~ChatTemplateSchemaTests|FullyQualifiedName~FB059_SystemPromptTemplateCatalogTests|FullyQualifiedName~FB067_OnboardingTour|FullyQualifiedName~FB063_InlineHelpResourceTests"`.
- **Date**: 2026-07-23.
- **Result**: passed, 63/63.

## Build

- **Command**: `dotnet build Portal/Portal.csproj --no-restore --output TestResults/FIX-074-build/out`.
- **Date**: 2026-07-23.
- **Result**: passed, 0 warnings / 0 errors.

## Verification commands

- `dotnet test Portal.UiTests/Portal.UiTests.csproj --settings Portal.UiTests/portal-ui.local.runsettings --filter FullyQualifiedName~FIX_074_chat_template_tour_polish --logger "trx;LogFileName=FIX-074.trx"`
- `dotnet test Portal.Tests/Portal.Tests.csproj --no-restore --filter "ChatTemplateValidation|ChatTemplateAuthorization|InlineHelp|OnboardingTour|FIX074"`
- `dotnet build Portal/Portal.csproj --no-restore --output TestResults/FIX-074-build/out`
- `rg -n "Chromium\.LaunchAsync" Portal.UiTests -g "*.cs"`
- `rg "InlineHelpItems|SeedInlineHelpItems|IInlineHelpCatalogService|InlineHelpCatalogService" Portal Database Portal.Tests Portal.UiTests`
- `git diff --name-only -- Database .env.example Portal/.env.example Util/.env.portal.example Util/.env.chatwebapp.example`

## Schema/config check

- **Browser launch contract**: `rg -n "Chromium\.LaunchAsync" Portal.UiTests -g "*.cs"` found direct launch calls only in `Portal.UiTests/UiBrowserLauncher.cs`.
- **DB-backed inline help scan**: `rg "InlineHelpItems|SeedInlineHelpItems|IInlineHelpCatalogService|InlineHelpCatalogService" Portal Database Portal.Tests Portal.UiTests` returned no matches.
- **Database/env check**: Database diff is intentionally limited to removing obsolete `CK_ChatTemplates_BotOpeningMessage` from `Database/dbo/Tables/ChatTemplates.sql`; env-template diff command returned no paths.
- **Whitespace check**: `git diff --check` passed; Git reported only existing autocrlf normalization warnings.

## Branch and commit

- **Branch**: `FIX-074-chat-template-tour-polish`
- **Expected commit**: `fix(FIX-074): chat template tour polish`
- **Commit hash**: pending final commit.
