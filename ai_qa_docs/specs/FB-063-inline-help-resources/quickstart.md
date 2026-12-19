# FB-063 inline helps localized resources

## 1. Confirm branch and scope

```powershell
git status --short --branch
```

Expected branch: `FB-063-inline-help-resources`.

Do not update `docs/Feature-Backlog.md` on `[x]` until the implementation and required checks are completed.

## 2. Implement resource-backed inline help

1. Add localization registration to `Portal/Program.cs`.
2. Add marker class `Portal.InlineHelpResources`.
3. Add `Portal/Resources/InlineHelpResources.resx` with five default English help texts.
4. Adapt `_InlineHelpButton.cshtml` to resolve-yl `IStringLocalizer<InlineHelpResources>` and hide missing/empty/fallback resources.
5. Update `_Editor.cshtml` to provide canonical help key definitions:
   - `ChatTemplate.Title`
   - `ChatTemplate.DialogInitiator`
   - `ChatTemplate.SystemPrompt`
   - `ChatTemplate.SystemTemplates`
   - `ChatTemplate.UserTemplates`
6. Save existing CSS/JS popover behavior unless tests show a narrow layout/interaction problem.

## 3. Remove the DB-backed runtime layer

Delete:

- `Portal.Services.InlineHelp` service/interface;
- DI registration for `IInlineHelpCatalogService`;
- `ChatsController` service dependency, hydration calls and empty fallback service;
- `InlineHelpItem`, `InlineHelpCatalogResult` and DB-shaped view model;
- `ApplicationDbContext` `InlineHelpItems` DbSet/configuration;
- `ChatTemplateEditorViewModel` inline help dictionary/load-failed state;
- stale `_ViewImports.cshtml` using if no longer needed.

## 4. Remove Database Artifacts

Delete:

- `Database/dbo/Tables/InlineHelpItems.sql`;
- `Database/Scripts/SeedInlineHelpItems.sql`;
- include in `Database/Database.sqlproj` for both files;
- include `SeedInlineHelpItems.sql` in `Database/dbo/PostDeployment/SeedSettings.sql`.

## 5. Replace tests

Backend tests:

- Remove or replace DB-backed `Portal.Tests/InlineHelp/FB061_*` tests
- Add resource contract coverage for five keys, `<HelpKey>.HelpText`, missing/empty fallback hiding and plain-text behavior where practical.

UI tests:

- add `Portal.UiTests/FB-063-inline-help-resources.cs`;
- remove or retire DB-seeded behavior in `Portal.UiTests/FB-061-inline-help.cs` and `Portal.UiTests/FIX-058-template-inline-help-items.cs`;
- use `UiBrowserLauncher.LaunchAsync`;
- Do not create schema or upsert rows for `dbo.InlineHelpItems`.

## 6. Source scans

After implementation:

```powershell
rg "InlineHelpItems|SeedInlineHelpItems|IInlineHelpCatalogService|InlineHelpCatalogService" Portal Database Portal.Tests Portal.UiTests
```

No DB-backed runtime/test/schema references.

```powershell
rg "playwright\.Chromium\.LaunchAsync" Portal.UiTests
```

Expected: `Portal.UiTests/UiBrowserLauncher.cs` only.

```powershell
rg "AddLocalization|IStringLocalizer|InlineHelpResources|ChatTemplate\.Title\.HelpText" Portal Portal.Tests Portal.UiTests
```

Localization setup/resources/tests are discoverable.

## 7.Build and backend tests

```powershell
dotnet build Portal/Portal.csproj --no-restore
```

After adding focused backend tests:

```powershell
dotnet test Portal.Tests/Portal.Tests.csproj --no-build --filter "FullyQualifiedName~InlineHelp|FullyQualifiedName~FB063"
```

If `--no-build` is inapplicable because the tests have not yet been assembled, run without `--no-build`.

## 8. Database validation

As `Database.sqlproj` changes, validation is performed via Visual Studio MSBuild and SSDT:

```powershell
MSBuild.exe Portal.sln /restore:false
```

`dotnet build Portal.sln` should not be used as full solution/DB validation.

Before schema sync on remote target DB, view destructive diff and confirm that only legacy inline help objects/rows. is removed.

Post-sync SQL:

```sql
SELECT OBJECT_ID(N'dbo.InlineHelpItems', N'U') AS InlineHelpItemsObjectId;
```

Expected: `NULL`.

## 9. UI tests

Check the Portal Readiness:

```powershell
Invoke-WebRequest -UseBasicParsing http://localhost:64921/Chats
```

If Portal is not running and compose is available:

```powershell
docker compose -f Util/docker-compose.yml up --build -d
```

Wait for the response of `/Chats`, then start:

```powershell
dotnet test Portal.UiTests/Portal.UiTests.csproj --settings Portal.UiTests/portal-ui.local.runsettings --filter "FullyQualifiedName~FB063|FullyQualifiedName~InlineHelp"
```

If the compose was raised only for this test run:

```powershell
docker compose -f Util/docker-compose.yml down
```

UI checks should cover:

- Create Template five buttons and popover texts;
- Edit Template five buttons and popover texts;
- No DB seed/setup for inline help
- click/keyboard activation and Escape/outside close;
- No form value mutation from popovers
- desktop/mobile without overlap or horizontal overflow.

## 10. `.env.example` check

No new external services, secrets, connection strings or bootstrap env vars are expected.

```powershell
git diff -- .env.example
```

Expected: no change. If the implementation enters configuration unexpectedly, you need to go back to spec/plan..

## 11. Feature Backlog closeout

After implementation and checks pass, update only item `FB-063` to `docs/Feature-Backlog.md` from `[ ]` to `[x]`.

Before the final commit/report:

```powershell
rg "\[ \] \*\*FB-063" docs/Feature-Backlog.md
```

Expected: no match if feature complete. If any required check is blocked, leave `[ ]`, describe the blocker and do not call feature completed.

## 12. Actual results of implementation 2026-07-08

- Branch verified: `FB-063-inline-help-resources`.
- DB-backed source scan: no matches for `InlineHelpItems|SeedInlineHelpItems|IInlineHelpCatalogService|InlineHelpCatalogService` in `Portal`, `Database`, `Portal.Tests`, `Portal.UiTests`.
- Browser launch scan: `rg "playwright\.Chromium\.LaunchAsync" Portal.UiTests` finds only shared `Portal.UiTests/UiBrowserLauncher.cs` plus the README guidance text; code-only scan with `--glob "*.cs"` finds only `UiBrowserLauncher.cs`.
- `.env.example` check: no diff.
- App build: `dotnet build Portal/Portal.csproj --no-restore` passed.
- Backend tests: `dotnet test Portal.Tests/Portal.Tests.csproj --filter "FullyQualifiedName~InlineHelp|FullyQualifiedName~FB063"` passed, 15/15.
- Full solution/Database validation: Visual Studio MSBuild 18 with SSDT, `MSBuild.exe Portal.sln /restore:false`, passed and generated `Database/bin/Debug/Database.dacpac`.
- UI readiness: Docker compose was unavailable because Docker Desktop daemon was not running; local Portal fallback was started with a workspace-local DataProtection keys path and `/Chats` returned the expected auth redirect. The local process was stopped after UI tests.
- UI tests: `dotnet test Portal.UiTests/Portal.UiTests.csproj --settings Portal.UiTests/portal-ui.local.runsettings --filter "FullyQualifiedName~FB063|FullyQualifiedName~InlineHelp"` passed, 2/2. Test setup archives existing templates for the configured UI account before seeding, matching the accepted cleanup for the active-template limit.
- Database schema sync: before sync local `portal` DB still had `dbo.InlineHelpItems`; `SqlPackage /Action:DeployReport /p:DropObjectsNotInSource=True` showed only drop operations for `dbo.InlineHelpItems` and its constraints, without users/logins/roles. `SqlPackage /Action:Publish` applied the DACPAC to local `portal`; post-sync `OBJECT_ID(N'dbo.InlineHelpItems', N'U')` returned `NULL`.
