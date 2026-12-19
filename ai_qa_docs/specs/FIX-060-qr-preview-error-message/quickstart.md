# Quickstart: FIX-060 QR preview error message

## Scope

Fix the QR code modal on `Chat Templates -> Edit -> Links` so a successfully loaded QR image does not show the inline message `QR preview could not be loaded.` or the matching error notification.

## Commands

### Readiness

```powershell
Invoke-WebRequest -UseBasicParsing http://localhost:64921/Chats
```

If Portal is not running:

```powershell
docker compose -f Util/docker-compose.yml up --build -d
```

If Docker is unavailable, local fallback:

```powershell
$keysPath = Join-Path (Get-Location) '.verify-build/DataProtection-Keys'
New-Item -ItemType Directory -Force -Path $keysPath | Out-Null
$env:ASPNETCORE_URLS='http://localhost:64921'
$env:ASPNETCORE_ENVIRONMENT='Development'
$env:DataProtection__KeysPath=$keysPath
dotnet run --project Portal/Portal.csproj --no-launch-profile --no-restore
```

### Pre-fix UI evidence

```powershell
dotnet test Portal.UiTests/Portal.UiTests.csproj --settings Portal.UiTests/portal-ui.local.runsettings --filter FullyQualifiedName~FIX_060_qr_preview_error_message
```

Expected before production UI-state change: fail because QR image is loaded but `.chat-link-qr-image-error` remains visible.

Actual pre-fix run, 2026-07-07:

- Portal readiness: initial `Invoke-WebRequest -UseBasicParsing http://localhost:64921/Chats` failed with connection refused.
- Standard compose attempt failed because Docker Desktop daemon `dockerDesktopLinuxEngine` was not running:
  `docker compose -f Util/docker-compose.yml up --build -d`.
- Local fallback used with workspace DataProtection keys:
  `ASPNETCORE_URLS=http://localhost:64921`, `ASPNETCORE_ENVIRONMENT=Development`, `DataProtection__KeysPath=.verify-build/DataProtection-Keys`, `dotnet run --project Portal/Portal.csproj --no-launch-profile --no-restore`.
- Command:
  `dotnet test Portal.UiTests/Portal.UiTests.csproj --settings Portal.UiTests/portal-ui.local.runsettings --filter FullyQualifiedName~FIX_060_qr_preview_error_message`
- Result: expected fail, 1 failed / 0 passed.
- Diagnostic: `QR preview image is loaded, but the inline 'QR preview could not be loaded.' error is visible.`

### Build

```powershell
dotnet build Portal/Portal.csproj --no-restore
```

Actual build run, 2026-07-07:

- Command: `dotnet build Portal/Portal.csproj --no-restore`
- Result: passed, 0 warnings / 0 errors.

### Adjacent backend regression

```powershell
dotnet test Portal.Tests/Portal.Tests.csproj --filter FullyQualifiedName~FB062
```

Actual backend run, 2026-07-07:

- Command: `dotnet test Portal.Tests/Portal.Tests.csproj --filter FullyQualifiedName~FB062`
- Result: passed, 7 passed / 0 failed.
- Note: existing nullable warnings in unrelated tests were emitted; no errors.

### Post-fix UI regression

```powershell
dotnet test Portal.UiTests/Portal.UiTests.csproj --settings Portal.UiTests/portal-ui.local.runsettings --filter FullyQualifiedName~FIX_060_qr_preview_error_message
```

Expected after UI-state change: pass.

Actual post-fix run, 2026-07-07:

- Command:
  `dotnet test Portal.UiTests/Portal.UiTests.csproj --no-build --settings Portal.UiTests/portal-ui.local.runsettings --filter FullyQualifiedName~FIX_060_qr_preview_error_message`
- Result: passed, 1 passed / 0 failed.
- Note: an earlier post-fix run without `--no-build` was blocked by the locally running `Portal.exe` file lock; after rebuilding `Portal.UiTests` with Portal stopped, the UI regression was run no-build against the local Portal fallback.

### Adjacent FB-062 UI regression

```powershell
dotnet test Portal.UiTests/Portal.UiTests.csproj --settings Portal.UiTests/portal-ui.local.runsettings --filter FullyQualifiedName~FB_062_chat_link_qr_code
```

Actual adjacent UI run, 2026-07-07:

- Command:
  `dotnet test Portal.UiTests/Portal.UiTests.csproj --no-build --settings Portal.UiTests/portal-ui.local.runsettings --filter FullyQualifiedName~FB_062_chat_link_qr_code`
- Result: passed, 1 passed / 0 failed.

## Verification notes

- Database checks: not applicable; `git diff --name-only -- Database` returned no files.
- `.env.example`: not applicable; no environment variables or integrations added.
- Observability/security: no new server logs, no secrets/PII added; real image load failure notification remains.
- Static checks: no direct `Chromium.LaunchAsync(...)` calls in FIX-060/FB-062 UI tests; no native `alert(` or `confirm(` in changed QR UI files.
- Branch/commit: final commit on `FIX-060-qr-preview-error-message` with message `fix(FIX-060): qr preview error message`; commit hash is reported in the final response.
