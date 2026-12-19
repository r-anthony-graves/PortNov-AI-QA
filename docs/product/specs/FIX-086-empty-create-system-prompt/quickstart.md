# Quickstart: FIX-086 Empty Create System Prompt

## Pre-Fix UI Trace

- **Status**: failed as expected before production fix on 2026-07-26.
- **Command**: `dotnet test Portal.UiTests/Portal.UiTests.csproj --no-restore --output TestResults/FIX-086-prefix/out --results-directory TestResults/FIX-086-prefix --settings Portal.UiTests/portal-ui.local.runsettings --filter FullyQualifiedName~FIX_086_empty_create_system_prompt --logger "trx;LogFileName=FIX-086-prefix.trx"`.
- **Expected result**: fail before production fix because `/Chats/Create` still shows a prefilled System Prompt.
- **Actual result**: failed with `Locator expected to have value ''` because `textarea[name='SystemPrompt']` contained the `General - Contact request` prompt.
- **Artifact**: `TestResults/FIX-086-prefix/FIX-086-prefix.trx`.

## Post-Fix UI Trace

- **Status**: passed on 2026-07-26.
- **Command**: `dotnet test Portal.UiTests/Portal.UiTests.csproj --no-restore --output TestResults/FIX-086-postfix/out --results-directory TestResults/FIX-086-postfix --settings Portal.UiTests/portal-ui.local.runsettings --filter "FullyQualifiedName~FIX_086_empty_create_system_prompt|FullyQualifiedName~FIX_085_default_system_prompt_contact_request" --logger "trx;LogFileName=FIX-086-postfix.trx"`.
- **Expected result**: pass after the create page System Prompt is empty and `General - Contact request` remains selectable.
- **Actual result**: passed `2/2`.
- **Artifact**: `TestResults/FIX-086-postfix/FIX-086-postfix.trx`.

## Backend And Build

- **Focused backend tests**: passed `13/13` on 2026-07-26.
- **Backend command**: `dotnet test Portal.Tests/Portal.Tests.csproj --no-restore --output TestResults/FIX-086-backend/out --results-directory TestResults/FIX-086-backend --filter "FullyQualifiedName~FB059_SystemPromptTemplateCatalogTests|FullyQualifiedName~ChatTemplateDefaultsTests" --logger "trx;LogFileName=FIX-086-backend.trx"`.
- **Portal build**: passed with `0 Warning(s), 0 Error(s)` on 2026-07-26.
- **Build command**: `dotnet build Portal/Portal.csproj --no-restore --output TestResults/FIX-086-build/out`.
- **Browser launch contract**: passed; focused UI tests use `UiBrowserLauncher.LaunchAsync` and no direct `Chromium.LaunchAsync`.
- **No schema/env changes**: passed; changed files are limited to Portal controller, Portal.Tests, Portal.UiTests, Bug Backlog, AGENTS and FIX-086 specs.
- **Whitespace**: passed via `git diff --check`.

## Closeout

- **Branch**: `FIX-086-empty-create-system-prompt`.
- **Expected commit**: `fix(FIX-086): empty create system prompt`.
- **Commit**: pending.
