# Quickstart: FIX-092 Quick Setup no opening/completion messages

## Pre-Fix UI Evidence

- Command planned before production code changes:
  `dotnet test Portal.UiTests/Portal.UiTests.csproj --settings Portal.UiTests/portal-ui.local.runsettings --filter FullyQualifiedName~FIX_092_quick_setup_no_opening_completion`

Expected pre-fix result: fail because the selected-template Quick Setup flow creates a Bot-initiated `ChatTemplate` with non-empty `OpeningMessage` and `CompletionMessage`.

- 2026-08-14 sandbox guard: first pre-fix run failed before compilation because
  sandbox access to `C:\Users\ArtemOganesyan\AppData\Roaming\NuGet\NuGet.Config`
  was denied. Production code was unchanged; the same command was rerun with
  elevated filesystem access.
- 2026-08-14 real pre-fix run:
  `dotnet test Portal.UiTests/Portal.UiTests.csproj --settings Portal.UiTests/portal-ui.local.runsettings --filter FullyQualifiedName~FIX_092_quick_setup_no_opening_completion`
  failed as expected. The selected-template Quick Setup flow created a
  Bot-initiated `ChatTemplate`, and the assertion `OpeningMessage == null`
  failed because the persisted value was
  `Hi, I can help with Bot no messages.`.

## Post-Fix Verification

- 2026-08-14 focused backend Quick Setup:
  `dotnet test Portal.Tests/Portal.Tests.csproj --no-restore --filter FullyQualifiedName~QuickSetup`
  passed `29/29`; existing nullable warnings were emitted during test project
  compilation.
- 2026-08-14 app build:
  `dotnet build Portal/Portal.csproj --no-restore` passed with `0` warnings
  and `0` errors.
- 2026-08-14 UI test project build:
  `dotnet build Portal.UiTests/Portal.UiTests.csproj --no-restore` passed with
  `0` warnings and `0` errors.
- 2026-08-14 compose refresh: after production changes, Portal/ChatWebApp were
  rebuilt through `docker compose -f docker-compose.yml up --build -d` from
  `Util`; `/Chats` readiness returned HTTP 200.
- 2026-08-14 final post-fix UI:
  `dotnet test Portal.UiTests/Portal.UiTests.csproj --settings Portal.UiTests/portal-ui.local.runsettings --filter FullyQualifiedName~FIX_092_quick_setup_no_opening_completion`
  passed `1/1`. The selected-template Quick Setup flow created a
  Bot-initiated `ChatTemplate` with null `OpeningMessage` and null
  `CompletionMessage`.
- 2026-08-14 adjacent Quick Setup UI: first full adjacent run passed one test
  and hit a transient timeout waiting for `.quick-setup-content` after page
  reopen in `QuickSetup_CalendarTemplateAsksForCalendarNameAndReopenStartsFresh`.
  The failed method passed when rerun alone, and the full
  `FullyQualifiedName~FB_071_quick_setup_agent` suite passed `2/2` on rerun.

## Additional Checks

- 2026-08-14 browser-launch contract scan:
  `rg "Chromium\\.LaunchAsync" Portal.UiTests -n` found direct launches only in
  `Portal.UiTests/UiBrowserLauncher.cs` and README guidance.
- 2026-08-14 no Database/env changes check: `git diff --name-only` shows only
  `AGENTS.md`, Quick Setup service/tests, the FIX-092 UI test, Bug Backlog and
  FIX-092 spec files changed.
- 2026-08-14 whitespace check: `git diff --check` passed; Git reported existing
  LF-to-CRLF working-copy warnings only.
- 2026-08-14 compose cleanup:
  `docker compose -f docker-compose.yml down` stopped and removed the test
  stack after UI verification.

## Commit

- Final commit on `FIX-092-quick-setup-no-opening-completion` is created after
  this recorded verification; hash is reported in the final response.
