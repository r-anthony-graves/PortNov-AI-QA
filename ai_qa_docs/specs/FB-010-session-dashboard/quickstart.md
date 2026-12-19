# Quickstart: Dashboard sessions

> **UPDATED BY FB-028 (2026-05-13)**: Portal Sessions collected fields now use simple `ChatSessionStructuredDataState`; historical `ChatSessionFieldValues` references are obsolete and must not be used for new dashboard work.
## 1. Build

```powershell
dotnet build Portal.sln
```

## 2. Backend Tests

```powershell
dotnet test Portal.Tests/Portal.Tests.csproj --filter FB010
```

Planned coverage:

- owner-only list query
- UI-status/template/date filters
- default ordering by last activity
- detail owner isolation
- transcript chronological ordering
- collected field and attachment view model mapping

## 3. UI Test Readiness

Check Portal:

```powershell
Invoke-WebRequest -UseBasicParsing http://localhost:64921/Chats
```

If Portal is not running and Docker/compose is available:

```powershell
docker compose -f Util/docker-compose.yml up --build -d
```

Wait until `/Chats` responds, then run:

```powershell
dotnet test Portal.UiTests/Portal.UiTests.csproj --settings Portal.UiTests/portal-ui.local.runsettings --filter FB010
```

If compose was started only for this test run:

```powershell
docker compose -f Util/docker-compose.yml down
```

## 4. UI Verification Checklist

- `Sessions` sidebar item is visible to authenticated Portal users.
- `/ChatSessions` list is usable on desktop and mobile.
- Basic UI-status/template/date filters do not crowd the table.
- Session rows use anonymous `Session #<short-id>` labels and do not expose client names.
- Empty and filtered-empty states are clear and calm.
- Detail page transcript wraps long messages.
- Collected fields and attachment references do not overlap transcript content.
- No direct `playwright.Chromium.LaunchAsync(...)` appears in feature-specific UI tests.

## 5. Configuration

No `.env.example` changes are expected. FB-010 adds no external integration, secret or bootstrap runtime setting.

## 6. Database

No schema diff is expected. Confirm:

- no EF migration files were added
- `Database` project remains unchanged unless a missing index/field is discovered and explicitly replanned
- existing tables used by the feature are present: `ChatSessions`, `ChatMessages`, `ChatSessionStructuredDataStates`, `ChatSessionAttachments`, `ChatSessionSummaries`; after FB-028 `ChatSessionFieldValues` is removed
