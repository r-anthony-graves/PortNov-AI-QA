# Quickstart: FIX-058 Template inline help items

## Scope

Add DB-backed inline help buttons, using the existing FB-061 style, for:

- `Dialog initiator`
- `System Prompt`
- `System Templates`
- `User Templates`

Existing `Title` help must remain unchanged.

## Commands

### Pre-fix UI trace

Readiness:

```powershell
Invoke-WebRequest -Uri http://localhost:64921/Chats -UseBasicParsing -TimeoutSec 5
```

Test:

```powershell
dotnet test Portal.UiTests/Portal.UiTests.csproj --settings Portal.UiTests/portal-ui.local.runsettings --filter FullyQualifiedName~FIX_058_template_inline_help_items
```

Result 2026-07-06: failed as expected after elevated rerun. The first sandboxed run was blocked by `NuGet.Config` access, then the elevated command compiled and executed 1 UI test. Failure:
`ChatTemplate.DialogInitiator inline help button was not visible` after waiting for `[data-inline-help-key='ChatTemplate.DialogInitiator']`. This confirms active DB rows can be seeded but the Template tab still renders only the existing `ChatTemplate.Title` inline help.

### Backend tests

```powershell
dotnet test Portal.Tests/Portal.Tests.csproj --filter "FB061|FIX058|InlineHelp"
```

Result 2026-07-06: passed. `Portal.Tests.dll`: failed 0, passed 8, skipped 0. Existing nullable warnings were emitted during build of test dependencies.

### App build

```powershell
dotnet build Portal/Portal.csproj --no-restore
```

Result 2026-07-06: passed. `Portal/Portal.csproj --no-restore`: 0 warnings, 0 errors.

### Post-fix UI trace

```powershell
dotnet test Portal.UiTests/Portal.UiTests.csproj --settings Portal.UiTests/portal-ui.local.runsettings --filter FullyQualifiedName~FIX_058_template_inline_help_items
```

Result 2026-07-06: passed after rebuilding compose stack. `Portal.UiTests.dll`: failed 0, passed 1, skipped 0. The test verified all four priority help buttons, exact DB-backed popover texts, existing `Title` help presence, desktop no-overflow and mobile button visibility/no-overflow.

## Database Check

No schema change is expected. Seed rows should include exactly these active help keys for `Chats.Template`:

```sql
SELECT HelpKey, PageKey, SectionKey, ElementKey, ElementLabel, HelpText, Placement, IsActive, DisplayOrder
FROM dbo.InlineHelpItems
WHERE PageKey = N'Chats.Template'
ORDER BY DisplayOrder, HelpKey;
```

Expected keys:

- `ChatTemplate.Title`
- `ChatTemplate.DialogInitiator`
- `ChatTemplate.SystemPrompt`
- `ChatTemplate.SystemTemplates`
- `ChatTemplate.UserTemplates`

Result 2026-07-06: `MSBuild.exe Database/Database.sqlproj /restore:false` passed via Visual Studio MSBuild 18.7.8 with SSDT: 0 warnings, 0 errors. `rg` found pre-existing SQL security files under `Database/Security`, but `Database.sqlproj` search did not include those files and FIX-058 did not modify them.

## Hygiene Checks

- Direct Playwright launch scan 2026-07-06: `Chromium.LaunchAsync` appears only in `Portal.UiTests/UiBrowserLauncher.cs` and `Portal.UiTests/README.md`.
- Razor/JS hardcoded text scan 2026-07-06: no FIX-058 help text in `Portal/Views` or `Portal/wwwroot/js`.
- `.env.example`: not changed; no new connection/integration.
- Existing `Portal/wwwroot/css/style.css` dirty `FIX-057` height tweak remains unstaged and outside FIX-058.

## Notes

- `Portal/wwwroot/css/style.css` had a pre-existing uncommitted `FIX-057` height tweak when `FIX-058` started. FIX-058 must not stage that unrelated change.
- UI tests must use `Portal.UiTests/UiBrowserLauncher.cs`.
