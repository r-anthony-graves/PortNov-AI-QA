# Quickstart: FIX-072 Create branding tab disabled

## Scope

On `Chat Templates -> Create`, the `Branding` tab must be disabled before the chat template is saved, using the same disabled contract as Links, Notifications, Events, Calendars and Webhooks. Saved-template Branding behavior remains unchanged.

## Pre-fix UI trace

- **Command**: `dotnet test Portal.UiTests/Portal.UiTests.csproj --no-restore --output TestResults/FIX-072-prefix/out --results-directory TestResults/FIX-072-prefix --settings Portal.UiTests/portal-ui.local.runsettings --filter FullyQualifiedName~FIX_072_create_branding_tab_disabled --logger "trx;LogFileName=FIX-072-prefix.trx"`
- **Date**: 2026-07-22
- **Result**: expected fail, 0/1. Assertion captured `#chat-template-tabs a[href='#branding-tab']` rendered without `aria-disabled`; Playwright resolved the node as `<a data-toggle="tab" href="#branding-tab">Branding</a>`.
- **Artifact**: `TestResults/FIX-072-prefix/FIX-072-prefix.trx`.
- **Runtime note**: `http://localhost:64921/Chats` was down, so compose stack was started with `docker compose -f Util/docker-compose.yml up --build -d`; readiness then returned HTTP 200.

## Post-fix UI trace

- **Command**: `dotnet test Portal.UiTests/Portal.UiTests.csproj --no-restore --output TestResults/FIX-072-postfix-rerun/out --results-directory TestResults/FIX-072-postfix-rerun --settings Portal.UiTests/portal-ui.local.runsettings --filter FullyQualifiedName~FIX_072_create_branding_tab_disabled --logger "trx;LogFileName=FIX-072-postfix-rerun.trx"`
- **Date**: 2026-07-22
- **Result**: passed, 1/1. `/Chats/Create` renders `Branding` disabled with `aria-disabled=true`, `data-chat-template-tab-disabled=true` and disabled `<li>` class; click and `?tab=branding` keep `Template` active, while saved `/Chats/Edit/{id}?tab=branding` remains enabled and uses `chat-template-branding-form`.
- **Artifact**: `TestResults/FIX-072-postfix-rerun/FIX-072-postfix-rerun.trx`.

## Adjacent UI regression

- **Command**: `dotnet test Portal.UiTests/Portal.UiTests.csproj --no-restore --output TestResults/FIX-072-adjacent-FIX054/out --results-directory TestResults/FIX-072-adjacent-FIX054 --settings Portal.UiTests/portal-ui.local.runsettings --filter FullyQualifiedName~FIX_054_chat_template_tabs --logger "trx;LogFileName=FIX-072-adjacent-FIX054.trx"`
- **Date**: 2026-07-22
- **Result**: passed, 1/1. Existing unsaved-tab guard regression now includes `#branding-tab`.
- **Artifact**: `TestResults/FIX-072-adjacent-FIX054/FIX-072-adjacent-FIX054.trx`.
- **Command**: `dotnet test Portal.UiTests/Portal.UiTests.csproj --no-restore --output TestResults/FIX-072-adjacent-FB065/out --results-directory TestResults/FIX-072-adjacent-FB065 --settings Portal.UiTests/portal-ui.local.runsettings --filter FullyQualifiedName~FB_065_chat_branding --logger "trx;LogFileName=FIX-072-adjacent-FB065.trx"`
- **Result**: passed, 2/2. Existing saved-template branding controls/reset flow and ChatWebApp color rendering still pass.
- **Artifact**: `TestResults/FIX-072-adjacent-FB065/FIX-072-adjacent-FB065.trx`.
- **Data hygiene note**: before stable adjacent reruns, local UI-test user `artem.oganesyan+pw@gmail.com` had 66 accumulated test-generated chat templates, 8 active. Cleanup removed them with dependent rows; after final UI reruns, 3 fresh test-generated templates were also removed, leaving total 0 and active 0.

## Backend tests

- **Command**: `dotnet test Portal.Tests/Portal.Tests.csproj --no-restore --filter "FB065|ChatTemplate|FIX054"`
- **Date**: 2026-07-22
- **Result**: passed, 48/48. Existing nullable warnings only.

## Build

- **Command**: `dotnet build Portal/Portal.csproj --no-restore --output TestResults/FIX-072-build/out`
- **Date**: 2026-07-22
- **Result**: passed, 0 warnings, 0 errors.

## Verification commands

- `dotnet test Portal.UiTests/Portal.UiTests.csproj --settings Portal.UiTests/portal-ui.local.runsettings --filter FullyQualifiedName~FIX_072_create_branding_tab_disabled --logger "trx;LogFileName=FIX-072.trx"`
- `dotnet test Portal.UiTests/Portal.UiTests.csproj --settings Portal.UiTests/portal-ui.local.runsettings --filter FullyQualifiedName~FIX_054_chat_template_tabs`
- `dotnet test Portal.UiTests/Portal.UiTests.csproj --settings Portal.UiTests/portal-ui.local.runsettings --filter FullyQualifiedName~FB_065_chat_branding`
- `dotnet test Portal.Tests/Portal.Tests.csproj --no-restore --filter "FB065|ChatTemplate|FIX054"`
- `dotnet build Portal/Portal.csproj --no-restore --output TestResults/FIX-072-build/out`

## No-schema/no-config check

- **Browser launch contract**: passed. `rg -n "Chromium\.LaunchAsync|UiBrowserLauncher|Playwright\.CreateAsync" Portal.UiTests/FIX-072-create-branding-tab-disabled.cs Portal.UiTests/FIX-054-chat-template-tabs.cs` shows `Playwright.CreateAsync` and `UiBrowserLauncher.LaunchAsync`; no direct `Chromium.LaunchAsync`.
- **Database/env check**: passed. `git diff --name-only -- Database .env.example Portal/.env.example Util/.env.portal.example Util/.env.chatwebapp.example` returned no files.
- **Whitespace check**: passed. `git diff --check` returned exit code 0 with existing Git CRLF normalization warnings only.

## Branch and commit

- **Branch**: `FIX-072-create-branding-tab-disabled`
- **Expected commit**: `fix(FIX-072): create branding tab disabled`
- **Commit hash**: pending final commit.
