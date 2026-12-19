# Quick start: FB-035 User profile settings

## Preconditions

- Current branch: `FB-035-user-profile-settings`.
- Active feature pointer: `.specify/feature.json` -> `specs/FB-035-user-profile-settings`.
- The Portal local database is available via `ConnectionStrings__DefaultConnection`.
- For UI tests, Portal is available in `http://localhost:64921/Chats`.

## Assembly

```powershell
dotnet build Portal.sln
```

If the tooling for `Database.sqlproj` is not available through `dotnet` CLI, fix the SSDT/MSBuild limitation and perform the nearest available project assembly:

```powershell
dotnet build Portal/Portal.csproj --no-restore
```

Actual result of the current run:

- `dotnet build Portal.sln` has been tested; the full solution build in the current CLI context is blocked by `Database.sqlproj` because there is no SSDT target `Microsoft.Data.Tools.Schema.SqlTasks.targets` for Visual Studio/MSBuild.
- Fallback build passed: `dotnet build Portal/Portal.csproj --no-restore` -> Passed, 0 errors.

## Backend tests

```powershell
dotnet test Portal.Tests/Portal.Tests.csproj --filter FB035
```

Actual result of the current run:

- `dotnet test Portal.Tests/Portal.Tests.csproj --filter FB035 --no-restore` -> Passed: 13, Failed: 0.
- `dotnet test Portal.Tests/Portal.Tests.csproj --filter "FullyQualifiedName~UserProfileSchemaTests|FullyQualifiedName~NoEfMigrationsTests" --no-restore` -> Passed: 6, Failed: 0.

Expected focused coverage:

- `ProfileController` requires authorization.
- GET profile only downloads `UserProfile` current user.
- The missing profile returns the empty form and creates a row with a valid save.
- POST save ignores any owner/user id from the form and uses the current identity user.
- Optional fields may be blank.
- Max length and ZIP/ZIP+4 validation errors retain input values.
- Included same-as-mailing clears separate billing columns, and effective billing coincides with mailing.
- Same-as-mailing saves separate billing fields.
- Double submit/concurrent creates no duplicate `UserProfile`.
- Serilog/error handling does not log raw profile PII.
- `ApplicationDbContext` mapping corresponds to `dbo.UserProfile`.
- Database project SQL contains new columns, nullable `UpdatedUtc` and `UserId` uniqueness, without EF migrations.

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
dotnet test Portal.UiTests/Portal.UiTests.csproj --settings Portal.UiTests/portal-ui.local.runsettings --filter FB035
```

Actual result of the current run:

- `Invoke-WebRequest -Uri http://localhost:64921/Chats -UseBasicParsing` -> `STATUS=200`.
- The existing `localhost:64921` had already been launched before implementation and did not pick up the fresh build, so a fresh Portal on the `http://localhost:64922` was temporarily raised for post-implementation inspection.
- `dotnet test Portal.UiTests/Portal.UiTests.csproj --settings Portal.UiTests/portal-ui.local.runsettings --filter FB035 --no-restore -- RunConfiguration.EnvironmentVariables.PORTAL_UI_BASE_URL=http://localhost:64922` -> Passed: 2, Failed: 0.
- The Compose stack for this run was not raised, so `docker compose ... down` was not required.

If the compose was raised only for this test run:

```powershell
docker compose -f Util/docker-compose.yml down
```

UI tests of this feature must live in `Portal.UiTests/FB-035-user-profile-settings.cs` and run the browser only through `Portal.UiTests/UiBrowserLauncher.cs`.

Check the browser-launch contract:

- `Portal.UiTests/FB-035-user-profile-settings.cs` does not contain direct `playwright.Chromium.LaunchAsync(...)`.
- `playwright.Chromium.LaunchAsync(...)` direct calls remain only in general `Portal.UiTests/UiBrowserLauncher.cs`.

Expected UI coverage:

- User dropdown contains `Profile` and opens `/Profile/Main`.
- `Profile` heading and `Contact Information` form are visible.
- Structured mailing and billing address fields are rendered in desktop and mobile viewports.
- Same-as-mailing checkbox disables/hides billing fields.
- Valid save shows standard notification stack and values are stored after reload.
- A ZIP or overlength value indicates inline validation.
- There is no horizontal overflow, overlapping text, hidden primary action or notification/validation collision.

## Testing `.env.example`

No changes to `.env.example` are expected. Check that no new external connection, secret, provider key, bootstrap setting or business setting has been added.

Actual result of the current run:

- New env variables/secrets/connection strings for FB-035 are not added to `.env.example`, `Portal/.env.example` or `Util/.env.portal.example`.

## Checking the database

Before sync:

- Check Database project schema diff for additive `UserProfile` columns.
- Check duplicate `UserProfile.UserId` rows before adding/enforcing unique index.
- If FK `UserProfile.UserId -> AspNetUsers.Id` is added, check orphan profile rows to sync.
- Confirm that no EF migrations have been added.
- Confirm that there are no destructive changes in Identity tables or existing ZZXPH0ZZ/ZZXPH1ZZ columns.

Actual result of the current run:

- `Database/dbo/Tables/UserProfile.sql` updated additive-only: added contact/address columns, nullable `UpdatedUtc`, default for `BillingAddressSameAsMailing`, FK on `AspNetUsers` and unique index for `UserId`.
- EF migration directories for FB-035 have not been added.
- The complete SSDT schema compare/sync against development/test target DB was not executed in the current CLI context due to the lack of a CLI.SSDT/MSBuild tooling; local schema smoke coated with backend schema tests and FB-035 UI tests against local test DB.

After sync against development/test MS SQL target:

- `dbo.UserProfile` contains `BusinessName`, structured mailing fields, `BillingAddressSameAsMailing`, structured billing fields, and nullable `UpdatedUtc`.
- Existing profile rows remain intact.
- Unique `UserId` constraint/index rejects duplicates.
- Insert/select/update smoke for the current user profile is successful.
- Save with same-as-mailing enabled leaves effective billing equal to mailing.

## Manual smoke test

1. Enter Portal.
2. Open `User settings -> Profile`.
3. Fill in `First Name`, `Last Name`, `Business Name` and mailing address.
4. Leave `Billing address is the same as mailing address` on and save.
5. Check success notification and persisted values after reload.
6. Turn off same-as-mailing, enter separate billing address and save.
7. Reload the page and check that separate billing values are saved.
8. Enter invalid ZIP and check that inline validation blocks save.

Actual result of the current run:

- Desktop/mobile layout, no horizontal overflow, dropdown navigation, same-as-mailing visibility/disabled state, successful save/reload persistence and inline ZIP validation tested by FB-035 Playwright UI tests.
- Native ZZXPH0ZZ/ZZXPH1ZZ for profile flow is not added; save result uses standard Portal notification stack via `TempData["StatusMessage"]`.
- Observability review: profile logs contain user/profile ids, validation/error counts and technical failure context, but not raw first name, last name, business name or address values.
