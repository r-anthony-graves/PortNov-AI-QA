# Quickstart: Markdown editor and prompt templates for Chat Templates

## 1. Check the absence of new env requirements

FB-059 does not add external connections, secrets or bootstrap configuration.

Expected:
- `Portal/.env.example` unchanged unless implementation discovers an already approved need.
- `Util/.env.portal.example` unchanged unless implementation discovers an already approved need.

## 2. Build a Portal App

```powershell
dotnet build Portal/Portal.csproj --no-restore
```

## 3. Run backend tests

```powershell
dotnet test Portal.Tests/Portal.Tests.csproj --filter "FB059|SystemPromptTemplate|PromptTemplateCatalog"
```

Coverage target:
- active global prompt template lookup;
- deterministic ordering by display order/domain/description;
- inactive rows excluded;
- empty catalog does not block editor model hydration;
- create/edit invalid POST rehydrates catalog;
- owner-scoped chat template save remains unchanged;
- owner-scoped Create/Edit authorization remains enforced for template settings save paths;
- bot initiator still requires opening message;
- selected preset id is not required to save template;
- logging redaction avoids prompt body and preset body.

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
dotnet test Portal.UiTests/Portal.UiTests.csproj --settings Portal.UiTests/portal-ui.local.runsettings --filter "FullyQualifiedName~FB059"
```

UI tests shall:
- use `Portal.UiTests/UiBrowserLauncher.cs`;
- Do not call `playwright.Chromium.LaunchAsync(...)` directly;
- open `Chat Templates -> Create/Edit -> Template`;
- Check the desktop layout `Title col-8` + `Dialog initiator col-4`.
- check `Opening message` + `Completion message` as ZZXPH2ZZ/ZZXPH3ZZ;
- Check mobile stack and no horizontal overflow
- Check Markdown editor default View mode, height 300px and `View/Edit` label.
- Check for links/images/code/quote insert actions and shortcuts
- Check sanitized/contained preview for unsafe Markdown payload with scripts, event handlers, unsafe links and active embeds.
- Check for prompt template dropdown;
- Check the replacement confirmation of Cancel/Confirm;
- Check manual edit after preset and persisted save
- Check validation failure preserves prompt text.

## 6. Database project/schema workflow

Expected Database changes:
- new `Database/dbo/Tables/SystemPromptTemplates.sql`;
- `Database.sqlproj` includes the new table file;
- optional/new `Database/Scripts/SeedSystemPromptTemplates.sql`;
- `Database/dbo/PostDeployment/SeedSettings.sql` invokes the seed script;
- schema diff is additive only;
- no EF migrations are added;
- SQL users/logins/server principals/role memberships are not added.

Full solution / Database build:

```powershell
MSBuild.exe Portal.sln /restore:false
```

Use Visual Studio MSBuild with SSDT installed. Do not use `dotnet build Portal.sln` as full `.sqlproj` validation.

Schema compare/sync checklist:
- `dbo.SystemPromptTemplates` exists;
- constraints reject blank `Domain`, `Description` and `Body`;
- active ordered lookup index exists;
- seed row such as `Leasing - Schedule viewing` exists if included in implementation;
- existing `ChatTemplates` rows and `SystemPrompt` values are unchanged;
- no environment-specific SQL security objects are included in sync.

## 7. Manual smoke scenario

US1 layout/editor checklist:
- Compare controls against `UILib/form_markdown.html`, `UILib/form_basic.html`, `UILib/grid_options.html`, `UILib/buttons.html`, `UILib/modal_window.html`, `UILib/notifications.html`, `UILib/tabs.html`, and `UILib/tabs_panels.html`; Portal should adapt the local form/grid/modal/notification patterns without copying demo pages or adding a new UI framework.
- On desktop, verify `Title` uses the left 8-column area and `Dialog initiator` uses the right 4-column area on the first row.
- Verify `Opening message` and `Completion message` share one row with 6 columns each.
- Verify `System Prompt` uses the Markdown editor from the UILib Markdown reference, is 300px tall, opens in View mode, and the preview toggle is labeled `View/Edit`.
- Verify link/image/code/quote insert buttons are absent or unusable, including keyboard shortcuts.
- Verify unsafe Markdown preview does not execute scripts, event handlers, unsafe links or active embeds.
- Check desktop and mobile viewports for no overlap, no text clipping, and no unexpected horizontal scroll.

1. Open `Chat Templates`.
2. Create a new chat template.
3. Verify `Title` and `Dialog initiator` are on the first row on desktop.
4. Verify `System Prompt` opens in View mode with `View/Edit` toggle.
5. Switch to edit mode and confirm links/images/code/quote insert controls are absent.
6. Enter unsafe Markdown sample with a `<script>`, event-handler HTML, `javascript:` link and active embed, then verify View mode does not execute or expose active content.
7. Type custom prompt text.
8. Select `Leasing - Schedule viewing` from the prompt template dropdown.
9. Cancel confirmation and verify custom prompt text remains unchanged.
10. Select the preset again, confirm replacement and verify prompt text is fully replaced.
11. Edit the inserted prompt manually.
12. Save and reopen the chat template.
13. Verify the manually edited final prompt persisted, not the original preset body.
14. Change `Dialog initiator` to `Bot`, clear `Opening message`, submit and verify existing validation error.
15. Check mobile viewport for stacked layout and no overlap.

## 8. Backlog closeout

After implementation and successful verification:

```powershell
rg -n "FB-059" docs/Feature-Backlog.md
```

Update only `FB-059` from `[ ]` to `[x]` before final commit. If any blocker remains, leave `[ ]` and document blocker/residual risk in the final report.

## 9. Verification Results

Completed during `/speckit.implement`:

- Env/secrets: no new environment variables, secrets, `.env.example` changes, or `Util/.env.portal.example` changes were added.
- EF/schema workflow: no EF migrations were added; `Database` remains the schema source of truth.
- UI reference check: implementation adapts the requested UILib Markdown/form/grid/modal/notification references without adding a new frontend framework or pipeline.
- Browser launch contract: `Portal.UiTests/FB-059-chat-template-markdown-presets.cs` uses `UiBrowserLauncher.LaunchAsync(...)` and contains no direct `playwright.Chromium.LaunchAsync(...)`.
- Backend tests: `dotnet test Portal.Tests/Portal.Tests.csproj --filter "FB059|SystemPromptTemplate|PromptTemplateCatalog"` passed, 10/10 tests.
- Portal app build: `dotnet build Portal/Portal.csproj --no-restore` passed with 0 warnings and 0 errors.
- Full solution / Database build: Visual Studio MSBuild with SSDT passed via `MSBuild.exe Portal.sln /restore:false`; `Database.dacpac` was produced.
- Database schema plan: additive `dbo.SystemPromptTemplates` table plus post-deploy seed only; no SQL users, logins, server principals or role memberships were added; existing `ChatTemplates.SystemPrompt` data is not modified.
- Portal readiness: `http://localhost:64921/Chats` initially was not running, so `docker compose -f Util/docker-compose.yml up --build -d` was started for UI tests and `/Chats` returned HTTP 200.
- UI tests: `dotnet test Portal.UiTests/Portal.UiTests.csproj --settings Portal.UiTests/portal-ui.local.runsettings --filter "FullyQualifiedName~FB_059|FullyQualifiedName~FB059"` passed, 3/3 tests.
- Compose cleanup: the stack started for tests was stopped with `docker compose -f Util/docker-compose.yml down`.
- Smoke coverage: the FB-059 Playwright run covered the manual smoke checklist scenarios, including desktop/mobile layout, toolbar restrictions, unsafe Markdown preview, preset Cancel/Confirm, persistence and validation-error preservation.
- Observability/security: catalog success/failure logs and notifications avoid full `SystemPrompt`, full preset `Body`, secrets and excessive PII; unsafe preview content is sanitized/contained client-side.
- Backlog: `docs/Feature-Backlog.md` was updated only for `FB-059`, changing `[ ]` to `[x]` after successful verification.
