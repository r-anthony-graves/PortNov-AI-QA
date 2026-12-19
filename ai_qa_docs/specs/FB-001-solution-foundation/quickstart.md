# Quickstart: The Basis of Solution

## Preconditions

- .NET 8 SDK installed.
- To check `Database.sqlproj`, Visual Studio/SSDT or compatible MSBuild tooling is desirable.
- For Docker verification installed Docker.
- Secrets and real connection strings are not stored in the repository.

## Configuration without secrets

Check before starting and assembly:

- `ChatWebApp/` does not contain real connection bars, passwords, tokens or API keys.
- `Portal/appsettings.json` and `Portal/appsettings.Development.json` do not receive new secrets under FB-001.
- Local secrets use user secrets, environment variables, or a developer startup profile, but not tracked files.
- If an existing secret is found in the legacy code, do not reproduce it in new files and fix it as a separate security follow-up.

## Local assembly check

```powershell
dotnet build Portal.sln
```

Output expected: `Portal` and `ChatWebApp` are assembled from the same solution. If `Database.sqlproj` is not collected due to the lack of SSDT tooling, it is fixed as a local blocker and not replaced by EF migrations.

## Checking ChatWebApp

```powershell
dotnet build ChatWebApp\ChatWebApp.csproj
dotnet run --project ChatWebApp\ChatWebApp.csproj
```

Outcome Expected: The app starts as ASP.NET Core Razor Pages/Web App and shows a minimum start page or health-like response without business chat features.

## ChatWebApp Docker Verification

```powershell
docker build -t chatwebapp-foundation -f ChatWebApp\Dockerfile .
```

The image is collected without hardcoded secrets. If Docker is not available, lock the blocker as a result of implementation.

Actual local check: Docker CLI is installed, but the Docker Desktop/Linux engine is not running, so build is blocked by a connection error to `dockerDesktopLinuxEngine`. After starting Docker daemon, the command above must be repeated.

## Database verification

Check out the `Database` project:

- existing ZZXPH0ZZ/Identity/UserProfile facilities remain in `dbo`;
- Added `chat` SQL schema for future `ChatWebApp` objects
- `Database/chat/chat.sql` is included in `Database/Database.sqlproj`;
- No business chat tables have been added to FB-001.
- There are no EF migrations.

Before schema sync with target database:

1. Perform schema compare.
2. Make sure that diff only adds the expected `chat` scheme if it is not already available.
3. Ensure that diff does not remove or modify existing `dbo` objects in unexpected ways.
4. After sync check the presence of `chat` and the safety of Identity/UserProfile objects in `dbo`.

## UI/navigation

- Check that `Portal` starts from the previous default route `{controller=Home}/{action=Main}/{id?}`.
- Check that sidebar/topbar/breadcrumb/profile/search in `Portal` is not changed.
- Check the `ChatWebApp` start page on desktop/mobile: the page must answer 200, show `ChatWebApp`, explicitly report that the chat business functions are not yet implemented, and have no visual overlays on narrow and wide viewport.

## Observability checklist

Check for `Portal`:

- Serilog remains connected to `Portal/Program.cs`.
- FB-001 changes do not break the existing Identity/navigation flow.
- FB-001 does not add new logs with secrets, tokens, passwords, connection strings or redundant personal data.

Check for `ChatWebApp` after `ChatWebApp/Program.cs`:

- Startup and shutdown applications are diagnosed through standard logging of the .NET/Serilog-compatible pipeline.
- Critical Configuration Errors, Base Connection and Docker startups have a diagnosable message without revealing secrets.
- Logs do not contain real connection strings, tokens, passwords or redundant personal data.
- Failures should not be silent: if the initial check cannot be performed, the blocker is fixed as a result of the implementation.

## Actual results of FB-001

- `dotnet build ChatWebApp\ChatWebApp.csproj`: PASS, `0 Warning(s)`, `0 Error(s)`.
- HTTP check `ChatWebApp` on `http://127.0.0.1:2515/`: PASS, status 200, the start page contains `ChatWebApp` and the `Business chat features are not implemented yet.` message.
- `dotnet build Portal.sln`: BLOCKED local SSDT tooling for `Database/Database.sqlproj`; while `Portal` and `ChatWebApp` are collected, the error relates to the missing `Microsoft.Data.Tools.Schema.SqlTasks.targets` in the current `dotnet CLI` environment.
- `dotnet build Database\Database.sqlproj`: BLOCKED by the same missing SSDT/MSBuild tooling.
- `docker build -t chatwebapp-foundation -f ChatWebApp\Dockerfile .`: BLOCKED, Docker daemon `dockerDesktopLinuxEngine` not launched.
- Schema compare/sync with target database: NOT RUN, target base / connection profile is not specified. Expected diff for FB-001: Adding a `chat` circuit without damaging changes to `dbo`.
- Secret check: new `ChatWebApp` files do not contain connection strings, passwords or tokens; legacy `Portal/appsettings.json` found an existing connection string with a password, the extraction of secrets is fixed by a separate backlog task.
