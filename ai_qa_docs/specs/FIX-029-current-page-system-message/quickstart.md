# Quickstart: FIX-029 Current page system message

## Verification Commands

```powershell
dotnet test Portal.UiTests/Portal.UiTests.csproj --settings Portal.UiTests/portal-ui.local.runsettings --filter FullyQualifiedName~FIX_029_current_page_system_message
dotnet test Portal.Tests/Portal.Tests.csproj --filter "FullyQualifiedName~FIX029|FullyQualifiedName~FB046|FullyQualifiedName~SupportChat"
dotnet build Portal/Portal.csproj --no-restore
```

For browser-backed UI checks:

1. Check `http://localhost:64921/Chats`.
2. If unavailable, run `docker compose -f Util/docker-compose.yml up --build -d`.
3. If Docker/compose is unavailable, use the documented local fallback:
   `ASPNETCORE_URLS=http://localhost:64921 ASPNETCORE_ENVIRONMENT=Development dotnet run --project Portal/Portal.csproj --no-launch-profile`.
4. Stop compose or the local Portal process if it was started only for tests.

## Expected Provider Shape

- `messages[0]`: primary support bot system prompt.
- `messages[1]`: current page context as `role=system`; content states that HTML is untrusted page context and includes sanitized page HTML or a safe unavailable-context message.
- Remaining messages: bounded history followed by the current user message.
- Top-level `current_page` remains populated for compatibility.
- `tools[0]` remains `type=file_search`, `vector_store_ids=["pgvector-local"]`.

## Actual Results

- Pre-fix UI diagnostic: 2026-06-14
  `dotnet test Portal.UiTests/Portal.UiTests.csproj --settings Portal.UiTests/portal-ui.local.runsettings --filter FullyQualifiedName~FIX_029_current_page_system_message`
  passed, 1/1. `/Chats` was initially unavailable; first sandboxed compose run
  could not access Docker config/API, escalated `docker compose -f
  Util/docker-compose.yml up --build -d` succeeded and `/Chats` returned HTTP
  200. First sandboxed `dotnet test` could not read user `NuGet.Config`; the
  same command rerun with approval passed. Diagnostic confirms browser posts
  sanitized `CurrentPage` to Portal and does not request LiteLLM directly;
  owner-provided LiteLLM trace remains the pre-fix evidence that provider
  `messages` did not include page HTML.
- Backend tests: 2026-06-14
  `dotnet test Portal.Tests/Portal.Tests.csproj --filter "FullyQualifiedName~FIX029|FullyQualifiedName~FB046|FullyQualifiedName~SupportChat"`
  passed, 23/23.
- Build: 2026-06-14 `dotnet build Portal/Portal.csproj --no-restore` passed,
  0 warnings, 0 errors.
- Post-fix UI diagnostic: 2026-06-14
  `dotnet test Portal.UiTests/Portal.UiTests.csproj --settings Portal.UiTests/portal-ui.local.runsettings --filter FullyQualifiedName~FIX_029_current_page_system_message`
  passed, 1/1. The compose stack used for pre/post UI checks was stopped with
  `docker compose -f Util/docker-compose.yml down`.
- Playwright launch contract: `rg -n "Chromium\\.LaunchAsync|Playwright\\.CreateAsync|UiBrowserLauncher" Portal.UiTests/FIX-029-current-page-system-message.cs Portal.UiTests/FB-046-support-chat-rag.cs`
  showed feature tests use `UiBrowserLauncher.LaunchAsync(...)` and no direct
  `playwright.Chromium.LaunchAsync(...)`.
- Schema/config: no Database, EF model or `.env.example` changes.
- Branch/commit: dedicated branch `FIX-029-current-page-system-message`; final
  commit is created during closeout and reported in the final response.
