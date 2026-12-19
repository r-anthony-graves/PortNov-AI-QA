# Quickstart: Public ICS link for Calendars

## 1. Check the configuration.

Make sure examples contain a non-secret public base URL:

```powershell
rg -n "Server__BaseUrl" Portal/.env.example Util/.env.portal.example
```

Expected:
- `Portal/.env.example` contains `Server__BaseUrl=<portal-public-base-url>`.
- `Util/.env.portal.example` contains `Server__BaseUrl=<portal-public-base-url>`.
- No real secret/token is committed.

## 2. Collect a solution

```powershell
dotnet build Portal.sln --no-restore
```

## 3. Run backend tests

```powershell
dotnet test Portal.Tests/Portal.Tests.csproj --filter "FB058|CalendarPublicLink|Ics"
```

Coverage target:
- slug validation and normalization;
- owner-scoped active uniqueness;
- same slug allowed for different owners;
- 30/60/90 sharing period validation;
- `IncludeNotesInIcs` default false and DESCRIPTION behavior;
- token generation/regeneration/disable;
- no plaintext token persistence;
- missing/invalid `Server__BaseUrl`;
- anonymous feed authorization and generic rejection;
- period filtering and owner/calendar scoping;
- `text/calendar` output, CRLF endings, ICS escaping and RFC5545 line folding for Outlook/Mac Calendar compatibility.

## 4. Check Portal Readiness for UI Tests

```powershell
Invoke-WebRequest -Uri http://localhost:64921/Chats -UseBasicParsing
```

If Portal is not running and Docker/compose is available:

```powershell
docker compose -f Util/docker-compose.yml up --build -d
```

Wait for an HTTP response from `/Chats`, then proceed to UI tests. If the compose has been raised for tests only, after checking, stop it:

```powershell
docker compose -f Util/docker-compose.yml down
```

If Docker is unavailable, but local launch is acceptable:

```powershell
$env:ASPNETCORE_URLS="http://localhost:64921"
$env:ASPNETCORE_ENVIRONMENT="Development"
dotnet run --project Portal/Portal.csproj --no-launch-profile
```

## 5. Run UI tests

```powershell
dotnet test Portal.UiTests/Portal.UiTests.csproj --settings Portal.UiTests/portal-ui.local.runsettings --filter FB058
```

UI tests shall:
- use `Portal.UiTests/UiBrowserLauncher.cs`;
- Do not call `playwright.Chromium.LaunchAsync(...)` directly;
- Check `Public Link` block in `Calendars -> Calendar -> Settings`
- Check for invalid slug validation.
- Check select `30/60/90`;
- `Include notes in ICS` default off and persistence
- Check generate/regenerate one-time copyable URL and masked state after reload.
- Check shared confirmation dialogs for regenerate/disable
- Check the notification stack;
- Check desktop and mobile no horizontal overflow.

## 5A. Check the compatibility of ICS clients

After successfully generating a public URL, perform a smoke check:

- add a URL as internet/subscribed calendar to Microsoft Outlook if Outlook is available in the environment
- Add a URL as a subscribed calendar to Apple Calendar/Mac Calendar if macOS client is available.
- If these clients are not available, record blocker/limitation in this file and rely on backend parser-level checks for CRLF, escaping, RFC5545 line folding and `text/calendar` response.

## 6. Database project/schema workflow

Expected Database changes:
- new `Database/dbo/Tables/CalendarPublicLinks.sql`;
- `Database.sqlproj` includes the new table file;
- schema diff is additive only;
- no EF migrations are added.

Schema compare/sync checklist:
- `dbo.CalendarPublicLinks` table exists with FK to `Calendars` and `AspNetUsers`;
- constraints allow only sharing periods `30`, `60`, `90`;
- active owner/name uniqueness exists;
- token lookup index exists;
- existing calendar/event tables are not destructively changed.

Post-sync smoke:
- existing calendar can have no public link;
- owner can create one active publication;
- regeneration invalidates old token without modifying events;
- disabled publication stops anonymous ICS access.

## 7. Manual smoke scenario

1. Open `Calendars -> Calendar -> Settings`.
2. In `Public Link`, enter `my-service-calendar`.
3. Select `30 days`.
4. Leave `Include notes in ICS` off.
5. Generate token and copy the URL.
6. Request the URL anonymously and verify `text/calendar`.
7. Add or import the URL in Microsoft Outlook and Apple Calendar/Mac Calendar if available; verify appointments appear with expected summary/time and no write-back actions.
8. Reload Settings and verify full URL is masked/not copyable.
9. Regenerate token, verify old URL returns generic 404 and new URL works.
10. Disable public link and verify new URL also returns generic 404.

## 8. Backlog closeout

After implementation and successful verification:

```powershell
rg -n "FB-058" docs/Feature-Backlog.md
```

Update only `FB-058` from `[ ]` to `[x]` before final commit. If any blocker remains, leave `[ ]` and document blocker/residual risk in the final report.

## 9. Verification Results

Executed on 2026-06-26:

- `dotnet test Portal.Tests/Portal.Tests.csproj --filter "Feature=FB058" --no-restore` passed: 6/6.
- `dotnet test Portal.Tests/Portal.Tests.csproj --filter "FB058|CalendarPublicLink|Ics"` was executed, but the broad `Ics` substring also selected unrelated `FIX038_GenericCalendarServiceParserTests` through the word `Generic`; that unrelated test failed with an availability assertion. FB-058-specific backend tests passed with the `Feature=FB058` filter.
- `dotnet build Portal/Portal.csproj --no-restore` passed.
- `dotnet build Portal.UiTests/Portal.UiTests.csproj --no-restore` passed.
- `dotnet build Portal.sln --no-restore` under dotnet CLI was blocked by missing SSDT targets for `Database.sqlproj`; full solution validation requires Visual Studio MSBuild with SSDT.
- Visual Studio MSBuild with SSDT passed for `Portal.sln` after excluding environment-specific `Database/Security/*.sql` user scripts from `Database.sqlproj`; those scripts are no longer part of DACPAC/schema sync.
- Docker compose was unavailable because Docker Desktop daemon was not running. Portal was started locally with `DataProtection__KeysPath` under workspace and `Server__BaseUrl=http://localhost:64921`.
- Local dev DB was synced with the additive `Database/dbo/Tables/CalendarPublicLinks.sql` script before UI verification.
- `dotnet test Portal.UiTests/Portal.UiTests.csproj --settings Portal.UiTests/portal-ui.local.runsettings --filter FB058 --no-restore` passed: 1/1.
- Microsoft Outlook and Apple Calendar/Mac Calendar clients were not available in this environment. Compatibility is covered by backend assertions for `text/calendar`, CRLF, RFC5545 escaping/folding, UTC dates, and by UI/API smoke of the anonymous ICS endpoint.
