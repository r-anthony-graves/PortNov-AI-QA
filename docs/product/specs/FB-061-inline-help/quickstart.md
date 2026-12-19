# Quickstart: FB-061 Inline help tips for Portal elements

> **DEPRECATED/superseded**: This quickstart is left only as historical trace FB-061.
> The DB-backed steps below do not apply for new work. Current approach: `specs/inline-help.md`.

## 1. Preconditions

- Work on branch `FB-061-inline-help`.
- Read `specs/FB-061-inline-help/spec.md`, `plan.md`, `data-model.md` and contracts before implementation.
- Keep existing unrelated dirty changes intact.

## 2. Implement Database Schema and Seed

1. Add `Database/dbo/Tables/InlineHelpItems.sql`.
2. Include the table in `Database/Database.sqlproj`.
3. Add `Database/Scripts/SeedInlineHelpItems.sql`.
4. Include the seed from `Database/dbo/PostDeployment/SeedSettings.sql`.
5. Seed `ChatTemplate.Title` with exact text:

```text
This title will be shown to the client at the top of chat window.
```

Do not add SQL Server users, logins, server principals or role memberships to the Database project.

## 3. Implement Portal Runtime

1. Add `InlineHelpItem` model and EF configuration in `ApplicationDbContext`.
2. Add `IInlineHelpCatalogService`/`InlineHelpCatalogService`.
3. Register the service in Portal DI.
4. Extend `ChatTemplateEditorViewModel` with inline help data.
5. Hydrate help items in `ChatsController` create/edit page model setup.
6. Add shared Razor partial/helper for the help button.
7. Update `Portal/Views/Chats/_Editor.cshtml` to render help next to `Title`.
8. Add CSS for `.inline-help-button` at 70% of `.btn-circle` dimensions.
9. Initialize Bootstrap popover behavior in existing Portal JS without adding a new frontend pipeline.

## 4. Add Tests

- Backend tests in `Portal.Tests`, using `FB061` naming/filter.
- UI tests in `Portal.UiTests/FB-061-inline-help.cs`.
- All Playwright tests must use `Portal.UiTests/UiBrowserLauncher.cs`.
- Do not add direct `playwright.Chromium.LaunchAsync(...)` calls in the feature test.

## 5. Local Verification

App-only build:

```powershell
dotnet build Portal/Portal.csproj --no-restore
```

Backend tests:

```powershell
dotnet test Portal.Tests/Portal.Tests.csproj --filter "FullyQualifiedName~FB061|Category=FB061"
```

Database/full-solution validation when DB project is included:

```powershell
MSBuild.exe Portal.sln /restore:false
```

Use Visual Studio MSBuild with SSDT for the command above. `dotnet build Portal.sln` is not a valid full-solution check for this repo because of `Database.sqlproj`.

## 6. UI Test Flow

Check Portal readiness:

```powershell
Invoke-WebRequest -UseBasicParsing http://localhost:64921/Chats
```

If Portal is not running, start Portal and ChatWebApp:

```powershell
docker compose -f Util/docker-compose.yml up --build -d
```

Wait until `/Chats` responds, then run:

```powershell
dotnet test Portal.UiTests/Portal.UiTests.csproj --settings Portal.UiTests/portal-ui.local.runsettings --filter "FullyQualifiedName~FB061|Feature=FB061"
```

If compose was started only for this test run, stop it:

```powershell
docker compose -f Util/docker-compose.yml down
```

If Docker/compose is unavailable but local run is acceptable:

```powershell
$env:ASPNETCORE_URLS="http://localhost:64921"
$env:ASPNETCORE_ENVIRONMENT="Development"
dotnet run --project Portal/Portal.csproj --no-launch-profile
```

Stop the temporary Portal process after UI tests.

## 7. Manual Smoke Checks

- `/Chats/Create`: `Title` shows a small primary circular question button.
- `/Chats/Edit/{id}`: same button appears for existing template edit.
- Clicking the button opens an info-styled top popover.
- Popover text exactly matches the seeded DB text.
- HTML-like content in DB displays as literal text in a test/dev scenario.
- Opening/closing popover does not modify `Title`, selected tabs, validation messages or unsaved values.
- Desktop and mobile viewports have no overlap, clipped text or horizontal overflow.
- Inactive/missing `ChatTemplate.Title` item hides the button and leaves the form usable.

## 8. Schema Sync Checks

- Review schema compare/sync plan for additive `dbo.InlineHelpItems` table, indexes and constraints.
- Verify no existing chat template/session data is modified.
- Verify seed row exists after sync:

```sql
SELECT HelpKey, PageKey, SectionKey, ElementKey, HelpText, IsActive
FROM dbo.InlineHelpItems
WHERE HelpKey = N'ChatTemplate.Title';
```

## 9. Backlog Closeout

After successful implementation and verification, update only the `FB-061` row in `docs/Feature-Backlog.md` from `[ ]` to `[x]` before the final commit. If any blocker remains, keep the row open and document the blocker in the final report.

## 10. Verification Results

Completed on 2026-07-04:

- `dotnet build Portal/Portal.csproj --no-restore` - passed, 0 warnings, 0 errors.
- `dotnet test Portal.Tests/Portal.Tests.csproj --filter "FullyQualifiedName~FB061|Category=FB061"` - passed, 7/7 FB061 tests. Existing nullable warnings from unrelated test files remain.
- `C:\Program Files\Microsoft Visual Studio\18\Enterprise\MSBuild\Current\Bin\MSBuild.exe Portal.sln /restore:false` - passed, 0 warnings, 0 errors; `Database.dacpac` built.
- `Invoke-WebRequest -UseBasicParsing http://localhost:64921/Chats` - returned HTTP 200 after starting compose.
- `docker compose -f Util/docker-compose.yml up --build -d` - started Portal and ChatWebApp for UI tests.
- `dotnet test Portal.UiTests/Portal.UiTests.csproj --settings Portal.UiTests/portal-ui.local.runsettings --filter "FullyQualifiedName~FB061|Feature=FB061"` - passed, 2/2 FB061 UI tests.
- `docker compose -f Util/docker-compose.yml down` - stopped and removed the compose stack started for tests.

Additional checks:

- Feature UI tests use `Portal.UiTests/UiBrowserLauncher.cs`; direct `playwright.Chromium.LaunchAsync(...)` calls remain only in the shared launcher.
- Requested help text is not hardcoded in Razor/JS production files; it appears in the DB seed and tests.
- Inline help schema is additive: `dbo.InlineHelpItems`, indexes, constraints and MERGE seed. No SQL Server users, logins, server principals or role memberships were added.
- UI coverage includes create/edit pages, desktop/mobile layout, primary circular question button sizing, click/Enter/Space activation, repeated click/outside/Escape dismissal, inactive item hiding, and literal rendering of HTML-like help text.
