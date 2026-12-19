# Quickstart: FIX-003 structured extraction JSON failures

## Preconditions

- Current branch: `FIX-003-structured-extraction-json-failures`.
- Active Spec Kit directory: `specs/FIX-003-structured-extraction-json-failures`.
- `Portal.UiTests` must use `Portal.UiTests/UiBrowserLauncher.cs`; feature-specific tests must not call `playwright.Chromium.LaunchAsync(...)` directly.
- UI tests require Portal at `http://localhost:64921/Chats` and ChatWebApp at the configured `CHATWEBAPP_UI_BASE_URL` or default local URL.

## Build Checks

```powershell
dotnet build Portal.Tests/Portal.Tests.csproj
dotnet build Portal.UiTests/Portal.UiTests.csproj
```

FIX-003 result on 2026-05-11:

- `dotnet build Portal.Tests/Portal.Tests.csproj`: passed, 0 warnings, 0 errors.
- `dotnet build Portal.UiTests/Portal.UiTests.csproj`: passed, 0 warnings, 0 errors.

If full solution verification is needed and local SSDT/Database tooling supports it:

```powershell
dotnet build Portal.sln
```

FIX-003 solution-build note on 2026-05-11:

- `dotnet build Portal.sln`: blocked by local SSDT tooling in dotnet CLI. `Database/Database.sqlproj` imports `$(MSBuildExtensionsPath)\Microsoft\VisualStudio\v$(VisualStudioVersion)\SSDT\Microsoft.Data.Tools.Schema.SqlTasks.targets`, which is not installed for this CLI context. Fallback project builds above passed.

## Backend Tests

Run targeted ChatAi tests:

```powershell
dotnet test Portal.Tests/Portal.Tests.csproj --filter "FullyQualifiedName~StructuredDataCollectionServiceTests"
```

Expected coverage:

- markdown/prose-wrapped JSON envelope parses successfully;
- invalid JSON preserves previous `BusinessDataJson`;
- prompt asks for one JSON object without markdown/prose/comments;
- prompt examples do not contain anchor personal values or universal firstName/phone/email schema;
- short-answer context guidance uses transcript and immediately preceding assistant question;
- parse failure diagnostics include error code and bounded redacted preview without full raw response.

## UI Readiness

Check Portal:

```powershell
Invoke-WebRequest -Uri http://localhost:64921/Chats -UseBasicParsing
```

If Portal/ChatWebApp are not running, start compose:

```powershell
docker compose -f Util/docker-compose.yml up --build -d
```

Wait until `/Chats` returns HTTP response before running UI tests.

## Pre-Fix UI Trace

Before changing production code, add/update:

```text
Portal.UiTests/FIX-003-structured-extraction-json-failures.cs
```

Run:

```powershell
dotnet test Portal.UiTests/Portal.UiTests.csproj --settings Portal.UiTests/portal-ui.local.runsettings --filter FullyQualifiedName~FIX003
```

- **Date**: 2026-05-11.
- **Command**: `dotnet test Portal.UiTests/Portal.UiTests.csproj --settings Portal.UiTests/portal-ui.local.runsettings --filter FullyQualifiedName~FIX003`
- **Expected pre-fix result**: fail or diagnostic trace showing incomplete `Collected fields` / structured extraction parse failure after multi-turn simple intake with JSON wrapping.
- **Actual pre-fix result**: failed as expected: `FIX003_PrePost_SimpleStructuredExtractionKeepsAllCollectedFields` reported `ErrorCode=JsonReaderException` and `BusinessDataJson={}` for session `5bb2da48-4480-44dc-bb62-bc5147251b20`.
- **Diagnostic artifact**: test output from the pre-fix command above.
- **Notes**: `/Chats` was initially unavailable; compose stack was started with `docker compose -f Util/docker-compose.yml up --build -d`, then readiness returned `HTTP 200`.

## Pre-Fix Backend Regression Trace

- **Date**: 2026-05-11.
- **Command**: `dotnet test Portal.Tests/Portal.Tests.csproj --filter "FullyQualifiedName~StructuredDataCollectionServiceTests"`
- **Actual pre-fix result**: failed as expected after adding FIX-003 regression coverage. Failures covered markdown/prose-wrapped JSON parsing, prompt hardening/short-answer guidance, and bounded redacted response preview. Existing preservation coverage and new invalid-state preservation checks passed.
- **Post-fix targeted result**: passed after implementation: 15 passed, 0 failed. Coverage includes accepted wrapped/loose envelope shapes, rejected invalid envelope shapes, previous state preservation, prompt hardening, short-answer guidance and bounded redacted diagnostics.

## Post-Fix UI Regression

After backend fix and backend tests, run the same filter:

```powershell
dotnet test Portal.UiTests/Portal.UiTests.csproj --settings Portal.UiTests/portal-ui.local.runsettings --filter FullyQualifiedName~FIX003
```

- **Date**: 2026-05-11.
- **Command**: `dotnet test Portal.UiTests/Portal.UiTests.csproj --settings Portal.UiTests/portal-ui.local.runsettings --filter FullyQualifiedName~FIX003`
- **Expected post-fix result**: pass; all provided values appear in Portal Sessions `Collected fields`; no full raw provider response appears in diagnostics.
- **Actual post-fix result**: passed: 1 passed, 0 failed, duration 41s.
- **Diagnostic artifact**: test output from the post-fix command above.
- **Notes**: compose stack was rebuilt with `docker compose -f Util/docker-compose.yml up --build -d`; readiness returned `HTTP 200`; stack was stopped after the post-fix UI run with `docker compose -f Util/docker-compose.yml down`.

If compose was started only for tests:

```powershell
docker compose -f Util/docker-compose.yml down
```

## Observability Verification

Verify failure logs include:

- `chat_ai.structured_collection_failed`;
- `SessionId`;
- `ClientMessageId`;
- `ErrorCode`;
- bounded redacted response-shape preview;
- no full raw LLM response;
- no provider API key, full prompt, full transcript, email-like token or phone-like token unmasked.

## Database and .env Checks

- Database schema compare/sync: not applicable, no schema changes.
- EF model/Database project sync: not applicable, no model changes.
- `.env.example`: not applicable, no new connection, provider or runtime variable.
