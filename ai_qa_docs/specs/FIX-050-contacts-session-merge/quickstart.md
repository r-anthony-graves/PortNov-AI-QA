# Quickstart: FIX-050 Contacts session merge

## Pre-fix evidence

- Date: 2026-06-26
- Backend command: `dotnet test Portal.Tests/Portal.Tests.csproj --no-restore --filter FIX050`
- Backend result: expected fail. `FIX050_Extraction_MergesNamePhoneAndEmailCollectedAcrossOneSession` failed because `emailResult.Status` was `Created` instead of `Updated`.
- UI readiness: `GET http://localhost:64921/Chats` unavailable; `docker compose -f Util/docker-compose.yml up --build -d` failed because Docker daemon pipe `dockerDesktopLinuxEngine` was unavailable; used local Portal fallback.
- UI local run command: `ASPNETCORE_URLS=http://localhost:64921 ASPNETCORE_ENVIRONMENT=Development dotnet run --project Portal/Portal.csproj --no-launch-profile --no-restore`
- UI command: `dotnet test Portal.UiTests/Portal.UiTests.csproj --no-restore --settings Portal.UiTests/portal-ui.local.runsettings --filter FullyQualifiedName~FIX_050_contacts_session_merge`
- UI result: expected fail, 0/2. Header test failed because English `Name` header was not visible; session extraction test failed because Contacts rendered 2 rows instead of 1.
- Diagnostic artifact: owner-provided attachment `C:\Users\ArtemOganesyan\.codex\attachments\7c65baef-a86d-46aa-8bd4-dc3190af803d\pasted-text.txt`

## Implementation checks

- Backend: `dotnet test Portal.Tests/Portal.Tests.csproj --no-build --filter "FIX050|FB057_Contact"` passed 14/14.
- UI: `dotnet test Portal.UiTests/Portal.UiTests.csproj --no-build --settings Portal.UiTests/portal-ui.local.runsettings --filter FullyQualifiedName~FIX_050_contacts_session_merge` passed 2/2.
- Adjacent UI: `dotnet test Portal.UiTests/Portal.UiTests.csproj --no-build --settings Portal.UiTests/portal-ui.local.runsettings --filter FullyQualifiedName~FB057_ContactsSectionUi` passed 3/3.
- Build: `dotnet build Portal/Portal.csproj --no-restore` passed.
- Database: no schema changes planned; do not stage unrelated `Database/Security/*` local changes.
- `.env.example`: not applicable.
- Browser launch scan: direct `Chromium.LaunchAsync` remains only in `Portal.UiTests/UiBrowserLauncher.cs`.
- Diff hygiene: `git diff --check` passed with CRLF warnings only.

## Post-fix evidence

- Date: 2026-06-26
- Command: `dotnet test Portal.UiTests/Portal.UiTests.csproj --no-build --settings Portal.UiTests/portal-ui.local.runsettings --filter FullyQualifiedName~FIX_050_contacts_session_merge`
- Result: passed 2/2. Contacts rendered English headers and one merged contact row with `Tim Ogan`, phone and email after extraction across one session.
- Commit: `fix(FIX-050): contacts session merge`; final hash is reported after commit creation.
