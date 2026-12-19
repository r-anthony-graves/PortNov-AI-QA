# Quickstart: FIX-054 Chat Template unsaved tabs

## Pre-fix evidence

- Date: 2026-07-03
- UI readiness: `GET http://localhost:64921/Chats` was unavailable; `docker compose -f Util/docker-compose.yml up --build -d` was started for UI verification and `/Chats` returned HTTP 200.
- Command:

```powershell
dotnet test Portal.UiTests/Portal.UiTests.csproj --settings Portal.UiTests/portal-ui.local.runsettings --filter FullyQualifiedName~FIX_054_chat_template_tabs
```

- Result: expected UI fail, 0/1. Assertion failed on Create page because the
  single Template-tab message `Save this template to edit additional parameters`
  was not visible before the fix. This captures the current unsaved-template
  guard behavior before production code changes.

## Implementation checks

- `Portal/Views/Chats/_EditorTabs.cshtml` now renders the single unsaved-template
  alert in Template tab and marks non-Template tabs disabled before save.
- `_EditorScripts.cshtml` blocks click/query-string activation for unsaved
  non-Template tabs while preserving saved-template tab switching.
- `_Editor.cshtml` keeps the same antiforgery-protected form with stable
  `id="chat-template-editor-form"`; the shared Save/Cancel row is rendered
  outside tab panes and submits that form through the HTML `form` attribute.
- Links, Client notification templates, Events, Calendars and Webhooks panes no
  longer render the old `Save the chat template before...` unsaved messages.
- No Database, env, route, controller action or runtime AI behavior was changed
  for FIX-054.

## Post-fix evidence

- Date: 2026-07-03.
- Compose rebuild: `docker compose -f Util/docker-compose.yml up --build -d`
  completed after implementation so the running Portal used updated Razor/JS.
- Command:

```powershell
dotnet test Portal.UiTests/Portal.UiTests.csproj --settings Portal.UiTests/portal-ui.local.runsettings --filter FullyQualifiedName~FIX_054_chat_template_tabs
```

- Result: passed 1/1. Create page showed only `Save this template to edit
  additional parameters`, old guard messages were absent from tab panes,
  non-Template tabs stayed disabled before save with stable hover style, and
  Edit page kept Save/Cancel visible across all tabs.
- Adjacent UI regression:

```powershell
dotnet test Portal.UiTests/Portal.UiTests.csproj --settings Portal.UiTests/portal-ui.local.runsettings --filter FullyQualifiedName~FB_060_system_user_templates
```

- Result: passed 2/2 after updating the regression locator from the old
  Template-pane submit button to `[data-chat-template-save]`.
- Backend/relevant tests:

```powershell
dotnet test Portal.Tests/Portal.Tests.csproj --filter "FB060|ChatTemplate"
```

- Result: passed 40/40 after updating the static confirmation-dialog test to
  include `_EditorTabs.cshtml`, where the global Delete action now lives.
- Build:

```powershell
dotnet build Portal/Portal.csproj --no-restore
```

- Result: passed with existing nullable warnings and 0 errors.
- Browser launch scan: `Portal.UiTests/FIX-054-chat-template-tabs.cs` uses
  `UiBrowserLauncher.LaunchAsync(...)` and contains no direct
  `playwright.Chromium.LaunchAsync(...)`.
- View copy scan: `Portal/Views/Chats` contains no rendered
  `Save the chat template before...` strings.
- Diff hygiene: `git diff --check` for FIX-054 files passed with CRLF warnings
  only.
- Database/env/schema check: no `Database`, `.env.example` or schema files belong
  to FIX-054; existing unrelated worktree changes remain unstaged.
- Compose cleanup: the stack started for FIX-054 UI verification was stopped
  with `docker compose -f Util/docker-compose.yml down`.

## Closeout

- `FIX-054` was closed in `docs/Bug-Backlog.md` after pre/post UI trace,
  adjacent regression, relevant tests/build and no-schema/no-env check.
- Commit only FIX-054 files on branch `FIX-054-chat-template-tabs` with message
  `fix(FIX-054): chat template tabs`; final hash is reported after commit
  creation.
