# Quickstart: Branded email templates

## 1. Check the branch and scope

```powershell
git branch --show-current
```

Expected: `FB-043-brand-email-templates`.

Check the reference template:

```powershell
Get-Content UILib/email_templates/chatby.html
```

## 2. Assembly

```powershell
dotnet build Portal/Portal.csproj --no-restore
```

If the implementation affects a shared test helper or Database project, the solution-level build will be performed on the existing project workflow.

## 3. Backend tests

Minimum targeted run after implementation:

```powershell
dotnet test Portal.Tests/Portal.Tests.csproj --filter "FullyQualifiedName~EmailTemplates|FullyQualifiedName~BrandedEmail|FullyQualifiedName~EmailSubject|FullyQualifiedName~PasswordReset|FullyQualifiedName~ForgotPassword|FullyQualifiedName~LinkMessage|FullyQualifiedName~EventNotification|FullyQualifiedName~UsageLimitEmail"
```

Expected inspections:
- General branded renderer returns the Product.Name shell;
- rendered branded emails do not contain unresolved UILib placeholders, demo unsubscribe/privacy links or reference-only site tokens.
- subjects of all updated emails readable and not longer than 200 characters;
- missing reset/confirmation/chat link URL does not result in sending a broken email;
- account confirmation and forgotten password contain CTA/fallback URL.
- `Default email invitation` retains `{{link_url}}`;
- event defaults and recipient confirmation use branded body
- The use alert body contains the quota context and the usage URL.
- Dynamic values are encoded.

## 4. UI readiness

Check that Portal is available:

```powershell
Invoke-WebRequest http://localhost:64921/Chats -UseBasicParsing
```

If Portal is not running, raise the compose stack:

```powershell
docker compose -f Util/docker-compose.yml up --build -d
```

Wait for an HTTP response from `/Chats`.

## 5. UI tests

```powershell
dotnet test Portal.UiTests/Portal.UiTests.csproj --settings Portal.UiTests/portal-ui.local.runsettings --filter "FullyQualifiedName~FB_043_brand_email_templates|FullyQualifiedName~FB043BrandEmailTemplates"
```

Tests in `Portal.UiTests/FB-043-brand-email-templates.cs` should use `UiBrowserLauncher` and not call `playwright.Chromium.LaunchAsync(...)` directly.

If the compose stack was run only for this test:

```powershell
docker compose -f Util/docker-compose.yml down
```

## 6. Database/default template checks

Check that the seed path is saved:

```powershell
rg -n "SeedLinkMessageTemplates" Database/dbo/PostDeployment/SeedSettings.sql
```

Check the default invitation content:

```powershell
rg -n "Default email invitation|link_url|chatby" Portal/Services/LinkMessages Database/Scripts/SeedLinkMessageTemplates.sql
```

Expectations:
- C# default body and SQL seed are aligned
- `{{link_url}}` is present;
- SMS/webhook defaults are unchanged;
- User templates are not overwritten.

Check the absence of schema diff for this feature:

```powershell
git diff -- Database/dbo Database/Database.sqlproj
```

Expectation: No changes to schema objects or project schema include; only agreed seed/default content changes are allowed.

## 7. Closeout

After successful implementation and verification:
- Update the item `FB-043` to `docs/Feature-Backlog.md` from `[ ]` to `[x]`.
- record the results of the build/tests in the final report;
- If verification is blocked, leave the item open and describe the blocker.

## 8. Actual verification 2026-06-05

- `dotnet build Portal/Portal.csproj --no-restore`: PASS, only existing nullable warnings.
- `dotnet test Portal.Tests/Portal.Tests.csproj --filter "FullyQualifiedName~EmailTemplates|FullyQualifiedName~BrandedEmail|FullyQualifiedName~EmailSubject|FullyQualifiedName~PasswordReset|FullyQualifiedName~ForgotPassword|FullyQualifiedName~LinkMessage|FullyQualifiedName~EventNotification|FullyQualifiedName~UsageLimitEmail"`: PASS, 81/81.
- `docker compose -f Util/docker-compose.yml up --build -d`: PASS; Portal and ChatWebApp are assembled and launched for UI verification.
- `Invoke-WebRequest http://localhost:64921/Chats -UseBasicParsing`: PASS, HTTP 200.
- `dotnet test Portal.UiTests/Portal.UiTests.csproj --settings Portal.UiTests/portal-ui.local.runsettings --filter "FullyQualifiedName~FB_043_brand_email_templates|FullyQualifiedName~FB043BrandEmailTemplates"`: PASS, 2/2.
- `docker compose -f Util/docker-compose.yml down`: PASS; stack stopped after UI tests.
- `git diff -- Database/dbo Database/Database.sqlproj`: PASS, schema diff missing.
- `dotnet build Portal.sln`: BLOCKED for solution-level Database project build in dotnet CLI because local environment does not have Visual Studio SSDT target `Microsoft.Data.Tools.Schema.SqlTasks.targets`; all .NET projects in the solution compiled before the `Database.sqlproj` target failure.
