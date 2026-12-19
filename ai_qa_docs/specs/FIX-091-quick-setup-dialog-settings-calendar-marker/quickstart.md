# Quickstart: FIX-091 Quick Setup Dialog Settings calendar marker

## Pre-Fix UI Evidence

- Command planned before production code changes:
  `dotnet test Portal.UiTests/Portal.UiTests.csproj --settings Portal.UiTests/portal-ui.local.runsettings --filter FullyQualifiedName~FIX_091_quick_setup_dialog_settings_calendar_marker`

Expected pre-fix result: fail because a selected System Template with `calendar_required=false` and negated calendar-related wording is routed to Calendar name instead of confirmation.

- 2026-08-14 real pre-fix run:
  `dotnet test Portal.UiTests/Portal.UiTests.csproj --settings Portal.UiTests/portal-ui.local.runsettings --filter FullyQualifiedName~FIX_091_quick_setup_dialog_settings_calendar_marker`
  failed as expected. Assertion waited for confirmation text
  `I will create a Chat Template named "FIX091 contact chat".` after selecting
  a `calendar_required=false` System Template, but the confirmation never
  appeared because legacy keyword detection routed the flow away from
  confirmation.

## Post-Fix Verification

- 2026-08-14 post-fix UI:
  `dotnet test Portal.UiTests/Portal.UiTests.csproj --settings Portal.UiTests/portal-ui.local.runsettings --filter FullyQualifiedName~FIX_091_quick_setup_dialog_settings_calendar_marker`
  passed `1/1`. The selected-template Quick Setup flow reached confirmation for
  a `calendar_required=false` prompt containing negated calendar-related words
  and did not show a Calendar name prompt.
- 2026-08-14 adjacent Quick Setup UI:
  `dotnet test Portal.UiTests/Portal.UiTests.csproj --settings Portal.UiTests/portal-ui.local.runsettings --filter FullyQualifiedName~FB_071_quick_setup_agent`
  initially had one transient reopen wait failure after one pass; the exact
  failed test then passed `1/1` when rerun alone, and the full adjacent filter
  passed `2/2` on the final rerun.

## Additional Checks

- 2026-08-14 app build:
  `dotnet build Portal/Portal.csproj --no-restore` passed with `0` warnings and
  `0` errors.
- 2026-08-14 UI test project build:
  `dotnet build Portal.UiTests/Portal.UiTests.csproj --no-restore` passed with
  `0` warnings and `0` errors.
- 2026-08-14 focused backend:
  `dotnet test Portal.Tests/Portal.Tests.csproj --no-restore --filter "FullyQualifiedName~FIX091|FullyQualifiedName~QuickSetup|FullyQualifiedName~ChatTemplateDefaultsTests"`
  passed `29/29`; existing nullable warnings were emitted during test project
  compilation.
- 2026-08-14 browser-launch contract scan:
  `rg "Chromium\\.LaunchAsync" Portal.UiTests -n` found direct launches only in
  `Portal.UiTests/UiBrowserLauncher.cs` and the README guidance.
- 2026-08-14 Database/env scope check:
  `git diff -- Database\Database.sqlproj Database\dbo\Tables .env.example Portal\.env.example ChatWebApp\.env.example`
  produced no diff. Database changes are limited to
  `Database/Scripts/SeedSystemPromptTemplates.sql`.
- 2026-08-14 whitespace check:
  `git diff --check` passed; Git reported existing LF-to-CRLF working-copy
  warnings only.
- 2026-08-14 compose verification:
  Portal was unavailable before pre-fix trace, so
  `docker compose -f Util/docker-compose.yml up --build -d` was used from
  `Util`; `/Chats` readiness returned HTTP 200 before UI test runs. Compose was
  rebuilt after production changes so post-fix UI checked the updated Portal.
- 2026-08-14 compose cleanup:
  `docker compose -f Util/docker-compose.yml down` stopped and removed the test
  stack after UI verification.

## Commit

- Final commit on `FIX-091-quick-setup-dialog-settings-calendar-marker` is
  created after this recorded verification; hash is reported in the final
  response.
