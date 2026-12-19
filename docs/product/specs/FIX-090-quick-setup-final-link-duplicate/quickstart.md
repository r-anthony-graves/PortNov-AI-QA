# Quickstart: FIX-090 Quick Setup final link duplicate

## Pre-Fix UI Evidence

- Command planned before production JS changes:
  `dotnet test Portal.UiTests/Portal.UiTests.csproj --settings Portal.UiTests/portal-ui.local.runsettings --filter FullyQualifiedName~FIX_090_quick_setup_final_link_duplicate`

Expected pre-fix result: fail because the transcript contains two Agent messages with `Setup is ready. Open this link to test the chat:` after one successful confirmation.

- 2026-08-14 compile guard: first pre-fix run failed before browser execution
  because the new test missed the `Portal.Models.Quotas` namespace for
  `UserPlanAssignment`. Test-only import corrected; production code still
  unchanged before the real pre-fix reproduction run.
- 2026-08-14 seed guard: second pre-fix run failed before browser execution
  because the target DB already had an active `https://chatby.link` server with
  a non-default id, and the new test attempted to insert another active row with
  the same normalized base URL. Test-only server seed corrected to reuse an
  existing server; production code still unchanged before the real pre-fix
  reproduction run.
- 2026-08-14 real pre-fix run:
  `dotnet test Portal.UiTests/Portal.UiTests.csproj --settings Portal.UiTests/portal-ui.local.runsettings --filter FullyQualifiedName~FIX_090_quick_setup_final_link_duplicate`
  failed as expected. Assertion waited for exactly one
  `.quick-setup-message.assistant` containing `Setup is ready. Open this link to
  test the chat:` but Playwright resolved 2 matching Agent messages after
  confirmation.

## Post-Fix Verification

- 2026-08-14 first post-fix run reached the final URL assertion after the
  single-message and single-anchor checks passed, then failed because the test
  expected `/quick-` in the URL. Real `ChatLinkService` can produce a default
  random identifier without that prefix, so the test assertion was corrected to
  require an absolute `http(s)` URL instead.
- 2026-08-14 post-fix UI:
  `dotnet test Portal.UiTests/Portal.UiTests.csproj --settings Portal.UiTests/portal-ui.local.runsettings --filter FullyQualifiedName~FIX_090_quick_setup_final_link_duplicate`
  passed `1/1`. The selected-template confirmation path renders one final
  Agent message and one clickable absolute public URL.
- 2026-08-14 adjacent Quick Setup UI:
  `dotnet test Portal.UiTests/Portal.UiTests.csproj --settings Portal.UiTests/portal-ui.local.runsettings --filter FullyQualifiedName~FB_071_quick_setup_agent`
  passed `2/2`.

## Additional Checks

- 2026-08-14 app build:
  `dotnet build Portal/Portal.csproj --no-restore` passed with `0` warnings and
  `0` errors.
- 2026-08-14 UI test project build:
  `dotnet build Portal.UiTests/Portal.UiTests.csproj --no-restore` passed with
  `0` warnings and `0` errors.
- 2026-08-14 backend Quick Setup:
  `dotnet test Portal.Tests/Portal.Tests.csproj --filter FullyQualifiedName~QuickSetup`
  passed `23/23`; existing nullable warnings were emitted during test project
  compilation.
- 2026-08-14 browser-launch contract scan:
  `rg "Chromium\\.LaunchAsync" Portal.UiTests -n` found direct launches only in
  `Portal.UiTests/UiBrowserLauncher.cs` and the README guidance.
- 2026-08-14 no Database/env changes check: `git status --short --branch` shows
  only `AGENTS.md`, Quick Setup JS, FIX-090 UI test, Bug Backlog and FIX-090
  spec files changed.
- 2026-08-14 whitespace check: `git diff --check` passed; Git reported existing
  LF-to-CRLF working-copy warnings only.
- 2026-08-14 compose verification: Portal was unavailable before pre-fix trace,
  so `docker compose -f Util/docker-compose.yml up --build -d` was used from
  `Util`, and `/Chats` readiness returned HTTP 200 before UI test runs.
- 2026-08-14 compose cleanup:
  `docker compose -f Util/docker-compose.yml down` stopped and removed the test
  stack after UI verification.

## Commit

- Final commit on `FIX-090-quick-setup-final-link-duplicate` is created after
  this recorded verification; hash is reported in the final response.
