# Quickstart: FIX-055 Client notification template save redirects to 404

## Pre-fix Trace

2026-07-04:

```powershell
dotnet test Portal.UiTests/Portal.UiTests.csproj --settings Portal.UiTests/portal-ui.local.runsettings --filter "FullyQualifiedName~FIX_055_client_template_save_redirect"
```

Result: failed as expected before production fix.

Observed failure:

```text
Assert.Equal() Failure: Values differ
Expected: 200
Actual:   404
```

Trace: saving an existing email client notification template produced a final
GET to `Chats/Edit/...?...tab=client-templates` with HTTP 404.

## Post-fix Verification

2026-07-04:

```powershell
docker compose -f Util/docker-compose.yml up --build -d
```

Result: Portal/ChatWebApp images rebuilt and containers restarted. Portal
release build inside compose succeeded with existing nullable warnings.

```powershell
dotnet test Portal.UiTests/Portal.UiTests.csproj --settings Portal.UiTests/portal-ui.local.runsettings --filter "FullyQualifiedName~FIX_055_client_template_save_redirect"
```

Result: passed, 1/1.

```powershell
dotnet build Portal/Portal.csproj --no-restore
```

Result: passed, 0 warnings, 0 errors.

## Commands

```powershell
dotnet test Portal.UiTests/Portal.UiTests.csproj --settings Portal.UiTests/portal-ui.local.runsettings --filter "FullyQualifiedName~FIX_055_client_template_save_redirect"
dotnet build Portal/Portal.csproj --no-restore
```
