# Quickstart: Standard Secret Management via.env

## 1. Prepare a local `.env`

1. Copy `.env.example` into `.env`.
2. Fill in real values locally without adding `.env` to git.
3. Minimum values for Portal:

```text
ConnectionStrings__DefaultConnection=<local-ms-sql-connection-string>
LiteLlm__ApiKey=<litellm-api-key>
LiteLlm__BaseUrl=https://litellm.corp.ltaresearch.com
LiteLlm__Model=llama3
```

Optionally for integrations:

```text
Serilog__Elasticsearch__Uri=<elasticsearch-uri-if-needed>
Authentication__Google__ClientId=<google-client-id>
Authentication__Google__ClientSecret=<google-client-secret>
```

## 2. Check sample and git ignore

```powershell
git check-ignore .env
git check-ignore .env.local
git status --short -- .env .env.example
```

Waiting:

- `.env` and `.env.local` ignored;
- `.env.example` tracked or ready to be tracked;
- no real secret values in `.env.example`.

## 3. Put together a project

```powershell
dotnet build Portal.sln
```

## 4. Run backend tests

```powershell
dotnet test Portal.Tests/Portal.Tests.csproj --filter Configuration
```

If the filter is specified in tasks/implementation, use the actual filter.
filter from the added tests.

## 5. Portal Smoke Verification

If you need to check the runtime startup:

```powershell
$env:ASPNETCORE_URLS='http://localhost:64921'
$env:ASPNETCORE_ENVIRONMENT='Development'
dotnet run --project Portal/Portal.csproj --no-launch-profile
```

Then in a separate terminal:

```powershell
Invoke-WebRequest http://localhost:64921/Chats -UseBasicParsing
```

UI tests are not required for FB-021 because the UI does not change. If
Startup behavior, you can perform a standard readiness check
`GET http://localhost:64921/Chats`.

## Compose verification

Before compose run, make sure that `.env` contains:

```text
ConnectionStrings__DefaultConnection=<local-ms-sql-connection-string>
LiteLlm__ApiKey=<litellm-api-key>
LiteLlm__BaseUrl=https://litellm.corp.ltaresearch.com
LiteLlm__Model=llama3
```

`Util/docker-compose.yml` does not contain fallback connection string with
password. Compose must throw `ConnectionStrings__DefaultConnection` into
`portal` and `chatwebapp` and `LiteLlm__ApiKey` only in `portal`.

## 6. Check for no tracked secrets

Check at least:

```powershell
Select-String -Path Portal/appsettings*.json,Portal/Program.cs,Portal/Data/ApplicationDbContext.cs,Util/docker-compose.yml -Pattern 'Password=|User ID=dev|User Id=dev|Bearer |banZlgQ|elastic:|LITELLM_API_KEY|PORTAL_DB_CONNECTION'
```

Expectation: There are no real credentials. Placeholders in `.env.example`
They are acceptable if they are not working secrets.

## 7. Database checks

Schema changes for FB-021 are not available.

Check:

- The `Database` project does not contain new/modified schema objects for this feature.
- Portal connects to the existing database only through
  `ConnectionStrings__DefaultConnection`;
- No EF migrations added.

## Implementation verification 2026-05-02

- `dotnet test Portal.Tests/Portal.Tests.csproj --filter Configuration` passed:
  14 tests passed.
- `dotnet test Portal.Tests/Portal.Tests.csproj --no-restore --filter Configuration`
  passed after restore: 14 tests passed.
- `dotnet build Portal/Portal.csproj --no-restore` passed.
- `dotnet build ChatWebApp/ChatWebApp.csproj --no-restore` passed.
- `dotnet build Portal.Tests/Portal.Tests.csproj --no-restore` passed.
- `dotnet build Portal.sln --no-restore` was executed and failed only on
  `Database/Database.sqlproj` because SSDT targets are not available to
  `dotnet` CLI in this environment:
  `Microsoft.Data.Tools.Schema.SqlTasks.targets` missing.
- Secret scan for `Portal/appsettings*.json`, `Portal/Program.cs`,
  `Portal/Data/ApplicationDbContext.cs`,
  `Portal/Services/ChatAi/LiteLlmProviderSettings.cs`, and
  `Util/docker-compose.yml` found no legacy secret patterns.
- `git check-ignore` confirmed `.env` and `.env.local` are ignored; `.env.example`
  is not ignored.
- `docker compose -f Util/docker-compose.yml config` passed with a placeholder
  `ConnectionStrings__DefaultConnection`; Docker warned about inaccessible local
  Docker client config, but compose interpolation and service config succeeded.
