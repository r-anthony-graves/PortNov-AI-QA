# Quickstart: FIX-083 Default chat link server from Server__ChatBaseUrl

## Required runtime env for UI trace

Portal must be started with:

```powershell
$env:Server__ChatBaseUrl="http://localhost:2515"
```

For compose, set the same non-secret value in ignored local `Util/.env.portal`
and `Util/.env.chatwebapp` before starting the stack. The tracked examples use
safe placeholders only.

## Pre-fix evidence

Completed on 2026-07-25 UTC. Docker Desktop was not running, so the pre-fix
trace used local `dotnet run` for Portal with workspace DataProtection keys,
workspace attachment storage, and `Server__ChatBaseUrl=http://localhost:2515`.

Command:

```powershell
$env:Server__ChatBaseUrl="http://localhost:2515"
dotnet test Portal.UiTests/Portal.UiTests.csproj --settings Portal.UiTests/portal-ui.local.runsettings --filter FullyQualifiedName~FIX_083_chat_base_url_default
```

Result: failed as expected. Links tab `Server` dropdown did not contain
`Default (http://localhost:2515)` and instead rendered DB-backed
`Product.Name (https://chatby.link)` plus other DB servers.

Artifact:
`Portal.UiTests/TestResults/FIX-083-chat-base-url-default/20260725-183402-FIX_083_chat_base_url_default_RendersConfiguredDefaultAndDatabaseServers`.

## Post-fix verification

Completed on 2026-07-25 UTC. Docker Desktop was not running, so the post-fix
trace used local `dotnet run` for Portal with workspace DataProtection keys,
workspace attachment storage, and `Server__ChatBaseUrl=http://localhost:2515`.
The local Portal process was stopped after the UI trace.

Command:

```powershell
$env:Server__ChatBaseUrl="http://localhost:2515"
dotnet test Portal.UiTests/Portal.UiTests.csproj --no-restore --settings Portal.UiTests/portal-ui.local.runsettings --filter FullyQualifiedName~FIX_083_chat_base_url_default
```

Result: passed. Links tab `Server` dropdown rendered
`Default (http://localhost:2515)` and preserved DB-backed
`FIX-083 Custom (https://fix083-custom.chatby.link)`.

Artifact:
`Portal.UiTests/TestResults/FIX-083-chat-base-url-default/20260725-185530-FIX_083_chat_base_url_default_RendersConfiguredDefaultAndDatabaseServers`.

## Backend verification

Completed on 2026-07-25 UTC.

Commands:

```powershell
dotnet test Portal.Tests/Portal.Tests.csproj --no-restore --filter "FIX083|ResolveEntryAsync_ConfiguredDefault|VerifyPasswordAsync_ConfiguredDefault"
dotnet test Portal.Tests/Portal.Tests.csproj --no-restore --filter "ChatLinkServerSql_DefinesAdditionalServerTableWithoutHardcodedDefault|ChatLinksSql_DefinesUniqueIdentifierPerServerAndPasswordConstraint|EnvConfigurationTests"
```

Results: passed, 11 tests and 5 tests respectively.

## Build and Database checks

Completed on 2026-07-25 UTC.

Command:

```powershell
dotnet build Portal/Portal.csproj --no-restore -v minimal
```

Result: passed with 0 warnings and 0 errors.

Database source check:

```powershell
rg -n "FK_ChatLinks_ChatLinkServers" Database/dbo/Tables/ChatLinks.sql
```

Result: no matches. Expected Database diff: remove
`FK_ChatLinks_ChatLinkServers` only.

SSDT/MSBuild availability:

```powershell
where.exe MSBuild.exe
```

Result: `MSBuild.exe` was not available on PATH in this execution context, so
full `Database.sqlproj` / `Portal.sln` SSDT validation was not run here.

## Env/security checks

Completed on 2026-07-25 UTC.

Commands:

```powershell
rg -n "Server__ChatBaseUrl" Portal/.env.example ChatWebApp/.env.example Util/.env.portal.example Util/.env.chatwebapp.example
rg -n "sk-|SECRET|PASSWORD|TOKEN|KEY" Portal/.env.example ChatWebApp/.env.example Util/.env.portal.example Util/.env.chatwebapp.example specs/FIX-083-chat-base-url-default docs/Bug-Backlog.md
rg -n "!Util/\.env\.\*\.example" .gitignore
rg -n "UiBrowserLauncher|Chromium\.LaunchAsync" Portal.UiTests/FIX-083-chat-base-url-default.cs
```

Results: tracked env examples contain safe `Server__ChatBaseUrl=<public-chat-base-url>`
placeholders; no secret markers were found in the tracked files checked; the
`Util/.env.*.example` compose examples are explicitly allowed by `.gitignore`;
the UI diagnostic uses `UiBrowserLauncher` and has no direct
`Chromium.LaunchAsync` call.

## Branch/commit

- Branch: `FIX-083-chat-base-url-default`
- Planned commit: `fix(FIX-083): chat-base-url-default`
