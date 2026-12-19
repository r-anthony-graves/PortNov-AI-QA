# Quickstart: FB-068 Pre-chat notice for ChatWebApp

## Implementation checklist

1. Add ChatWebApp pre-chat gate service backed by protected HttpOnly browser-session cookie keyed by public link + current `cbl_session` token hash.
2. Extend `ChatPageViewModel`/`LinkModel` with `preChatNotice` state and Terms/Privacy URLs.
3. Add `OnPostEnterAsync` handler with antiforgery and redirect-after-POST.
4. Update `Link.cshtml` to render the centered notice branch before transcript/composer.
5. Guard `Message`, `Attachment`, `MessageStream` and `InitialQuestionStream` handlers before side-effect calls.
6. Add notice CSS to `ChatWebApp/wwwroot/css/chat.css` using current `Index.cshtml` visual style as reference.
7. Add non-secret `Server__BaseUrl=<portal-public-base-url>` to ChatWebApp env examples if implementation uses configured absolute Portal legal links.
8. Add backend and Playwright tests.
9. After implementation and successful checks, close exactly `FB-068` in `docs/Feature-Backlog.md`.

## Local build

```powershell
dotnet build ChatWebApp/ChatWebApp.csproj --no-restore
```

If implementation touches Portal legal URL/config code:

```powershell
dotnet build Portal/Portal.csproj --no-restore
```

Do not use `dotnet build Portal.sln` as a Database/full-solution check. Database project is not expected to change for this feature.

## Backend tests

Run relevant new or updated tests for:

- pre-chat gate marker read/write
- per-link + per-session-token scoping
- password success before notice
- direct message/attachment/stream action guard
- unavailable/blocked/completed bypass

Suggested command after tests exist:

```powershell
dotnet test Portal.Tests/Portal.Tests.csproj --filter FB068
```

If no `Portal.Tests` project-level coverage is feasible for Razor Page handlers, document the reason in implementation notes and cover the same branches through `Portal.UiTests`.

## UI test readiness

1. Check Portal readiness:

```powershell
Invoke-WebRequest http://localhost:64921/Chats -UseBasicParsing
```

2. If Portal/ChatWebApp are not running, start the compose stack:

```powershell
docker compose -f Util/docker-compose.yml up --build -d
```

3. Wait until `http://localhost:64921/Chats` responds.

4. Run feature UI tests:

```powershell
dotnet test Portal.UiTests/Portal.UiTests.csproj --settings Portal.UiTests/portal-ui.local.runsettings --filter FB068
```

5. If compose was started only for these tests, stop it:

```powershell
docker compose -f Util/docker-compose.yml down
```

## UI coverage expected

Add `Portal.UiTests/FB-068-pre-chat-notice.cs` using `UiBrowserLauncher`.

Required coverage:

- first open valid link -> notice visible, no transcript/composer
- `Enter Chat` -> active chat visible
- refresh in same context -> chat visible without notice
- new browser context -> notice visible again
- password link -> password gate first, then notice, then chat
- unknown/unavailable link -> existing safe state, no notice
- mobile viewport around 390x844 -> no horizontal overflow and button visible
- legal links point to `/Terms` and `/Privacy` on the configured Portal public base URL

Feature-specific tests must not call `playwright.Chromium.LaunchAsync(...)` directly.

## Config check

If implementation adds ChatWebApp legal URL config:

- `ChatWebApp/.env.example` contains `Server__BaseUrl=<portal-public-base-url>`.
- `Util/.env.chatwebapp.example` contains `Server__BaseUrl=<portal-public-base-url>`.
- No real secrets are added.
- `PortalApi__BaseUrl` is not used for browser-visible legal links.

## Database check

No Database project changes are expected.

Verify before final implementation commit:

- no new files under `Database/`
- no `Database.sqlproj` diff
- no EF migration files
- no schema sync required

## Backlog closeout

Before final implementation commit:

1. Run applicable build/tests.
2. Update exactly `FB-068` in `docs/Feature-Backlog.md` from `[ ]` to `[x]`.
3. Verify no open `FB-068` line remains.
4. Include backlog closeout in final commit.

If any required behavior remains blocked, keep `FB-068` open and record the blocker in the final report.

## Actual verification results

Completed on 2026-07-29:

- `dotnet build ChatWebApp/ChatWebApp.csproj --no-restore` - PASS, 0 warnings, 0 errors.
- `dotnet build Portal.UiTests/Portal.UiTests.csproj --no-restore` - PASS, 0 warnings, 0 errors.
- `dotnet test Portal.Tests/Portal.Tests.csproj --filter FB068` - PASS, 17 passed.
- `dotnet test Portal.UiTests/Portal.UiTests.csproj --filter FB068` - PASS, 4 passed. Run used `CHATWEBAPP_UI_BASE_URL=http://localhost:2516`, `PORTAL_UI_BASE_URL=http://localhost:64921`, `PORTAL_UI_HEADLESS=true`, and `DB_CONNECTION_STRING` from the local UI-test runsettings value.

UI readiness/results:

- `GET http://localhost:64921/Chats` returned 200.
- Existing compose services were already running on `http://localhost:64921` and `http://localhost:2515`, but they predated this code change.
- A compose rebuild was attempted with `docker compose -f Util/docker-compose.yml up --build -d`, but was stopped after Docker context transfer exceeded 2GB. `.dockerignore` was updated with `**/TestResults` to prevent UI diagnostic artifacts from bloating future build contexts.
- Final UI verification used a temporary local ChatWebApp process on `http://localhost:2516`; it was stopped after the test run.
- UI diagnostics were written under `Portal.UiTests/TestResults/FB068PreChatNotice/`.

Adjusted checks:

- The exact runsettings command was not used for the final UI pass because `Portal.UiTests/portal-ui.local.runsettings` pins `CHATWEBAPP_UI_BASE_URL` to `http://localhost:2515`, which was the old compose container. The same `FB068` tests passed against the current code on `http://localhost:2516` with equivalent env values supplied directly.
- `dotnet build Portal/Portal.csproj --no-restore` was not run separately because Portal legal/controller code was not changed; Portal was built as a dependency of the ChatWebApp and UI-test builds.
- `dotnet build Portal.sln` was not run because this feature has no Database project/schema changes, and the solution-level DB project requires Visual Studio MSBuild with SSDT rather than `dotnet build`.
- Compose was not stopped with `docker compose -f Util/docker-compose.yml down` because the compose stack existed before FB-068 testing and was not started only for this feature.

Database/schema verification:

- `git status --short -- Database Database/Database.sqlproj Portal/Data/ApplicationDbContext.cs` returned no changes.
- No EF migration, Database project object, SQL schema sync, or remote DB sync is required for FB-068.
