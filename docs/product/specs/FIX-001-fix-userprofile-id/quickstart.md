# Quickstart: Email confirmation drops when creating UserProfile

## 1. Verify feature context

```powershell
git status --short --branch
Get-Content .specify\feature.json
```

Expected:

- branch is `004-fix-userprofile-id` (legacy branch retained; canonical new bugfix branch name would be `FIX-001-fix-userprofile-id`);
- `feature_directory` is `specs/FIX-001-fix-userprofile-id`.

## 2. Inspect current schema contract

```powershell
Get-Content Database\dbo\Tables\UserProfile.sql
```

Expected after implementation:

- `[Id] INT IDENTITY(1,1) NOT NULL`;
- `UserId` remains `NVARCHAR(450) NOT NULL`;
- no EF migration files are added.

## 3. Run backend checks

```powershell
dotnet test Portal.Tests/Portal.Tests.csproj --no-restore
dotnet build Portal/Portal.csproj --no-restore
```

If Visual Studio/IIS Express locks `Portal/bin/Debug/net8.0/Portal.dll`, run the same checks with isolated output paths:

```powershell
dotnet test Portal.Tests/Portal.Tests.csproj --no-restore -p:BaseOutputPath=artifacts\testbin\ -p:BaseIntermediateOutputPath=artifacts\testobj\
dotnet build Portal/Portal.csproj --no-restore -p:OutputPath=..\artifacts\portal-build\
```

Expected:

- auth tests pass, including repeated confirmation link behavior;
- mapping/schema guard tests pass;
- Portal builds.

## 4. Full solution build

```powershell
dotnet build Portal.sln --no-restore
```

Known local caveat:

- if SSDT targets for `Database.sqlproj` are missing, this may fail locally. In that case, verify the full solution in Visual Studio/MSBuild with SQL Server Data Tools installed and record the blocker in implementation notes.
- `dotnet build Portal.sln --no-restore -p:OutputPath=..\artifacts\solution-build\` can still compile the .NET projects while failing on `Database.sqlproj` without SSDT targets.

## 5. Schema compare/sync

Use Visual Studio/SSDT schema compare or the agreed equivalent process:

1. Source: `Database` project.
2. Target: remote/current MS SQL database used by Portal, catalog `portal`.
3. Review generated diff for `dbo.UserProfile`.
4. Confirm sync script does not drop existing profile rows unexpectedly.
5. Apply only after checking existing data for duplicate/null `Id` or duplicate/null `UserId`.

Post-sync SQL checks:

```sql
SELECT COUNT(*) AS NullIds FROM dbo.UserProfile WHERE Id IS NULL;
SELECT UserId, COUNT(*) AS ProfileCount
FROM dbo.UserProfile
GROUP BY UserId
HAVING COUNT(*) > 1;
```

Expected:

- `NullIds = 0`;
- no duplicate profile rows for the same `UserId`.

## 6. Manual user flow

1. Register a new unique email/password account.
2. Open the confirmation link from the email or test capture.
3. Confirm that the page does not show Developer Exception Page.
4. Confirm `dbo.UserProfile` has one row for the new `AspNetUsers.Id` with non-null generated `Id`.
5. Confirm role `user` exists and the user is assigned to it.
6. Open the same confirmation link again and confirm no duplicate `UserProfile` or role assignment is created.

## 7. UI/navigation check

Confirm that:

- Register/Login/ConfirmEmail account pages retain the existing layout;
- sidebar/topbar/breadcrumbs are unchanged;
- no new navigation entries are added.
