# Quickstart: FB-065 Customer Chat Branding

## 1. Preconditions

- Branch: `FB-065-chat-branding`.
- Feature spec: `specs/FB-065-chat-branding/spec.md`.
- Plan reference in `AGENTS.md`: `specs/FB-065-chat-branding/plan.md`.
- No new secrets are expected when using existing `CHAT_ATTACHMENTS_STORAGE_ROOT` / `ChatAttachments:StorageRoot`.

## 2. Implementation Checklist

1. Add `dbo.ChatTemplateBrandingSettings` to `Database/dbo/Tables` and include it in `Database/Database.sqlproj`.
2. Add EF model/DbSet/configuration in `Portal.Models.Chats` and `ApplicationDbContext`.
3. Add branding capability/resolution service using existing `PlanCapabilities.ChatBranding`.
4. Add logo validation/storage service using existing app-managed storage root, with PNG/JPEG/GIF signature and square-dimension validation.
5. Add Portal view models, `_BrandingTab.cshtml`, controller POST actions and tab script mapping for `tab=branding`.
6. Add ChatWebApp runtime branding model, active-chat resolution, logo rendering and CSS variable application.
7. Add backend and UI tests listed below.
8. After successful implementation checks, update only `FB-065` in `docs/Feature-Backlog.md` from `[ ]` to `[x]`.

## 3. Build Checks

Run app-only builds:

```powershell
dotnet build Portal/Portal.csproj --no-restore
dotnet build ChatWebApp/ChatWebApp.csproj --no-restore
```

When `Database.sqlproj` or full solution validation is needed, use Visual Studio MSBuild with SSDT:

```powershell
MSBuild.exe Portal.sln /restore:false
```

Do not use `dotnet build Portal.sln` as full-solution validation for this feature because the solution contains `.sqlproj`.

## 4. Backend Tests

Recommended filters after implementation:

```powershell
dotnet test Portal.Tests/Portal.Tests.csproj --filter "FB065|ChatTemplateBranding|ChatBranding"
```

Coverage targets:

- capability enabled/disabled behavior;
- owner isolation and archived/missing template rejection;
- logo PNG/JPEG/GIF validation, 1 MB limit, square dimensions, corrupted file handling;
- color validation and normalization;
- partial save, individual clear, reset all;
- readable foreground/border derivation;
- ChatWebApp branding resolution and default fallback states;
- schema file and `Database.sqlproj` include checks.

## 5. UI Tests

Before running UI tests, check Portal readiness:

```powershell
Invoke-WebRequest http://localhost:64921/Chats -UseBasicParsing
```

If Portal is not running and Docker compose is available:

```powershell
docker compose -f Util/docker-compose.yml up --build -d
```

Wait until `/Chats` responds, then run:

```powershell
dotnet test Portal.UiTests/Portal.UiTests.csproj --settings Portal.UiTests/portal-ui.local.runsettings --filter FullyQualifiedName~FB_065_chat_branding
```

If compose was started only for this test run, stop it afterward:

```powershell
docker compose -f Util/docker-compose.yml down
```

All feature-specific tests must use `Portal.UiTests/UiBrowserLauncher.cs`; do not call Playwright Chromium launch APIs directly.

### Implementation Run Results

- `dotnet build Portal/Portal.csproj --no-restore`: passed, 0 errors; existing nullable warnings remain in Identity/Helpers files outside FB-065 scope.
- `dotnet build ChatWebApp/ChatWebApp.csproj --no-restore`: passed, 0 warnings, 0 errors.
- `dotnet test Portal.Tests/Portal.Tests.csproj --no-restore --filter "FB065|ChatTemplateBranding|ChatBranding"`: passed, 20/20.
- Visual Studio MSBuild/SSDT full validation `MSBuild.exe Portal.sln /restore:false /verbosity:minimal /consoleloggerparameters:Summary`: passed, 0 warnings, 0 errors, `Database.dacpac` generated.
- `rg "Chromium.LaunchAsync" Portal.UiTests`: direct launch calls are limited to `Portal.UiTests/UiBrowserLauncher.cs`; README mention only.
- `.env.example`: unchanged; no new storage environment variable was introduced.
- Initial readiness check for `http://localhost:64921/Chats` was refused, so `docker compose -f Util/docker-compose.yml up --build -d` was started for UI tests.
- Readiness after compose: `/Chats` returned `200`.
- `dotnet test Portal.UiTests/Portal.UiTests.csproj --settings Portal.UiTests/portal-ui.local.runsettings --filter FullyQualifiedName~FB_065_chat_branding`: passed, 2/2.
- `docker compose -f Util/docker-compose.yml down`: completed; test-only Portal and ChatWebApp containers/network were removed.

## 6. Manual UI Verification

- `Chat Templates -> Edit -> Branding` is visible for saved templates.
- Free/Pro or disabled capability shows the blue Webhooks-style banner and disabled controls.
- Business/enabled capability allows saving a square PNG/JPEG/GIF logo and any subset of three colors.
- Invalid logo and invalid colors show safe user-facing errors.
- Individual clear affects only the selected field.
- `Reset all` opens shared confirmation dialog; cancel keeps settings; OK clears all branding.
- ChatWebApp active chat shows custom logo 50x50 px and selected backgrounds.
- Password gate and unavailable states keep default Product.Name branding.
- Desktop and mobile screenshots have no overlapping header/logo/title/transcript/composer elements.

Implementation run notes:

- Portal enabled/disabled/error/reset flow was verified at desktop viewport `1440x1000` through `Portal.UiTests/FB-065-chat-branding.cs`.
- ChatWebApp active chat branding colors were verified at mobile viewport `390x844`; body, header and transcript background colors matched saved branding.
- Confirmation dismiss paths were verified for Cancel, Escape and backdrop click; OK reset removed only branding settings.
- Code review confirmed custom branding is applied only to active `State == "chat"` rendering, while password gate/unavailable/completed paths keep default branding.
- The Branding tab follows the existing editor tabs pattern, Webhooks-style `alert alert-info` disabled banner, shared `data-confirm-form` confirmation dialog and TempData notification stack.

## 7. Database Verification

Before sync:

- Review schema diff for only expected `ChatTemplateBrandingSettings` table, FK/index/constraints and `Database.sqlproj` include.
- Confirm no SQL Server users, logins, server principals or role memberships are included.
- Confirm no existing chat template/link/session/transcript/event/webhook/billing data is deleted or changed.

After sync:

- Insert/read branding for an owned template.
- Verify template without settings uses defaults.
- Verify constraints reject invalid content type, over-1-MB byte size, non-square dimensions and invalid colors.

Implementation schema review:

- `Database/dbo/Tables/ChatTemplateBrandingSettings.sql` contains only the new branding table, FK/index/check constraints and no SQL security bindings.
- `Database/Database.sqlproj` includes `dbo\Tables\ChatTemplateBrandingSettings.sql`; no users/logins/server principals/role memberships were added.
- Reset service removes only `ChatTemplateBrandingSettings` rows and performs best-effort logo cleanup; chat templates, links, sessions, messages, events, webhooks and billing data are not deleted by reset.

## 8. Closeout

After implementation and successful checks:

1. Update exactly `FB-065` in `docs/Feature-Backlog.md` from `[ ]` to `[x]`.
2. Confirm `docs/Feature-Backlog.md` no longer contains open `FB-065`.
3. Commit feature-related files in branch `FB-065-chat-branding`.

If any blocker remains, leave `FB-065` open and record the blocker in the final report.
