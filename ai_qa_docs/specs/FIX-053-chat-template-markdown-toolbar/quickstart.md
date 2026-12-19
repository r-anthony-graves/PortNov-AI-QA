# Quickstart: FIX-053 Chat Template Markdown toolbar

## Pre-fix evidence

- Date: 2026-06-29
- UI readiness: `GET http://localhost:64921/Chats` was unavailable; `docker compose -f Util/docker-compose.yml up --build -d` was started for UI verification and `/Chats` returned HTTP 200.
- Command:

```powershell
dotnet test Portal.UiTests/Portal.UiTests.csproj --no-restore --settings Portal.UiTests/portal-ui.local.runsettings --filter FullyQualifiedName~FIX_053_chat_template_markdown_toolbar
```

- Result: expected UI fail, 0/1. Assertion reported `Code toolbar button was not visible`, `View/Edit was not right-aligned; right gap was 561.34px`, and code button geometry was unavailable, confirming the current behavior before production changes.

## Implementation checks

- `Portal/wwwroot/js/chat-template-editor.js` now allows Bootstrap-Markdown `cmdCode` and no longer blocks `Ctrl+K`.
- Links/images/quote remain blocked through `blockedButtons` and `blockedShortcutKeys`.
- `Portal/wwwroot/js/chat-template-editor.js` marks the preview button group with `system-prompt-view-toggle-group`.
- `Portal/wwwroot/css/style.css` uses scoped flex layout for `.system-prompt-editor-root .md-header.btn-toolbar`, keeping formatting groups left and pushing `View/Edit` right with `margin-left: auto`.
- `Portal.UiTests/FB-059-chat-template-markdown-presets.cs` was updated for the owner-approved toolbar contract: `Code` is expected, while links/images/quote remain restricted.
- No Database project, EF model, `.env.example`, `ChatWebApp` or runtime prompt contract changes were made for FIX-053.

## Post-fix evidence

- Date: 2026-06-29
- Compose rebuild: `docker compose -f Util/docker-compose.yml up --build -d` completed after implementation so the running Portal used updated static assets.
- Command:

```powershell
dotnet test Portal.UiTests/Portal.UiTests.csproj --no-restore --settings Portal.UiTests/portal-ui.local.runsettings --filter FullyQualifiedName~FIX_053_chat_template_markdown_toolbar
```

- Result: passed 1/1. `Code` button was visible/enabled, clicking it inserted Markdown backticks, links/images/quote remained hidden, and `View/Edit` was right-aligned while formatting buttons stayed left.
- First combined adjacent FIX-051/FIX-052 command hit a transient EF seeding concurrency conflict while tests ran in parallel against the same UI user. Both adjacent regressions were rerun separately:

```powershell
dotnet test Portal.UiTests/Portal.UiTests.csproj --no-restore --settings Portal.UiTests/portal-ui.local.runsettings --filter FullyQualifiedName~FIX_051_chat_template_markdown_preview
dotnet test Portal.UiTests/Portal.UiTests.csproj --no-restore --settings Portal.UiTests/portal-ui.local.runsettings --filter FullyQualifiedName~FIX_052_chat_template_markdown_highlight
```

- Result: passed 1/1 and 1/1. Markdown preview line breaks, sanitizer behavior, JSON highlighting and editor padding remain intact.
- Adjacent FB-059 command:

```powershell
dotnet test Portal.UiTests/Portal.UiTests.csproj --no-restore --settings Portal.UiTests/portal-ui.local.runsettings --filter "FullyQualifiedName~FB_059|FullyQualifiedName~FB059"
```

- Result: passed 3/3 after updating the baseline toolbar restriction expectation for owner-approved `Code`.
- Build:

```powershell
dotnet build Portal/Portal.csproj --no-restore
```

- Result: passed with 0 warnings and 0 errors.
- Browser launch scan: `Portal.UiTests/FIX-053-chat-template-markdown-toolbar.cs` uses `UiBrowserLauncher.LaunchAsync(...)` and contains no direct `playwright.Chromium.LaunchAsync(...)`.
- Diff hygiene: `git diff --check` passed with CRLF warnings only.
- Compose cleanup: the stack started for FIX-053 UI verification was stopped with `docker compose -f Util/docker-compose.yml down`.

## Closeout

- `FIX-053` was closed in `docs/Bug-Backlog.md` after pre/post UI trace, adjacent regressions, build, no-schema/no-env check and before final commit.
- Commit only FIX-053 files on branch `FIX-053-chat-template-markdown-toolbar` with message `fix(FIX-053): chat template markdown toolbar`; final hash is reported after commit creation.
