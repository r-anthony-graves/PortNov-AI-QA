# Quickstart: FIX-051 Chat Template Markdown preview

## Pre-fix evidence

- Date: 2026-06-29
- UI readiness: `GET http://localhost:64921/Chats` was unavailable; `docker compose -f Util/docker-compose.yml up --build -d` was started for UI verification and `/Chats` returned HTTP 200.
- First compile-only attempt failed because the new test was missing `Portal.Models.Settings`; fixed before production changes.
- Second setup attempt failed on stale test data cleanup with `FK_ChatLinks_ChatTemplates`; removed cleanup dependency before production changes.
- Command:

```powershell
dotnet test Portal.UiTests/Portal.UiTests.csproj --no-restore --settings Portal.UiTests/portal-ui.local.runsettings --filter FullyQualifiedName~FIX_051_chat_template_markdown_preview
```

- Result: expected UI fail, 0/1. Assertion failed because first preview paragraph rendered `Line one\nLine two` without `<br>`, confirming the current parser does not render soft line breaks as visible breaks. The same test also covers fenced code block and sanitizer expectations for post-fix.

## Implementation checks

- `markdown-it@14.1.0` and `dompurify@3.2.6` browser assets plus license files are vendored under `Portal/wwwroot/lib`; no npm/build pipeline and no runtime CDN dependency.
- `Portal/Views/Chats/_EditorScripts.cshtml` loads `markdown-it` and DOMPurify before `chat-template-editor.js`.
- `Portal/wwwroot/js/chat-template-editor.js` uses `markdown-it({ breaks: true, html: false, linkify: false, typographer: false })` when available and DOMPurify when available.
- Existing defensive sanitizer fallback remains and removes images, scripts, iframes, unsafe URI attrs, event attrs, `style` and `srcdoc`.
- No Database project, EF model, `.env.example`, `ChatWebApp` or runtime prompt contract changes were made for FIX-051.
- Observability/security: no server logs were added; client fallback notification does not include prompt body or preset body.

## Post-fix evidence

- Date: 2026-06-29
- Compose rebuild: `docker compose -f Util/docker-compose.yml up --build -d` completed after implementation so the running Portal used updated static assets.
- Command:

```powershell
dotnet test Portal.UiTests/Portal.UiTests.csproj --no-restore --settings Portal.UiTests/portal-ui.local.runsettings --filter FullyQualifiedName~FIX_051_chat_template_markdown_preview
```

- Result: passed 1/1. Preview rendered soft line break as `<br>`, fenced code as visible `<pre><code>` with preserved DOM text newlines, and unsafe content stayed inactive/absent.
- Follow-up CSS verification: owner reported JSON still displayed as one line. Root cause was global `code { white-space: nowrap; }`; `Portal/wwwroot/css/style.css` now overrides `pre code` only inside `.system-prompt-editor-root .md-preview`, and the FIX-051 UI test asserts computed code white-space contains `pre` and is not `nowrap`.
- Follow-up command: `dotnet test Portal.UiTests/Portal.UiTests.csproj --no-restore --settings Portal.UiTests/portal-ui.local.runsettings --filter FullyQualifiedName~FIX_051_chat_template_markdown_preview` passed 1/1 after rebuilding compose.
- Adjacent command:

```powershell
dotnet test Portal.UiTests/Portal.UiTests.csproj --no-restore --settings Portal.UiTests/portal-ui.local.runsettings --filter "FullyQualifiedName~FB_059|FullyQualifiedName~FB059"
```

- Result: passed 3/3. Default View mode, toolbar restrictions, preset Cancel/Confirm, persistence and validation preservation remain intact.
- Build:

```powershell
dotnet build Portal/Portal.csproj --no-restore
```

- Result: passed with 0 warnings and 0 errors; rerun after CSS follow-up also passed with 0 warnings and 0 errors.
- Browser launch scan: `Portal.UiTests/FIX-051-chat-template-markdown-preview.cs` uses `UiBrowserLauncher.LaunchAsync(...)` and contains no direct `playwright.Chromium.LaunchAsync(...)`.
- Diff hygiene: `git diff --check` passed with CRLF warnings only.
- Compose cleanup: the stack started for FIX-051 UI verification was stopped with `docker compose -f Util/docker-compose.yml down`.

## Closeout

- `FIX-051` was closed in `docs/Bug-Backlog.md` after pre/post UI trace, adjacent FB-059 UI regression, build, no-schema/no-env check and before final commit.
- Commit only FIX-051 files on branch `FIX-051-chat-template-markdown-preview` with message `fix(FIX-051): chat template markdown preview`; final hash is reported after commit creation.
