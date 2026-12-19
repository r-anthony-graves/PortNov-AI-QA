# Quickstart: FB-057 Contacts

## 1. Preconditions

- Current branch: `FB-057-contacts-section`.
- Active feature pointer: `.specify/feature.json` points to `specs/FB-057-contacts-section`.
- Portal uses standard local settings and MS SQL connection string.
- No new `.env.example` variables are expected for this feature.

## 2. Build

```powershell
dotnet build Portal.sln --no-restore
```

Actual result in the current Codex environment:

- `dotnet build Portal.sln --no-restore` was executed and is blocked by missing local SSDT targets for `Database/Database.sqlproj`:
  `Microsoft.Data.Tools.Schema.SqlTasks.targets` is not installed for dotnet CLI.
- Feature code was verified with project-level builds:
  - `dotnet build Portal.Tests/Portal.Tests.csproj --no-restore` — passed.
  - `dotnet build Portal.UiTests/Portal.UiTests.csproj --no-restore` — passed.

## 3. Backend Tests

Run focused backend coverage:

```powershell
dotnet test Portal.Tests/Portal.Tests.csproj --filter "FB057|Contact"
```

Actual result:

- `dotnet test Portal.Tests/Portal.Tests.csproj --no-build --filter "FB057|Contact"` — passed, 18/18.

Expected coverage:

- Contact extraction gate: no contact for name/address only.
- Email normalization and owner-scoped dedupe.
- Phone E.164 normalization with US default region and display value preservation.
- Free-text address value storage.
- Contact update and merge when phone/email match existing contacts.
- Contact-session linking.
- Chat Sessions `ContactId` filter with owner validation.
- Delete creates `DeletedContacts` audit snapshot and does not delete chat sessions/messages/attachments.
- `DeletedContacts` has no owner-facing query/UI path in controller tests.

## 4. Database Checks

Verify the `Database` project contains and includes:

- `Database/dbo/Tables/Contacts.sql`
- `Database/dbo/Tables/ContactValues.sql`
- `Database/dbo/Tables/ContactSessions.sql`
- `Database/dbo/Tables/DeletedContacts.sql`
- `Database/Database.sqlproj` `<Build Include=...>` entries for each table.

Schema expectations:

- Additive tables only.
- No EF migrations.
- No destructive changes to `ChatSessions`, `ChatMessages`, `ChatSessionAttachments`, `ChatSessionStructuredDataStates`, `ChatSessionDebugLogEntries`.
- Owner-scoped indexes for normalized phone/email.
- `DeletedContacts` stores internal audit snapshot and has no restore/export UI contract.

After schema compare/sync to the selected remote target database:

1. Confirm new tables exist.
2. Confirm indexes/foreign keys/check constraints exist.
3. Create a contact from a test chat turn.
4. Delete the contact.
5. Confirm `DeletedContacts` snapshot exists.
6. Confirm original chat session and messages still exist.

Actual local UI-test database check:

- `portal` database initially did not contain `Contacts`, `ContactValues`, `ContactSessions`, `DeletedContacts`.
- Applied additive FB-057 table scripts to local `portal` test database with `sqlcmd`.
- Verified 4 tables and 11 primary/index objects exist.
- No destructive changes were applied to existing sessions/messages/attachments tables.

## 5. UI Readiness

Check Portal readiness:

```powershell
try {
    $response = Invoke-WebRequest -Uri "http://localhost:64921/Chats" -UseBasicParsing -TimeoutSec 5
    $response.StatusCode
} catch {
    Write-Output "Portal not ready"
}
```

If Portal is not running, start the compose stack:

```powershell
docker compose -f Util/docker-compose.yml up --build -d
```

Wait until `/Chats` responds before running UI tests.

Actual result:

- Initial `/Chats` readiness check failed because Portal was not running.
- Docker compose fallback failed because Docker Desktop daemon was unavailable.
- Portal was started temporarily with:
  `ASPNETCORE_URLS=http://localhost:64921 ASPNETCORE_ENVIRONMENT=Development dotnet run --project Portal/Portal.csproj --no-launch-profile`.
- The temporary Portal process was stopped after UI tests.

## 6. UI Tests

```powershell
dotnet test Portal.UiTests/Portal.UiTests.csproj --settings Portal.UiTests/portal-ui.local.runsettings --filter FB057
```

Actual result:

- Sandbox run could not launch Playwright driver; rerun with elevated browser/process access.
- `dotnet test Portal.UiTests/Portal.UiTests.csproj --no-build --settings Portal.UiTests/portal-ui.local.runsettings --filter FB057` — passed, 3/3.

Expected UI coverage:

- Sidebar contains `Contacts` immediately after `Chat Templates`.
- `Contacts` empty state has no demo data.
- Contacts table shows "Name", "Contacts (all found)", "Update", `Sessions`, `Delete`.
- `Sessions` button redirects to `Chat Sessions` with active contact filter.
- Contact filter does not reveal foreign owner sessions.
- Delete cancel leaves contact and does not create `DeletedContacts`.
- Delete confirm removes active contact, shows notification and preserves sessions.
- No owner-facing `DeletedContacts` UI/search/restore/export is visible.
- Desktop and mobile layout have no horizontal overflow or incoherent overlap.

If compose was started only for tests:

```powershell
docker compose -f Util/docker-compose.yml down
```

## 7. Manual UI Checks

- Confirm page uses `_Layout`, `_Navigation`, `_TopNavbar`, `ibox`, `table-responsive`, Bootstrap buttons and Font Awesome icons.
- Confirm Delete uses shared confirmation dialog, not native browser `confirm`.
- Confirm notifications use the shared notification stack.
- Confirm table text wraps acceptably on mobile.

## 8. `.env.example`

No new external service, secret, connection or bootstrap variable is added. Verify `.env.example` is unchanged unless implementation discovers an existing documented variable mismatch.

Actual result:

- `.env.example` unchanged for FB-057.

## 9. Backlog Closeout

Only after implementation and all applicable checks pass:

1. Update exactly `FB-057` in `docs/Feature-Backlog.md` from `[ ]` to `[x]`.
2. Verify no open `FB-057` item remains.
3. Include backlog closeout in final commit.

If blocked, leave `FB-057` open and record the blocker in the final report.
