# Quickstart: Chat link management

## Preconditions

- Current branch: `FB-006-chat-links`.
- Active feature directory: `specs/FB-006-chat-links`.
- Database schema changes are made only through `Database` project.
- EF migrations remain absent.

## Build Checks

```powershell
dotnet build Portal/Portal.csproj --no-restore
dotnet build ChatWebApp/ChatWebApp.csproj --no-restore
dotnet test Portal.Tests/Portal.Tests.csproj --no-restore
```

Actual verification on 2026-04-30:

- `dotnet build Portal/Portal.csproj --no-restore`: passed outside sandbox after sandbox blocked generated `obj` cache writes; existing nullable warnings remain.
- `dotnet build ChatWebApp/ChatWebApp.csproj --no-restore`: passed.
- `dotnet test Portal.Tests/Portal.Tests.csproj --no-restore`: passed, 119 tests.

Actual verification update on 2026-05-01:

- `dotnet test Portal.Tests/Portal.Tests.csproj --no-restore -p:UseSharedCompilation=false -p:OutDir=..\.verify-build\Portal.Tests\`: passed, 123 tests; existing nullable warnings remain.

Full solution build may require SSDT tooling:

```powershell
dotnet build Portal.sln --no-restore
```

If `Database.sqlproj` fails due to missing SSDT targets in local CLI, record the blocker and verify SQL files/schema diff through Visual Studio/SSDT.

Actual solution build result on 2026-04-30: `Portal`, `ChatWebApp` and `Portal.Tests` built, but `Database/Database.sqlproj` failed in dotnet CLI because SSDT target `Microsoft.Data.Tools.Schema.SqlTasks.targets` is not installed for the CLI environment.

## Portal UI Manual Checks

- Open `Chat Templates`.
- Open an existing chat template edit page.
- Confirm a `Links` tab is visible without adding a new sidebar item.
- Confirm server dropdown shows default `https://chatby.link`.
- Create a random link and verify full URL format `{serverBaseUrl}/{identifier}`.
- Create at least two links for the same template with different parameters.
- Try duplicate custom identifier on same server and confirm inline uniqueness error.
- Toggle single-use/reusable, open limit, password protection and active/deactivated state.
- Regenerate, deactivate or delete a link and confirm the Portal confirmation dialog appears centered with an overlay before the POST action runs.
- Dismiss the confirmation dialog through Cancel, close, Esc or backdrop and confirm no action runs.
- Confirm OK executes the action and delete removes the link from the links table.
- Confirm saved password is never displayed.
- Confirm desktop/mobile layouts have no overlapping text or controls.

## Portal Playwright UI Tests

Before running `Portal.UiTests`, verify Portal is reachable at `http://localhost:64921/Chats`.

If Portal is not running and local startup is possible, start it for the UI-test run:

```powershell
$env:ASPNETCORE_URLS="http://localhost:64921"
$env:ASPNETCORE_ENVIRONMENT="Development"
dotnet run --project Portal/Portal.csproj --no-launch-profile
```

Then run the Playwright diagnostics:

```powershell
dotnet test Portal.UiTests/Portal.UiTests.csproj --settings Portal.UiTests/portal-ui.local.runsettings --filter FullyQualifiedName~DeleteConfirmationDiagnostics
```

If Portal was started only for the UI tests, stop that process after the run. Diagnostics are written to `Portal.UiTests/TestResults/PortalDeleteDiagnostics/<timestamp>/` and are intentionally ignored by git.

Actual verification on 2026-05-01:

- `dotnet test Portal.UiTests/Portal.UiTests.csproj --settings Portal.UiTests/portal-ui.local.runsettings --filter FullyQualifiedName~DeleteConfirmationDiagnostics`: passed, 2 tests.
- `dotnet test Portal.UiTests/Portal.UiTests.csproj --settings Portal.UiTests/portal-ui.local.runsettings --filter FullyQualifiedName~DeleteTemplateConfirmation_EmitsPostOrCapturesDiagnostics`: passed, 1 test after starting Portal on `http://localhost:64921`.
- Latest delete-template diagnostics confirmed `PostObserved: True`, `PostStatus: 302` for `POST /Chats/Delete/{id}`.

Actual verification on 2026-04-30:

- Created smoke user `fb006-smoke@example.com` through Identity UI and confirmed it in local DB.
- Created template `FB-006 UI Smoke` through `/Chats/Create`.
- Opened `/Chats/Edit/{templateId}?tab=links` as authenticated smoke user.
- Verified `Links` tab markup is present, default server dropdown contains `https://chatby.link`, empty state is shown before link creation, and no sidebar/topbar route was added.
- Posted random link creation through `/Chats/{templateId}/Links/Create`; verified redirect back to `?tab=links`, link row appears with `UI Smoke Link`, full URL/copy control and lifecycle controls are present.
- Static responsive structure uses Bootstrap grid/table-responsive and bounded inputs; repeat browser visual QA after any global theme/layout CSS change.

Update on 2026-04-30:

- `Links` tab is visible on both Create and Edit pages.
- On Create, link controls are shown but disabled until the template is saved.
- Template/Links tab content is aligned through shared `_EditorTabs` markup.
- Active and inactive tabs use higher-contrast grey backgrounds and the same text color.
- Active tab state is explicitly synchronized in `_EditorScripts.cshtml` on both `click` and `shown.bs.tab`, so the selected tab header and pane stay aligned even if framework tab events vary.
- `_EditorTabs.cshtml` owns local tab styling only; it does not change global Bootstrap/Inspinia tab styles.

## Portal UI Conventions

Project-wide rules for tabs and confirmation dialogs live in `docs/Portal-UI-Conventions.md`.

FB-006 implementations should keep using:

- `Portal/Views/Chats/_EditorTabs.cshtml` as the chat-template tabs markup pattern.
- `Portal/Views/Chats/_EditorScripts.cshtml` for active tab and `?tab=` synchronization.
- `Portal/Views/Shared/_ConfirmationDialog.cshtml` plus `data-confirm-*` for regenerate/deactivate/delete confirmations.

## Portal API / Swagger Checks

Run `Portal` in development mode and verify:

- Swagger/OpenAPI is available only in development mode.
- Link resolution endpoint appears in Swagger.
- Endpoint response schema includes safe resolver statuses.
- API DTOs are independent from Razor/MVC view models.

Example development API request:

```http
GET /api/chat-links/resolve?serverBaseUrl=https%3A%2F%2Fchatby.link&identifier=dfsiw33202ss
```

Expected statuses to test:

- `ready`
- `passwordRequired`
- `inactive`
- `limitReached`
- `notFound`

Actual verification on 2026-04-30:

- Development `http://127.0.0.1:5106/swagger/v1/swagger.json`: `200`, OpenAPI JSON includes `/api/chat-links/resolve`, `serverBaseUrl`, `identifier`.
- Production `http://127.0.0.1:5109/swagger/v1/swagger.json` with `--no-launch-profile`: `404`.
- Local DB was synced for FB-006 tables before API smoke checks.
- API status smoke results:
  - `fb006-ready`: `ready`
  - `fb006-password`: `passwordRequired`
  - `fb006-inactive`: `inactive`
  - `fb006-limited`: `limitReached`
  - `fb006-missing`: `notFound`

## ChatWebApp Manual Checks

- Run `ChatWebApp`.
- Open `/{identifier}` for a ready link.
- Confirm the page renders a safe ready placeholder, not full chat UI.
- Open password-protected, inactive, limit-reached and unknown identifiers.
- Confirm no owner, prompt, required field or password metadata is displayed.

Actual verification on 2026-04-30:

- Added `PublicLinks:ServerBaseUrlOverride` so local ChatWebApp can resolve localhost routes against selected server base URL `https://chatby.link`.
- Ran ChatWebApp on `http://127.0.0.1:5208` with `PortalApi__BaseUrl=http://127.0.0.1:5106`.
- Verified safe resolver pages:
  - `/fb006-ready`: `ready`, title `FB-006 Smoke Template`, placeholder says full chat experience is later.
  - `/fb006-password`: `passwordRequired`, no password input/gate UI.
  - `/fb006-inactive`: `inactive`.
  - `/fb006-limited`: `limitReached`.
  - `/fb006-missing`: `notFound`.
- Response HTML contains only status/title/safe message; no owner id, prompt, required fields or password hash.

## Database Checks

Before schema sync:

- Verify new SQL objects are present in `Database/dbo/Tables`.
- Verify default server base URL row `https://chatby.link` is represented in the Database project workflow.
- Verify unique constraint/index for `(ChatLinkServerId, IdentifierNormalized)`.
- Verify foreign keys to `ChatTemplates`, `AspNetUsers` and `ChatLinkServers`.
- Verify constraints for enum values, positive `OpenLimit`, non-negative `OpenCount`.

Actual local schema sync on 2026-04-30:

- Applied `Database/dbo/Tables/ChatLinkServers.sql` partially, then completed filtered indexes/seed with required SQL Server `SET ANSI_NULLS ON; SET QUOTED_IDENTIFIER ON`.
- Added the same SET options to `ChatLinkServers.sql` and `ChatLinks.sql`.
- Applied `Database/dbo/Tables/ChatLinks.sql`.
- Verified local `portal` DB has `dbo.ChatTemplates`, `dbo.AspNetUsers`, `dbo.ChatLinkServers`, `dbo.ChatLinks`.
- Verified `dbo.ChatLinkServers` contains active default `https://chatby.link`.

After schema compare/sync against the agreed remote target DB:

- Confirm sync does not drop or unexpectedly alter FB-001..FB-005 objects.
- Confirm `ChatLinkServers` has default `https://chatby.link`.
- Insert/select smoke check for server row and random/custom links.
- Confirm case-insensitive uniqueness on server+identifier.

## No EF Migrations Check

```powershell
Get-ChildItem -Recurse -Directory -Filter Migrations
```

Actual verification on 2026-04-30: no EF migrations directories found for FB-006.
