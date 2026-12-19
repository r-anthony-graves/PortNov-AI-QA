# Quickstart: FIX-052 Chat Template Markdown highlight

## Pre-fix evidence

- Date: 2026-06-29
- UI readiness: `GET http://localhost:64921/Chats` was unavailable; `docker compose -f Util/docker-compose.yml up --build -d` was started for UI verification and `/Chats` returned HTTP 200.
- First sandboxed attempt failed before UI checks because Playwright driver exited during `Playwright.CreateAsync()`. Existing FIX-051 UI test failed the same way, confirming this was an execution-environment issue rather than the new FIX-052 diagnostic. The FIX-052 pre-fix test was rerun outside the sandbox with the same command.
- Command:

```powershell
dotnet test Portal.UiTests/Portal.UiTests.csproj --no-restore --settings Portal.UiTests/portal-ui.local.runsettings --filter FullyQualifiedName~FIX_052_chat_template_markdown_highlight
```

- Result: expected UI fail, 0/1. Assertion reported `window.hljs was not loaded`, no `hljs-*` token spans in `pre code.language-json`, editor textarea padding `0px 0px` and preview padding `0px 0px`, confirming the current behavior before production changes.

## Implementation checks

- `highlight.js v11.11.1` browser asset, GitHub light theme and BSD license are vendored under `Portal/wwwroot/lib/highlightjs`; no npm/build pipeline and no runtime CDN dependency.
- `Portal/Views/Chats/Create.cshtml` and `Portal/Views/Chats/Edit.cshtml` load the local highlight theme with the existing Bootstrap-Markdown editor styles.
- `Portal/Views/Chats/_EditorScripts.cshtml` loads local `highlight.min.js` before `chat-template-editor.js`.
- `Portal/wwwroot/js/chat-template-editor.js` configures markdown-it with a `highlight` callback that applies `hljs.highlight(..., { ignoreIllegals: true })` for supported languages and returns to markdown-it's escaped fallback for missing/unknown/failed highlighting.
- `Portal/wwwroot/css/style.css` adds `padding: 5px` to System Prompt textarea and preview inside the existing 300px editor sizing block.
- No Database project, EF model, `.env.example`, `ChatWebApp` or runtime prompt contract changes were made for FIX-052.
- Observability/security: no server logs were added; no prompt body is logged or emitted in notifications.

## Post-fix evidence

- Date: 2026-06-29
- Compose rebuild: `docker compose -f Util/docker-compose.yml up --build -d` completed after implementation so the running Portal used updated static assets.
- Command:

```powershell
dotnet test Portal.UiTests/Portal.UiTests.csproj --no-restore --settings Portal.UiTests/portal-ui.local.runsettings --filter FullyQualifiedName~FIX_052_chat_template_markdown_highlight
```

- Result: passed 1/1. Preview loaded `window.hljs`, rendered `pre code.language-json` with `hljs-*` token spans, preserved JSON line breaks, and computed editor/preview padding was `5px`.
- Adjacent FIX-051 command:

```powershell
dotnet test Portal.UiTests/Portal.UiTests.csproj --no-restore --settings Portal.UiTests/portal-ui.local.runsettings --filter FullyQualifiedName~FIX_051_chat_template_markdown_preview
```

- Result: passed 1/1. Fenced code, soft line breaks, sanitizer behavior and pre-like code white-space remain intact.
- Adjacent FB-059 command:

```powershell
dotnet test Portal.UiTests/Portal.UiTests.csproj --no-restore --settings Portal.UiTests/portal-ui.local.runsettings --filter "FullyQualifiedName~FB_059|FullyQualifiedName~FB059"
```

- Result: passed 3/3. Default View mode, toolbar restrictions, prompt template Cancel/Confirm, persistence and validation preservation remain intact.
- Build:

```powershell
dotnet build Portal/Portal.csproj --no-restore
```

- Result: passed with 0 warnings and 0 errors.
- Browser launch scan: `Portal.UiTests/FIX-052-chat-template-markdown-highlight.cs` uses `UiBrowserLauncher.LaunchAsync(...)` and contains no direct `playwright.Chromium.LaunchAsync(...)`.
- Diff hygiene: `git diff --check` passed with CRLF warnings only.

## Closeout

- `FIX-052` was closed in `docs/Bug-Backlog.md` after pre/post UI trace, adjacent regressions, build, no-schema/no-env check and before final commit.
- Commit only FIX-052 files on branch `FIX-052-chat-template-markdown-highlight` with message `fix(FIX-052): chat template markdown highlight`; final hash is reported after commit creation.
