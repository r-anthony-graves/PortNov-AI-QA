# Quickstart: FB-038 Runtime debug panel

## Local configuration

Set the optional non-secret setting in the Portal runtime environment or local `.env` when you need the panel:

```text
ServiceDebugPanel__LoginPattern=artem.oganesyan*@gmail.com
```

Leave it empty or unset to disable the panel for everyone.

## Checks

1. Build:

   ```powershell
   dotnet build Portal.sln
   ```

2. Backend tests:

   ```powershell
   dotnet test Portal.Tests/Portal.Tests.csproj --filter FB038
   ```

   These cover wildcard access, bounded runtime storage and SignalR notifier publishing.

3. UI readiness:

   ```powershell
   Invoke-WebRequest -Uri http://localhost:64921/Chats -UseBasicParsing
   ```

4. UI tests:

   ```powershell
   dotnet test Portal.UiTests/Portal.UiTests.csproj --settings Portal.UiTests/portal-ui.local.runsettings --filter FB038
   ```

   For enabled/live behavior, Portal must be started with `ServiceDebugPanel__LoginPattern` matching `PORTAL_UI_EMAIL`.

5. Database check:

   Confirm there are no FB-038 changes under `Database/` and no `ApplicationDbContext` changes.

6. Backlog closeout:

   After successful checks, update only FB-038 in `docs/Feature-Backlog.md` from `[ ]` to `[x]`.

## Performed inspections 2026-05-22

- `dotnet build Portal/Portal.csproj` - passed.
- `dotnet build Portal.sln` - blocked by missing local Visual Studio SSDT targets for `Database/Database.sqlproj`; Portal, ChatWebApp and test projects compiled before this Database project error.
- `dotnet test Portal.Tests/Portal.Tests.csproj --filter FB038` - passed, 5/5.
- `dotnet test Portal.UiTests/Portal.UiTests.csproj --settings Portal.UiTests/portal-ui.local.runsettings --filter FB038` - passed, 1/1 after temporary local `dotnet run` Portal startup.
- Docker compose startup was unavailable because the Docker daemon was not running.
