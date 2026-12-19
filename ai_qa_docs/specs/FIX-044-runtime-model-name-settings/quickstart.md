# Quickstart: FIX-044 runtime model name settings

## Pre-Fix Evidence

- Date: 2026-06-23
- Branch: `FIX-044-runtime-model-name-settings`
- Expected defect: with configured model `ollama_chat/mistral-small3.2:24b`, runtime debug and AI run metadata still show `llama3`.

### UI Diagnostic

Command:

```powershell
dotnet test Portal.UiTests/Portal.UiTests.csproj --settings Portal.UiTests/portal-ui.local.runsettings --filter FullyQualifiedName~FIX_044_runtime_model_name_settings
```

Result: PASS pre-fix diagnostic, 1/1. Docker compose was unavailable because the Docker daemon was not running, so Portal was started with the documented local `dotnet run` fallback.

### Backend Reproduction

Command:

```powershell
dotnet test Portal.Tests/Portal.Tests.csproj --filter FIX044
```

Result: EXPECTED FAIL. `FIX044_StreamReplyAsync_UsesConfiguredLiteLlmModelInRunAndDebugRequest` reported `provider.Requests.Last().Model` as `llama3` instead of `ollama_chat/mistral-small3.2:24b`.

## Post-Fix Verification

### Backend Regression

Command:

```powershell
dotnet test Portal.Tests/Portal.Tests.csproj --filter "FIX044|ChatOrchestrationStreaming"
```

Result: PASS, 8/8.

### UI Diagnostic

Command:

```powershell
dotnet test Portal.UiTests/Portal.UiTests.csproj --settings Portal.UiTests/portal-ui.local.runsettings --filter FullyQualifiedName~FIX_044_runtime_model_name_settings
```

Result: PASS, 1/1.

### Build

Command:

```powershell
dotnet build Portal/Portal.csproj --no-restore
```

Result: PASS.

## Scope Checks

- Database changes: none.
- `.env.example` changes: none.
- Secret/PII logging: model name is non-secret configuration; no API keys or user content should be added.
