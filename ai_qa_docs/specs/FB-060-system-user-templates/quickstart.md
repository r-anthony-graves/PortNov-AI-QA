# Quickstart: FB-060 System Templates and User Templates for System Prompt

## Prerequisites

- Work on branch `FB-060-system-user-templates`.
- Keep unrelated local `Database/Security/*` changes out of this feature's stage/commit.
- Portal UI tests require Portal at `http://localhost:64921` and local UI runsettings.

## Implementation Checks

1. Verify feature context:

```powershell
Get-Content .specify/feature.json
Get-Content specs/FB-060-system-user-templates/spec.md
```

2. App build after implementation:

```powershell
dotnet build Portal/Portal.csproj --no-restore
```

3. Backend tests:

```powershell
dotnet test Portal.Tests/Portal.Tests.csproj --filter "FB060"
```

4. Database/full solution validation when DB project is included:

```powershell
MSBuild.exe Portal.sln /restore:false
```

Use Visual Studio MSBuild with SSDT. Do not use `dotnet build Portal.sln` as full-solution DB validation.

5. UI readiness:

```powershell
Invoke-WebRequest http://localhost:64921/Chats -UseBasicParsing
```

If Portal is not running and compose is available:

```powershell
docker compose -f Util/docker-compose.yml up --build -d
```

Wait until `/Chats` responds, then run:

```powershell
dotnet test Portal.UiTests/Portal.UiTests.csproj --settings Portal.UiTests/portal-ui.local.runsettings --filter "FullyQualifiedName~FB_060|Feature=FB060"
```

If compose was started only for tests:

```powershell
docker compose -f Util/docker-compose.yml down
```

## Manual Smoke Checks

- Open `/Chats/Create` and `/Chats/Edit/{id}`.
- Confirm the global selector label is `System Templates`.
- Confirm `User Templates` appears below `System Templates`.
- Confirm user-template load/delete actions are disabled until a user template is selected.
- Confirm `Opening message` and `Completion message` are above templates/prompt block.
- Confirm `System Prompt` editor height is 400px.
- Confirm the `User Templates` list is keyboard-focusable.
- Enter a prompt, click `Save`, validate empty name error, then save with a unique name.
- Repeat save with the same name and confirm duplicate-name validation.
- Confirm the new user template appears in the list without leaving the page.
- Confirm system template replacement still requires confirmation: Cancel preserves text and Confirm replaces text.
- Select a user template, click `Load`, cancel confirmation and verify prompt unchanged.
- Repeat load, confirm replacement, and verify editor text changes.
- Edit a loaded user template prompt, click `Save`, cancel overwrite confirmation and verify saved body is unchanged; repeat and confirm overwrite, then reload the template and verify the updated body.
- Delete a selected user template in another context and confirm stale load reports a not-found message and preserves prompt text.
- Select the user template, click `Delete User Template`, cancel confirmation and verify it remains.
- Repeat delete, confirm, verify item disappears and current editor text remains unchanged.
- Load unsafe markdown and confirm preview sanitizes scripts, images, iframes and javascript links.
- Check mobile viewport for no horizontal overflow or overlapping controls.

## Database Verification

- Confirm `dbo.UserPromptTemplates` exists after schema sync.
- Confirm FK to `dbo.AspNetUsers`.
- Confirm active non-deleted owner/name uniqueness.
- Confirm active list query excludes `DeletedUtc IS NOT NULL` and `IsActive = 0`.
- Confirm existing `dbo.SystemPromptTemplates` remains unchanged except UI label usage.
- Confirm `Database.sqlproj` does not include SQL users/logins/role memberships.

## Actual Verification Results

Date: 2026-06-29

- Backend tests: `dotnet test Portal.Tests/Portal.Tests.csproj --filter "FB060|UserPromptTemplate"` passed, 9/9 tests.
- App build: `dotnet build Portal/Portal.csproj --no-restore` passed, 0 warnings, 0 errors.
- UI test project build: `dotnet build Portal.UiTests/Portal.UiTests.csproj --no-restore` passed, 0 warnings, 0 errors.
- Database/full solution validation: `& 'C:\Program Files\Microsoft Visual Studio\18\Enterprise\MSBuild\Current\Bin\MSBuild.exe' Portal.sln /restore:false` passed, 0 warnings, 0 errors; `Database.dacpac` was produced.
- UI readiness: initial `http://localhost:64921/Chats` check refused connection, so compose was started with `docker compose -f Util/docker-compose.yml up --build -d`; `/Chats` then returned 200.
- UI tests: `dotnet test Portal.UiTests/Portal.UiTests.csproj --settings Portal.UiTests/portal-ui.local.runsettings --filter "FullyQualifiedName~FB_060|Feature=FB060"` passed, 2/2 tests.
- UI cleanup: `docker compose -f Util/docker-compose.yml down` completed after the final UI test run.
- Database schema/sync plan: additive `dbo.UserPromptTemplates` table only; no EF migrations; existing `ChatTemplates.SystemPrompt` data is untouched; service/list/detail/delete queries hide inactive and soft-deleted rows.
- Security/project scope: `Database.sqlproj` includes `dbo\Tables\UserPromptTemplates.sql` and does not include `Database/Security/*`, SQL users/logins, server principals or role memberships.
- UI conventions: implementation adapts existing Portal tabs, Bootstrap modal/confirmation dialog, notification stack and markdown editor; no new frontend framework, package manager or pipeline.
- Browser launch contract: FB-060 Playwright tests use `UiBrowserLauncher` and contain no direct `playwright.Chromium.LaunchAsync(...)`.
- Env/config: no new environment variables, integrations, secrets or `.env.example` changes.
- Navigation: shared sidebar/topbar and Chat Template tabs/scripts were not changed.
- Observability/security: service/controller logs include IDs, counts, names and failure categories only; full `SystemPrompt`, system template body and user template `Body` are not logged.
- Smoke coverage: browser-backed FB-060 UI flow covered desktop/mobile layout, disabled no-selection state, keyboard focus on `User Templates`, save validation, duplicate-name validation, system/user replacement Cancel/Confirm, stale load, delete Cancel/Confirm, prompt preservation and markdown sanitization.

## Closeout

- After implementation and passing checks, update only `FB-060` in `docs/Feature-Backlog.md` from `[ ]` to `[x]`.
- Include plan/design docs, production code, tests and backlog closeout in the final feature commit.
