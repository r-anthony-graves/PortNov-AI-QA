# Quickstart: Quick Setup agent

## 1. Implementation checklist

1. Add Database objects:
   - `Database/dbo/Tables/QuickSetupConversations.sql`
   - `Database/dbo/Tables/QuickSetupConversationMessages.sql`
   - include both in `Database/Database.sqlproj`
   - do not add SQL users/logins/server principals/role memberships.
2. Add EF models and mappings:
   - `Portal/Models/QuickSetup/QuickSetupModels.cs`
   - DbSets/configuration in `Portal/Data/ApplicationDbContext.cs`
   - schema tests in `Portal.Tests/QuickSetup/FB071_QuickSetupSchemaTests.cs`.
3. Add Quick Setup services under `Portal/Services/QuickSetup`:
   - conversation persistence/reset service
   - settings resolver for `QuickSetupAgent__Model`
   - prompt builder and strict response parser
   - agent orchestrator/state machine
   - calendar intent detector
   - artifact finalizer using existing Chat Template/Calendar/Link services.
4. Add authenticated UI:
   - `Portal/Controllers/QuickSetupController.cs`
   - `Portal/Views/QuickSetup/Index.cshtml`
   - scoped styles in `Portal/wwwroot/css/style.css`
   - browser behavior in `Portal/wwwroot/js/quick-setup.js`
   - `_Navigation.cshtml` item `Quick Setup` immediately after `Dashboard`.
5. Update environment examples:
   - `Portal/.env.example`
   - `Util/.env.portal.example`
   - add `QuickSetupAgent__Model=gpt-oss:120b-cloud`
   - do not add Quick Setup-specific host/key variables.
6. Add backend tests in `Portal.Tests/QuickSetup`.
7. Add UI tests in `Portal.UiTests/FB-071-quick-setup-agent.cs` using `UiBrowserLauncher.cs`.

## 2. Backend verification

Minimum app build:

```powershell
dotnet build Portal/Portal.csproj --no-restore
```

Focused backend tests:

```powershell
dotnet test Portal.Tests/Portal.Tests.csproj --no-build --filter "FullyQualifiedName~FB071|FullyQualifiedName~QuickSetup"
```

Implementation result (2026-08-13):

- `dotnet build Portal\Portal.csproj --no-restore` passed with 0 warnings and 0 errors.
- `dotnet test Portal.Tests\Portal.Tests.csproj --no-build --filter "FullyQualifiedName~FB071|FullyQualifiedName~QuickSetup"` passed: 22 passed, 0 failed, 0 skipped.

Expected backend coverage:

- `QuickSetupAgent__Model` is used when present and falls back to existing LiteLLM model when absent.
- Existing LiteLLM base URL/API key are reused.
- Active `SystemPromptTemplates` are listed and used as examples.
- `UserPromptTemplates` are not listed and not included in prompt context.
- Selected System Template flow asks no template-content questions.
- All flows require setup summary confirmation before artifacts.
- Custom generation response contract produces simple prompt markers.
- Calendar intent asks only for calendar name before summary.
- Empty/invalid calendar name does not finalize artifacts.
- Duplicate send/confirm is idempotent.
- Raw messages are persisted without redaction.
- Logs do not include raw message bodies.
- Fresh GET abandons previous non-terminal UI conversation and does not resume transcript.
- Owner scoping prevents cross-user reads/finalization.
- Quota block creates no link/calendar and records blocked status.

## 3. UI verification

Readiness check:

```powershell
Invoke-WebRequest -UseBasicParsing http://localhost:64921/Chats
```

If Portal is not running, start Portal and ChatWebApp through compose:

```powershell
docker compose -f Util/docker-compose.yml up --build -d
```

Wait until `/Chats` responds, then run focused UI tests:

```powershell
dotnet test Portal.UiTests/Portal.UiTests.csproj --settings Portal.UiTests/portal-ui.local.runsettings --filter "FullyQualifiedName~FB_071|FullyQualifiedName~QuickSetup"
```

If compose was started only for tests, stop it:

```powershell
docker compose -f Util/docker-compose.yml down
```

Implementation result (2026-08-13):

- `docker compose -f Util\docker-compose.yml up --build -d` started Portal and ChatWebApp.
- `/Chats` returned HTTP 200 before UI tests.
- `dotnet test Portal.UiTests\Portal.UiTests.csproj --no-build --settings Portal.UiTests\portal-ui.local.runsettings --filter "FullyQualifiedName~FB_071|FullyQualifiedName~QuickSetup"` passed: 2 passed, 0 failed, 0 skipped.
- `docker compose -f Util\docker-compose.yml down` stopped the stack after the run.
- The FB-071 UI test setup applies the two additive Quick Setup table scripts to the local test database when those tables have not yet been deployed there.

Expected UI coverage:

- Sidebar shows `Quick Setup` immediately after `Dashboard` and before `Chat Templates`.
- Page opens with fixed-height chat panel, required English initial assistant message and active System Template list.
- No attachment button, file input, drag/drop upload UI or attachment endpoint is present.
- Selecting non-calendar System Template shows setup summary, creates no artifacts before confirmation, then shows clickable public URL after confirmation.
- Custom description flow asks concise follow-ups, shows generated setup summary, creates no artifacts before confirmation and shows link after confirmation.
- Calendar flow asks only for `Calendar name` before setup summary; after confirmation Calendar/assignment/link exist.
- Leaving and reopening Quick Setup starts a fresh visible dialog.
- Desktop and mobile checks show no text/control overlap; transcript scrolls inside panel and composer remains visible.
- Feature-specific tests use `Portal.UiTests/UiBrowserLauncher.cs` and no direct `playwright.Chromium.LaunchAsync(...)`.

## 4. Database and schema verification

Because FB-071 changes `Database`, validate through Visual Studio MSBuild with SSDT, not `dotnet build Portal.sln`:

```powershell
MSBuild.exe Portal.sln /restore:false
```

Implementation result (2026-08-13):

- Visual Studio MSBuild from `C:\Program Files\Microsoft Visual Studio\18\Enterprise\MSBuild\Current\Bin\MSBuild.exe` passed `Portal.sln /restore:false` with 0 warnings and 0 errors.
- Initial sandboxed MSBuild was blocked by access to `AppData\Local\Microsoft SDKs`; the same command succeeded outside the sandbox.

Schema compare/sync checklist:

- Diff is additive for Quick Setup transcript tables and indexes.
- No environment-specific SQL users/logins/server principals/role memberships are present.
- Existing `ChatTemplates`, `Calendars`, `ChatTemplateCalendarSettings`, `ChatLinks` are not destructively changed unless a transaction-aware service refactor requires only app-code changes.
- Post-sync smoke check inserts/selects a started, abandoned and completed Quick Setup conversation with raw message bodies.
- Post-sync smoke check verifies nullable artifact references to existing tables.

## 5. Environment-example verification

Check tracked examples:

```powershell
Select-String -Path Portal/.env.example,Util/.env.portal.example -Pattern "QuickSetupAgent__Model"
```

Expected:

```text
QuickSetupAgent__Model=gpt-oss:120b-cloud
```

Also verify no new secret placeholders were introduced for Quick Setup-specific host/key:

```powershell
Select-String -Path Portal/.env.example,Util/.env.portal.example -Pattern "QuickSetupAgent__ApiKey|QuickSetupAgent__BaseUrl"
```

Expected: no matches.

Implementation result (2026-08-13):

- `Portal/.env.example` and `Util/.env.portal.example` contain `QuickSetupAgent__Model=gpt-oss:120b-cloud`.
- No `QuickSetupAgent__ApiKey` or `QuickSetupAgent__BaseUrl` entries were added.

## 6. Manual smoke path

1. Sign in to Portal.
2. Open `Quick Setup`.
3. Confirm initial message text:
   `In this wizard, you can quickly configure a Chat Template and explore what the system can do. Please describe the purpose of the chat, or choose one of the ready-made templates below.`
4. Select a non-calendar System Template.
5. Verify setup summary is shown and no template/link exists before confirmation.
6. Confirm artifact creation.
7. Open the shown URL and verify ChatWebApp loads.
8. Open `Chat Templates` and verify the created template is listed/editable.
9. Open `Quick Setup` again and verify the visible dialog starts fresh.

Calendar smoke:

1. Select or describe an appointment/booking scenario.
2. Confirm agent asks only for `Calendar name`.
3. Enter a valid name.
4. Confirm setup summary.
5. Verify `Calendars` contains the created calendar and the created Chat Template has a calendar assignment.

## 7. Feature Backlog closeout

After implementation and successful checks, update only the `FB-071` row in `docs/Feature-Backlog.md` from `[ ]` to `[x]` before the final commit.

If any blocker remains, leave `FB-071` open and document the blocker in the implementation report.
