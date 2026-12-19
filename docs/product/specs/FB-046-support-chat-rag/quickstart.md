# Quickstart: RAG support bot

## Environment

Update tracked examples during implementation:

```env
Bot__BaseUrl=http://192.168.0.234:4000
Bot__Model=support
LiteLlm__ApiKey=<litellm-api-key>
```

`Bot__BaseUrl` and `Bot__Model` are non-secret. `LiteLlm__ApiKey` remains secret and must use local/runtime configuration only.

## Local Build

```powershell
dotnet build Portal.sln
```

If the .NET CLI cannot build `Database.sqlproj` because SSDT targets are unavailable, record the blocker and run the full solution build through installed Visual Studio MSBuild.

## Backend Tests

Run focused support-chat tests:

```powershell
dotnet test Portal.Tests/Portal.Tests.csproj --filter "FullyQualifiedName~FB046|FullyQualifiedName~SupportChat"
```

Expected backend coverage:

- `[Authorize]` and antiforgery remain required.
- empty/too-long validation still rejects before provider call.
- `Bot__BaseUrl` is preferred over `LiteLlm__BaseUrl`; absence falls back safely.
- `Bot__Model=support` is used as request `model`.
- Provider request includes `stream: true`, `messages`, `tools.file_search.vector_store_ids=["pgvector-local"]`, and sanitized `current_page` max 65,536 characters.
- Invalid `HistoryJson` returns HTTP 400 before streaming and before any LiteLLM call.
- Fake provider chunks produce `accepted`, `token`, `completed` events.
- Interrupted provider stream produces `interrupted` without marking partial text as successful.
- Logs do not include raw user message, full current_page, API key or raw provider payload.
- No Database persistence or `ApplicationDbContext` usage is introduced for support chat.

## Optional Real Endpoint Smoke

Only run when local/private network access and key are available:

```powershell
$env:RUN_SUPPORT_BOT_INTEGRATION="true"
$env:Bot__BaseUrl="http://192.168.0.234:4000"
$env:Bot__Model="support"
$env:LiteLlm__ApiKey="<local-secret>"
dotnet test Portal.Tests/Portal.Tests.csproj --filter "FullyQualifiedName~SupportBotIntegration"
```

If the endpoint is unavailable, record as skipped/blocked for integration smoke; unit tests with fake provider remain required.

## UI Test Readiness

Check Portal availability:

```powershell
try { (Invoke-WebRequest -UseBasicParsing http://localhost:64921/Chats -TimeoutSec 5).StatusCode } catch { $_.Exception.Message }
```

If Portal is not running, start compose:

```powershell
docker compose -f Util/docker-compose.yml up --build -d
```

Wait until `/Chats` returns an HTTP response.

## UI Tests

```powershell
dotnet test Portal.UiTests/Portal.UiTests.csproj --settings Portal.UiTests/portal-ui.local.runsettings --filter "FullyQualifiedName~FB_046_support_chat_rag"
```

Expected UI coverage:

- authenticated user can submit from existing lower-left support widget;
- browser request goes to Portal only, not `Bot__BaseUrl`, `192.168.0.234:4000`, `localhost:4000` or LiteLLM domain;
- `current_page` snapshot is captured, sanitized and bounded to 65,536 characters;
- support message renders incrementally as chunks/tokens arrive;
- final completion marks the message as received;
- integration/interrupted error state is visible and recoverable;
- desktop/mobile layout from FB-045 remains non-overlapping;
- tests use `Portal.UiTests/UiBrowserLauncher.cs`.

If compose was started only for this verification:

```powershell
docker compose -f Util/docker-compose.yml down
```

## Environment Example Checks

Verify:

```powershell
Select-String -Path Portal/.env.example,Util/.env.portal.example -Pattern "Bot__BaseUrl|Bot__Model|LiteLlm__ApiKey"
```

Expected:

- `Bot__BaseUrl=http://192.168.0.234:4000`
- `Bot__Model=support`
- no real API keys/secrets.

## Database Checks

No schema sync is expected. Verify implementation did not modify Database project or EF mappings:

```powershell
git diff -- Database Portal/Data/ApplicationDbContext.cs --stat
```

Expected result: no Database project schema changes and no support-chat persistent entities.

## Feature Backlog Closeout

After successful implementation and checks, update only `FB-046` in `docs/Feature-Backlog.md` from `[ ]` to `[x]` before final commit. If any required verification is blocked, leave `[ ]` and document the blocker here and in the final report.

## Implementation Verification Results - 2026-06-14

### Environment and configuration

- `Portal/.env.example` and `Util/.env.portal.example` contain non-secret `Bot__BaseUrl=http://192.168.0.234:4000` and `Bot__Model=support`.
- `LiteLlm__ApiKey` remains documented as `<litellm-api-key>` only; no real API key was added to tracked env examples.

### Backend tests

```powershell
dotnet test Portal.Tests/Portal.Tests.csproj --filter "FullyQualifiedName~FB046|FullyQualifiedName~SupportChat|FullyQualifiedName~SupportBotIntegration"
```

Result: PASS. 22 tests passed. The gated `SupportBotIntegration` test was included in the run and returned without calling the real endpoint because `RUN_SUPPORT_BOT_INTEGRATION` was not set.

### Optional real endpoint smoke

Result: SKIPPED. `RUN_SUPPORT_BOT_INTEGRATION=true` and a local `LiteLlm__ApiKey` were not provided for this verification pass.

### Build

```powershell
dotnet build Portal.sln
```

Result: CLI BLOCKED for `Database/Database.sqlproj` because dotnet CLI could not import SSDT targets:
`Microsoft.Data.Tools.Schema.SqlTasks.targets`.

```powershell
& 'C:\Program Files\Microsoft Visual Studio\18\Enterprise\MSBuild\Current\Bin\MSBuild.exe' Portal.sln /m /restore /p:Configuration=Debug
```

Result: PASS. Visual Studio MSBuild built the full solution successfully, including `Database.sqlproj`.

### UI readiness and tests

Initial readiness:

```powershell
try { (Invoke-WebRequest -UseBasicParsing http://localhost:64921/Chats -TimeoutSec 5).StatusCode } catch { $_.Exception.Message }
```

Result: Portal was not running.

Compose startup:

```powershell
docker compose -f Util/docker-compose.yml up --build -d
```

Result: BLOCKED because Docker daemon/Desktop pipe was unavailable.

Fallback startup:

```powershell
ASPNETCORE_URLS=http://localhost:64921 ASPNETCORE_ENVIRONMENT=Development dotnet run --project Portal/Portal.csproj --no-launch-profile --no-build
```

Result: PASS. Portal started locally; `/Chats` returned HTTP 200 after warmup. The temporary Portal process was stopped after UI tests.

FB-046 UI test:

```powershell
dotnet test Portal.UiTests/Portal.UiTests.csproj --settings Portal.UiTests/portal-ui.local.runsettings --filter "FullyQualifiedName~FB_046_support_chat_rag"
```

Result: PASS. 1 test passed.

FB-045 support-chat regression:

```powershell
dotnet test Portal.UiTests/Portal.UiTests.csproj --settings Portal.UiTests/portal-ui.local.runsettings --filter "FullyQualifiedName~FB_045_support_chat_widget"
```

Result: PASS. 2 tests passed.

### Architecture/security checks

- `git diff -- Database Portal/Data/ApplicationDbContext.cs --stat`: PASS, no Database schema or `ApplicationDbContext` changes.
- Support-chat frontend does not contain direct `Bot__BaseUrl`, `192.168.0.234:4000`, `localhost:4000`, LiteLLM domain, or `/v1/chat/completions` calls.
- Support-chat code does not persist messages, `current_page`, or provider payloads to Database, files, `localStorage`, or `sessionStorage`.
- `Portal.UiTests/FB-045-support-chat-widget.cs` and `Portal.UiTests/FB-046-support-chat-rag.cs` use `UiBrowserLauncher` and contain no direct `playwright.Chromium.LaunchAsync(...)`.
- Backend tests assert safe logging metadata and absence of raw user message, raw `current_page` secret values, API key, and raw provider payload in support-chat logs.

### Manual/UI diagnostics

Covered by Playwright:

- lower-left widget layout and desktop/mobile non-overlap via FB-045 regression;
- streaming token render, final `received` state, `interrupted` state, provider `error` state, keyboard submit, and retryable input re-enable via FB-046/FB-045 UI tests.
