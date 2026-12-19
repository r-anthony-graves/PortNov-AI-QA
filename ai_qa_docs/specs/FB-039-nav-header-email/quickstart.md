# Quick start: FB-039 Email current user in nav-header

## Preconditions

- Current branch: `FB-039-nav-header-email`.
- Active feature pointer: `.specify/feature.json` -> `specs/FB-039-nav-header-email`.
- For UI tests, Portal is available in `http://localhost:64921/Chats`.
- UI test credentials are defined by the existing variables `PORTAL_UI_EMAIL` and `PORTAL_UI_PASSWORD`.

## Assembly

```powershell
dotnet build Portal/Portal.csproj --no-restore -v minimal
```

If you need a full solution build and local SSDT/MSBuild tooling available:

```powershell
dotnet build Portal.sln
```

## Backend tests

Special backend tests are not expected if the implementation remains in shared Razor partial and uses the current Identity.context. If helper/service is added to the identity display, add focused `Portal.Tests` coverage tofallback and current-user behavior.

## UI tests

Readiness:

```powershell
Invoke-WebRequest -Uri http://localhost:64921/Chats -UseBasicParsing
```

If Portal is not running and Docker compose is available:

```powershell
docker compose -f Util/docker-compose.yml up --build -d
```

Wait for `/Chats`, then start:

```powershell
dotnet test Portal.UiTests/Portal.UiTests.csproj --settings Portal.UiTests/portal-ui.local.runsettings --filter FB039
```

If the compose was raised only for this test run:

```powershell
docker compose -f Util/docker-compose.yml down
```

UI tests of this feature must live in `Portal.UiTests/FB-039-nav-header-email.cs` and run the browser only through `Portal.UiTests/UiBrowserLauncher.cs`.

Expected UI coverage:

- Authorized sidebar visible after login.
- `.nav-header .profile-element .font-bold` shows `PORTAL_UI_EMAIL`.
- Literal `Username` is not included in the sidebar profile header.
- Dropdown `User settings` opens.
- Links/actions `Profile`, `Subscription`, `Logout` remain visible and do not change routes/form behavior.
- There is no horizontal overflow or text overlap on desktop and mobile viewport because of the email label.

## Testing `.env.example`

No changes to `.env.example` are expected. No new external connection, secret, provider key, bootstrap setting or business setting are added.

## Database checks

Database project, EF models and schema sync do not apply to:

- `Database/` is unchanged.
- EF migrations are not added.
- Expected schema diff is missing.

## Feature Backlog closeout

After successful implementation and validation, update exactly the `FB-039` string to `docs/Feature-Backlog.md` from `[ ]` to the final commit. If checks are blocked, leave `[ ]` and lock the blocker.

## Manual smoke test

1. Enter Portal under a known email.
2. Open any authorized page, such as `/Chats`.
3. Check that the sidebar profile header shows this email instead of `Username`.
4. Open `User settings` dropdown.
5. Check that `Profile`, `Subscription` and `Logout` remain available.

## Actual implementation results

- **Pre-fix UI regression (2026-05-25)**: `dotnet test Portal.UiTests/Portal.UiTests.csproj --settings Portal.UiTests/portal-ui.local.runsettings --filter FB039` was expected to fall to a change in `_Navigation.cshtml`: `Expected: "artem.oganesyan+pw@gmail.com"`, `Actual: "Username"`.
- **Runtime readiness for pre-fix**: `http://localhost:64921/Chats` was initially unavailable; the compose stack was picked up by the `docker compose -f Util/docker-compose.yml up --build -d` command, after which `/Chats` returned `200`.
- **Build (2026-05-25)**: `dotnet build Portal/Portal.csproj --no-restore -v minimal` was successful; existing nullable warnings remain.
- **Runtime readiness for post-fix**: `_Navigation.cshtml` compose stack was reassembled by `docker compose -f Util/docker-compose.yml up --build -d`; `http://localhost:64921/Chats` returned to `200`.
- **Post-fix UI regression (2026-05-25)**: `dotnet test Portal.UiTests/Portal.UiTests.csproj --settings Portal.UiTests/portal-ui.local.runsettings --filter FB039` was successful: `Passed: 1, Failed: 0`.
- **Cleanup (2026-05-25)**: compose stack, raised only for FB-039 UI tests, stopped by the `docker compose -f Util/docker-compose.yml down` team.
- **UI conformance**: existing ZZXPH0ZZ/ZZXPH1ZZ pattern from `UILib/layouts.html`, `UILib/profile.html`, `UILib/profile_2.html`; dropdown/routes/logout form unchangedThere are no new UI framework/dependencies/frontend pipelines. For long email, scoped wrapping has been added to the identity label.
- **No-schema/no-config impact**: `Database/`, `Portal/Data/ApplicationDbContext.cs`, `.env.example`, `Portal/.env.example`, `Util/.env.portal.example` for FB-039 were unchanged.
- **Manual smoke/static states**: headed Playwright flow checked desktop/mobile, click and keyboard access for dropdowntrigger, absence of `Username` and absence of horizontal document overflow; empty/error states do not applynav-header label.
