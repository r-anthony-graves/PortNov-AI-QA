# Quickstart: Authentication and Account

## Local Verification

```powershell
$env:DOTNET_CLI_HOME = (Join-Path (Get-Location) '.dotnet_home')
$env:DOTNET_SKIP_FIRST_TIME_EXPERIENCE = '1'
dotnet restore Portal.Tests\Portal.Tests.csproj
dotnet test Portal.Tests\Portal.Tests.csproj --no-restore
dotnet build Portal\Portal.csproj --no-restore
```

## Verification Results

- `dotnet restore Portal.Tests\Portal.Tests.csproj`: PASS after running outside sandbox so NuGet can read the user-level NuGet configuration and restore `Microsoft.AspNetCore.Authentication.Google`.
- `dotnet test Portal.Tests\Portal.Tests.csproj --no-restore`: PASS, 45/45 tests.
- `dotnet build Portal\Portal.csproj --no-restore`: PASS.
- `dotnet build Portal.sln --no-restore`: BLOCKED by `Database/Database.sqlproj` missing local SSDT target `Microsoft.Data.Tools.Schema.SqlTasks.targets` under dotnet CLI; `ChatWebApp`, `Portal`, and `Portal.Tests` built before the Database project blocker stopped the solution build.

## Manual Checks

- Register a new email/password account.
- Verify that the confirmation letter contains HTML layout, `Confirm email` button and fallback URL.
- Go to the confirmation link and make sure that the email is confirmed, created by `UserProfile`, the user is added to the `user` role.
- Verify that an unconfirmed user cannot log in.
- Verify that a confirmation email error does not leave the user stuck in an unconfirmed state.
- Check that `Portal/Views/Shared/_Navigation.cshtml`, `_TopNavbar.cshtml` and `_Layout.cshtml` have not changed.

## Observability Checklist

- Registration success logs user id only.
- Confirmation email sent/failed logs user id, not confirmation token.
- Email delivery failure is not swallowed and rolls back the newly-created user.
- Password login success/failure logs no password or token.
- Google OAuth success/failure/linking logs provider/user id context without provider tokens or OAuth secrets.

## Google OAuth Checks

- Google OAuth credentials are specified through the agreed secret/bootstrap mechanism, not in tracked files.
- Login/Register pages show Google sign-in action without new navigation entries.
- Existing local account + verified Google email communicates with the same user.
- Google-only account does not pass the password login and is prompted to use Google.
- Google response without verified email is rejected.

## Database Checks

- No new schema objects are available.
- No EF migrations added.
- `dbo.AspNetUsers`, `dbo.AspNetUserLogins`, `dbo.AspNetRoles`, `dbo.AspNetUserRoles`, `dbo.UserProfile` remain the source of truth in the Database project.

## Known Build Note

`dotnet build Portal.sln --no-restore` is blocked in the current environment by `Database/Database.sqlproj`: no Visual Studio SSDT targets `Microsoft.Data.Tools.Schema.SqlTasks.targets`. Full Solution build requires Visual Studio/MSBuild with SSDT installed. The `Portal/Portal.csproj` is going well.

## Security Notes

- The current slice does not add new plaintext secrets.
- Already existing SMTP/Elasticsearch/database secrets in tracked files remain a serious technical debt and belong to FB-021.
- Email delivery errors are logged without confirmation token and without SMTP credentials.
