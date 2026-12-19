# Quickstart: Onboarding tour

## Verification results (2026-07-22)

Completed implementation checks for `FB-067-onboarding-tour`:

- `dotnet build Portal/Portal.csproj --no-restore` - PASS, 0 warnings, 0 errors.
- `dotnet test Portal.Tests/Portal.Tests.csproj --no-restore --filter "FullyQualifiedName~OnboardingTour|FullyQualifiedName~FB067"` - PASS, 15 passed.
- `C:\Program Files\Microsoft Visual Studio\18\Enterprise\MSBuild\Current\Bin\MSBuild.exe Portal.sln /restore:false` - PASS, 0 warnings, 0 errors; `Database.dacpac` produced.
- `Invoke-WebRequest http://localhost:64921/Chats -UseBasicParsing` - PASS, HTTP 200 after compose startup.
- `dotnet test Portal.UiTests/Portal.UiTests.csproj --no-restore --settings Portal.UiTests/portal-ui.local.runsettings --filter "FullyQualifiedName~FB_067|FullyQualifiedName~OnboardingTour"` - PASS, 3 passed.
- Final `docker compose -f Util/docker-compose.yml up --build -d` after the last static JS change - PASS; rebuilt containers served `portal-onboarding-tour.js` with `data-role="ok"` and `/Chats` returned HTTP 200.
- `docker compose -f Util/docker-compose.yml down` - PASS; compose stack stopped and removed after UI verification.
- `rg "InlineHelpItems|SeedInlineHelpItems|IInlineHelpCatalogService|InlineHelpCatalogService" Portal Database Portal.Tests Portal.UiTests` - PASS, no matches.
- `rg "playwright\\.Chromium\\.LaunchAsync" Portal.UiTests` - PASS for feature scope; matches are limited to `Portal.UiTests/UiBrowserLauncher.cs` and README guidance.

Environment notes:

- Initial Docker and Playwright commands required execution outside the sandbox because Docker daemon, `%USERPROFILE%\.docker`, `%USERPROFILE%\AppData\Local\ms-playwright`, and `%USERPROFILE%\AppData\Local\Microsoft SDKs` are outside the workspace sandbox.
- Playwright setup was completed with `Portal.UiTests/bin/Debug/net8.0/playwright.ps1 install` before UI tests.
- Portal and ChatWebApp were started with `docker compose -f Util/docker-compose.yml up --build -d` for UI verification.
- Database schema scope was reviewed: only onboarding tables, indexes, FKs, and constraints were added; no SQL users, logins, server principals, or role memberships were added.
- `.env.example` does not require changes because the feature adds no external integrations, secrets, connection strings, tokens, or new environment variables.

## Implementation checklist

1. Add onboarding models, EF mapping and `IOnboardingTourService`.
2. Add `Database` table scripts and include them in `Database.sqlproj`.
3. Enroll newly created users in password registration and external-login account creation flows.
4. Add `OnboardingTourController` with authenticated read endpoint and antiforgery-protected POST endpoints.
5. Add `OnboardingTourResources.resx` and marker class.
6. Copy Bootstrap Tour assets from `UILib` into `Portal/wwwroot/lib/bootstrapTour/`.
7. Add shared `_OnboardingTour.cshtml`, scoped `portal-onboarding-tour.js`, layout includes and stable data anchors.
8. Add backend tests and `Portal.UiTests/FB-067-onboarding-tour.cs`.
9. After all checks pass, update `docs/Feature-Backlog.md` item `FB-067` from `[ ]` to `[x]`.

## App-only build

```powershell
dotnet build Portal/Portal.csproj --no-restore
dotnet test Portal.Tests/Portal.Tests.csproj --filter "FullyQualifiedName~OnboardingTour|FullyQualifiedName~FB067"
```

## Database/full-solution validation

Because this feature changes the `Database` project, validate DB/full solution with Visual Studio MSBuild and SSDT, for example:

```powershell
MSBuild.exe Portal.sln /restore:false
```

Before schema sync, inspect the diff and verify it contains only:

- `dbo.OnboardingTourStates`
- `dbo.OnboardingTourStepStates`
- expected keys, constraints, FKs and indexes

Do not include SQL users, logins, server principals or role memberships in `Database.sqlproj`, DACPAC or schema sync.

## UI test flow

1. Check Portal readiness:

```powershell
Invoke-WebRequest http://localhost:64921/Chats -UseBasicParsing
```

2. If Portal is not running and Docker/compose is available:

```powershell
docker compose -f Util/docker-compose.yml up --build -d
```

3. Wait until `/Chats` responds, then run feature UI tests:

```powershell
dotnet test Portal.UiTests/Portal.UiTests.csproj --settings Portal.UiTests/portal-ui.local.runsettings --filter "FullyQualifiedName~FB_067|FullyQualifiedName~OnboardingTour"
```

4. If compose was started only for this run:

```powershell
docker compose -f Util/docker-compose.yml down
```

All feature-specific Playwright tests must use `Portal.UiTests/UiBrowserLauncher.cs`.

## Manual smoke checks

- Register a new password user, confirm/sign in according to existing local Identity flow, and verify the first tour step appears by `Chat Templates`.
- Create/sign in a new external-login user in a configured environment and verify enrollment is created once.
- Visit `/Chats`; verify `New template` popover, `OK`, `End Tour`, and no `Prev`/`Next` for a single-step page.
- Visit `/Chats/Create`; verify `Title`, `Bot initiator`, `Opening message` order, `Prev`/`Next`, `OK`, and orange `End Tour` row.
- Refresh after a step renders; verify that step is not auto-shown again.
- Click `End Tour`; verify `/Chats` and `/Chats/Create` no longer show any onboarding tour.
- Check a narrow/mobile viewport for readable popover and reachable buttons.

## Source scans

```powershell
rg "InlineHelpItems|SeedInlineHelpItems|IInlineHelpCatalogService|InlineHelpCatalogService" Portal Database Portal.Tests Portal.UiTests
rg "playwright\\.Chromium\\.LaunchAsync" Portal.UiTests
rg "OnboardingTour" Portal Database Portal.Tests Portal.UiTests specs/FB-067-onboarding-tour
```

Expected:

- No revived DB-backed inline help implementation.
- No direct Playwright browser launches in feature-specific UI tests.
- Onboarding tour references are limited to planned Portal, Database, tests and spec artifacts.

## Closeout

After implementation and successful verification:

1. Update only `FB-067` in `docs/Feature-Backlog.md` from `[ ]` to `[x]`.
2. Re-check that no open `FB-067` row remains.
3. Include build/test/schema/UI results in the final implementation report.

If any required check cannot run locally, leave `FB-067` open and document the blocker/risk.
