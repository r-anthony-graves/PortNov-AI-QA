# Quick start: FIX-025 Long email in nav-header

## Preconditions

- Branch: `FIX-025-nav-header-email-truncate`.
- Feature pointer: `.specify/feature.json` -> `specs/FIX-025-nav-header-email-truncate`.
- Portal test URL: `http://localhost:64921/Chats`.

## Build

```powershell
dotnet build Portal/Portal.csproj --no-restore -v minimal
```

## UI tests

```powershell
Invoke-WebRequest -Uri http://localhost:64921/Chats -UseBasicParsing
docker compose -f Util/docker-compose.yml up --build -d
dotnet test Portal.UiTests/Portal.UiTests.csproj --settings Portal.UiTests/portal-ui.local.runsettings --filter FIX025
docker compose -f Util/docker-compose.yml down
```

## Expected coverage

- Long email is truncated to first 27 characters + `...` when length > 29.
- Literal `Username` is absent.
- Dropdown opens and preserves `Profile`, `Subscription`, `Logout`.
- Desktop/mobile checks do not show document overflow or text overlap.

## Actual results

- **Pre-fix UI regression (2026-05-25)**: `dotnet test Portal.UiTests/Portal.UiTests.csproj --settings Portal.UiTests/portal-ui.local.runsettings --filter FIX025` dropped to `_Navigation.cshtml`: expected `artem.oganesyan.long.identi...`, actual full long email `artem.oganesyan.long.identity@example.test`.
- **Runtime readiness for pre-fix**: `http://localhost:64921/Chats` was initially unavailable; the compose stack was picked up by the `docker compose -f Util/docker-compose.yml up --build -d` command, after which `/Chats` returned `200`.
- **Build (2026-05-25)**: `dotnet build Portal/Portal.csproj --no-restore -v minimal` was successful; existing nullable warnings remain.
- **Runtime readiness for post-fix**: `_Navigation.cshtml` compose stack was reassembled by `docker compose -f Util/docker-compose.yml up --build -d`; `/Chats` returned to `200`.
- **Post-fix UI regression (2026-05-25)**: `dotnet test Portal.UiTests/Portal.UiTests.csproj --settings Portal.UiTests/portal-ui.local.runsettings --filter FIX025` was successful: `Passed: 1, Failed: 0`.
- **Cleanup (2026-05-25)**: compose stack, raised only for FIX-025 UI tests, stopped by the `docker compose -f Util/docker-compose.yml down` team.
- **Portal.Tests*: There are no special backend tests because the change is limited to Razor display label without helper/service, Database or branching business logic.
- **No-schema/no-config impact**: `Database/`, `Portal/Data/ApplicationDbContext.cs`, `.env.example`, `Portal/.env.example`, `Util/.env.portal.example` for FIX-025 were unchanged.
- **UI conformance**: existing ZZXPH0ZZ/ZZXPH1ZZ pattern from `UILib/layouts.html`, `UILib/profile.html`, `UILib/profile_2.html`; dropdown/routes/logout form unchanged, no new UI framework/dependencies/frontend pipeline
