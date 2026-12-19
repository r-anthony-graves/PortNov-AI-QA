# Quickstart: FB-009 Chat investments

## Prerequisites

- Branch: `FB-009-chat-attachments`.
- Active feature directory: `specs/FB-009-chat-attachments`.
- Local MS SQL connection configured as in existing Portal/ChatWebApp setup.
- Private attachment storage root configured for runtime.

## Implementation Checklist

1. Add `CHAT_ATTACHMENTS_STORAGE_ROOT` to `.env.example` with a safe non-secret placeholder and comment.
2. Add `Database/dbo/Tables/ChatSessionAttachments.sql`.
3. Add the SQL file to `Database/Database.sqlproj`.
4. Add EF model, `DbSet`, relationships and indexes in `ApplicationDbContext`.
5. Add attachment validation/storage service and safe result contracts.
6. Add ChatWebApp upload handler and composer icon button UI.
7. Add Portal owner-only temporary session attachments list and download action.
8. Add Serilog events for accepted/rejected/storage/forbidden paths without file content.
9. Add backend tests in `Portal.Tests`.
10. Add Playwright tests in `Portal.UiTests/FB-009-chat-attachments.cs`.

## Build

```powershell
dotnet build Portal.sln
```

## Backend Tests

```powershell
dotnet test Portal.Tests/Portal.Tests.csproj --filter "Attachments|Quotas|Chat"
```

Verified during implementation on 2026-05-05: passed 180 tests under this filter.

## UI Test Readiness

Check Portal:

```powershell
Invoke-WebRequest -Uri http://localhost:64921/Chats -UseBasicParsing
```

If Portal is not available and Docker/compose is available:

```powershell
docker compose -f Util/docker-compose.yml up --build -d
```

Wait until `/Chats` responds, then run:

```powershell
dotnet test Portal.UiTests/Portal.UiTests.csproj --settings Portal.UiTests/portal-ui.local.runsettings --filter "FB_009|FB-009|Attachments"
```

Implementation note from 2026-05-05: the feature-specific UI test file compiles and is discoverable, but the current tests are marked `Skip` until a seeded live FB-009 attachment scenario is available for Portal and ChatWebApp.

If compose was started only for this test run:

```powershell
docker compose -f Util/docker-compose.yml down
```

If Docker/compose is unavailable but local `dotnet run` is acceptable:

```powershell
$env:ASPNETCORE_URLS='http://localhost:64921'
$env:ASPNETCORE_ENVIRONMENT='Development'
dotnet run --project Portal/Portal.csproj --no-launch-profile
```

Stop the process after UI tests.

## Database Checks

- Build/validate Database project in Visual Studio/SSDT or agreed equivalent.
- `dotnet build Portal.sln` is not sufficient for `Database.sqlproj` on machines without SSDT targets; use Visual Studio/MSBuild with SSDT for the Database project.
- Run schema compare against development/test MS SQL target.
- Confirm schema diff only adds `dbo.ChatSessionAttachments` and expected indexes/constraints.
- Confirm no destructive changes to existing `ChatSessions`, `ChatMessages`, tariff or Identity tables.
- After sync, verify:
  - FK to `ChatSessions` exists.
  - orphan attachment metadata is rejected.
  - owner session with zero attachments returns empty list.
  - metadata insert for a valid test session succeeds.

## Manual Smoke

1. Use Free/Basic/Gold owner with an active chat link; attachments should be enabled on every current plan.
2. Open ChatWebApp link as client.
3. Click upload icon next to message input.
4. Select allowed file: PDF/JPEG/PNG/DOC/DOCX/HEIC.
5. Confirm success message and no layout overlap on mobile width.
6. Open Portal temporary session attachments list as owner.
7. Confirm file metadata appears and download/open works.
8. Log in as another user and confirm list/download is forbidden or hidden.
9. Try unsupported file, over-size file and an explicit disabled `Attachments` capability/config override; confirm safe errors.
