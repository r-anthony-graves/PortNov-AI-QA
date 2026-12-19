# Quickstart: FIX-059 wrapper content width

## Scope

CSS-only Portal shared layout fix. The content inside `.wrapper-content` must stop growing after 1600px and remain centered inside the `#page-wrapper` content area.

## Commands

### Readiness

```powershell
Invoke-WebRequest -UseBasicParsing http://localhost:64921/Chats
```

If Portal is not running:

```powershell
docker compose -f Util/docker-compose.yml up --build -d
```

### Pre-fix UI evidence

```powershell
dotnet test Portal.UiTests/Portal.UiTests.csproj --settings Portal.UiTests/portal-ui.local.runsettings --filter FullyQualifiedName~FIX_059_wrapper_content_width
```

Expected before production CSS change: fail because `.wrapper-content` width is greater than 1600px on a 2200px viewport.

Actual pre-fix run, 2026-07-06:

- Portal readiness: Docker compose unavailable because Docker Desktop daemon `dockerDesktopLinuxEngine` was not running. Fallback local run used:
  `ASPNETCORE_URLS=http://localhost:64921 ASPNETCORE_ENVIRONMENT=Development dotnet run --project Portal/Portal.csproj --no-launch-profile`.
- Command:
  `dotnet test Portal.UiTests/Portal.UiTests.csproj --settings Portal.UiTests/portal-ui.local.runsettings --filter FullyQualifiedName~FIX_059_wrapper_content_width`
- Result: expected fail, 1 failed / 0 passed.
- Diagnostic: `viewport=2200;pageContentWidth=1905.00;wrapperWidth=1905.00;leftGap=19.38;rightGap=-19.38;centerDelta=38.76;documentOverflow=0.00`.
- Artifact directory: `Portal.UiTests/TestResults/FIX-059-wrapper-content-width/20260706-230857-PortalWrapperContent_StopsAt1600pxAndStaysCenteredOnWideViewport`.

### Build

```powershell
dotnet build Portal/Portal.csproj --no-restore
```

Actual build run, 2026-07-06:

- Command: `dotnet build Portal/Portal.csproj --no-restore`
- Result: passed, 0 warnings / 0 errors.

### Post-fix UI regression

```powershell
dotnet test Portal.UiTests/Portal.UiTests.csproj --settings Portal.UiTests/portal-ui.local.runsettings --filter FullyQualifiedName~FIX_059_wrapper_content_width
```

Expected after CSS change: pass.

Actual post-fix run, 2026-07-06:

- Command:
  `dotnet test Portal.UiTests/Portal.UiTests.csproj --settings Portal.UiTests/portal-ui.local.runsettings --filter FullyQualifiedName~FIX_059_wrapper_content_width`
- Result: passed, 1 passed / 0 failed.
- Note: the regression waits for the existing `animated fadeInRight` entrance animation before measuring layout; otherwise the transient animation transform shifts the bounding box even when CSS margins are equal.

## Verification notes

- Backend tests: not applicable; no backend branching, data access or validation changed.
- Database checks: not applicable; no Database/EF/schema changes.
- `.env.example`: not applicable; no environment variables or integrations added.
- Observability/security: no runtime logging changes, no secrets/PII added.
- Branch/commit: final commit on `FIX-059-wrapper-content-width` with message `fix(FIX-059): wrapper content width`; commit hash is reported in the final `/speckit.fix` response.
