# Quickstart: Realtime investments in Portal Sessions

## Scope Check

- Active branch: `FB-026-realtime-attachments`.
- Feature directory: `specs/FB-026-realtime-attachments`.
- Implement only realtime append on session detail/operator page.
- Do not add realtime attachment count update to the general `Sessions` list.
- Do not add Database schema changes unless implementation proves the existing attachment schema is insufficient and owner approves a spec update.

## Local Build

```powershell
dotnet build Portal.sln
```

If `Database.sqlproj` or SSDT tooling blocks full solution build in the current environment, record the exact failure and build relevant .NET projects:

```powershell
dotnet build Portal/Portal.csproj
dotnet build ChatWebApp/ChatWebApp.csproj
dotnet build Portal.Tests/Portal.Tests.csproj
dotnet build Portal.UiTests/Portal.UiTests.csproj
```

Observed local caveat during implementation: `dotnet build Portal.sln` can fail under dotnet CLI when SSDT targets for `Database.sqlproj` are unavailable (`Microsoft.Data.Tools.Schema.SqlTasks.targets`). In that case the four .NET project builds above are the expected fallback and should pass before completion.

## Backend Tests

Planned filter:

```powershell
dotnet test Portal.Tests/Portal.Tests.csproj --filter FB026
```

Implemented test class:

- `Portal.Tests/ChatSessions/ChatSessionRealtimeAttachmentTests.cs`
- `Portal.Tests/Attachments/ChatSessionAttachmentAuthorizationTests.cs` for owner-only download regression

Coverage expectations:

- `ClientAttachmentUploaded` accepted when session and attachment exist and attachment belongs to owner.
- Event rejected when shared validation/service processing sees missing `AttachmentId`, missing session, missing attachment, non-available attachment, or owner-scope mismatch.
- Duplicate event processing is safe and does not require extra persistence.
- DTO excludes storage object key, private path, session token hash, shared secret and raw content.

## UI Tests

Before running Playwright tests, check Portal readiness:

```powershell
try { (Invoke-WebRequest -Uri http://localhost:64921/Chats -UseBasicParsing -TimeoutSec 10).StatusCode } catch { $_.Exception.Message }
```

If Portal is not running, use compose:

```powershell
docker compose -f Util/docker-compose.yml up --build -d
```

Wait until `http://localhost:64921/Chats` returns HTTP response, then run:

```powershell
dotnet test Portal.UiTests/Portal.UiTests.csproj --settings Portal.UiTests/portal-ui.local.runsettings --filter FB026
```

If compose was started only for this test run:

```powershell
docker compose -f Util/docker-compose.yml down
```

All feature-specific tests must be in `Portal.UiTests/FB-026-realtime-attachments.cs` and launch the browser through `Portal.UiTests/UiBrowserLauncher.cs`.

UI coverage expectations:

- Operator/detail page receives `attachmentAppended` and appends an attachment without reload.
- Empty state is removed when the first realtime attachment arrives.
- Duplicate `attachmentId` does not create duplicate DOM item.
- Another user/session does not receive or display the attachment.
- General `Sessions` list does not get new FB-026 realtime attachment count behavior.
- Mobile viewport around 390px has no overlap or horizontal scroll in attachment block/operator panels.

## Configuration Check

No new `.env.example` variables are expected. Verify existing placeholders remain sufficient:

- `Portal/.env.example`: `PortalRealtime__SharedSecret`
- `ChatWebApp/.env.example`: `PortalRealtime__BaseUrl`, `PortalRealtime__SharedSecret`
- Existing attachment storage placeholders from FB-009

If implementation adds any new bootstrap config, update the relevant `.env.example` with safe placeholders and no real secrets.

## Database Check

No schema sync is expected.

Verify before completion:

- No EF migrations added.
- No unexpected `Database` project diff.
- `Database/dbo/Tables/ChatSessionAttachments.sql` still contains the fields needed by the DTO.
- Existing owner-only download behavior still works for realtime-appended attachment links.
