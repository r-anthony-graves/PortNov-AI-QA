# Quickstart: FIX-002 Correct the removal of the chat link

## Prerequisites

- Current branch: `FIX-002-fix-chat-link-delete`.
- Local configuration/database access as already used for Portal tests.
- For UI tests, Portal must be available at `http://localhost:64921`.

## Implementation Checks

1. Update `Database/dbo/Tables/ChatLinks.sql` with `DeletedUtc` or equivalent soft-delete state.
2. Update `Portal.Models.ChatLinks.ChatLink` and `ApplicationDbContext` mapping if needed.
3. Update `ChatLinkService`:
   - hide deleted links in `BuildLinksTabAsync`;
   - reject update/activate/deactivate/regenerate on deleted links;
   - soft-delete used links;
   - keep identifier uniqueness across deleted links.
4. Update `LinkResolutionService` so deleted links cannot resolve to ready/password-required.
5. Add/update backend tests for used link deletion, history preservation, repeated delete, not-owned delete, resolver unavailable status and identifier reservation.
6. Add/update UI test for deleting a used link through confirmation dialog.

## Build and Backend Tests

```powershell
dotnet build Portal.sln
dotnet test Portal.Tests/Portal.Tests.csproj --filter "FullyQualifiedName~ChatLink"
```

## UI Test Flow

Check readiness:

```powershell
Invoke-WebRequest -Uri http://localhost:64921/Chats -UseBasicParsing
```

If Portal is not running and Docker/compose is available:

```powershell
docker compose -f Util/docker-compose.yml up --build -d
```

Wait for `/Chats`, then run:

```powershell
$env:ConnectionStrings__DefaultConnection='<local Portal test database connection string>'
dotnet test Portal.UiTests/Portal.UiTests.csproj --settings Portal.UiTests/portal-ui.local.runsettings --filter "FullyQualifiedName~FIX_002"
```

The UI diagnostic seeds data through EF Core before navigating the browser, so the test process needs the same local database connection as Portal. Do not commit the real value; use a local environment variable, user secrets or an ignored compose `.env` file.

If compose was started only for tests:

```powershell
docker compose -f Util/docker-compose.yml down
```

If Docker/compose is unavailable, start Portal locally if allowed:

```powershell
$env:ASPNETCORE_URLS='http://localhost:64921'
$env:ASPNETCORE_ENVIRONMENT='Development'
dotnet run --project Portal/Portal.csproj --no-launch-profile
```

Then rerun the UI test command and stop the Portal process after the test.

## Database Verification

- Confirm schema diff only adds the planned soft-delete/archive state to `dbo.ChatLinks`.
- Confirm `FK_ChatSessions_ChatLinks` remains non-cascade and valid.
- Confirm existing unique index/reservation for `(ChatLinkServerId, IdentifierNormalized)` still includes deleted rows.
- After schema sync, create a link, create a session for it, delete the link and verify no FK conflict occurs.
- Verify old public URL is unavailable and identifier cannot be reused.
- Local UI diagnostics include a guard that adds `DeletedUtc` to the local test database if the column is missing, only to allow pre-sync regression testing. Production/remote schema changes still go through the `Database` project and schema compare/sync.

## `.env.example`

No new environment variables, integrations or secrets are introduced by FIX-002.
