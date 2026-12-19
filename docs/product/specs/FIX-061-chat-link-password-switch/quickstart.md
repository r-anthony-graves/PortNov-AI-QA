# Quickstart: FIX-061 Chat link password switch

## Scope

Replace ordinary password protection checkboxes on `Chat Templates -> Edit Chat -> Links` with the INSPINIA custom switch pattern from `UILib/form_advanced.html` using `.onoffswitch-inner`.

## Commands

### Readiness

```powershell
Invoke-WebRequest -UseBasicParsing http://localhost:64921/Chats
```

If Portal is not running:

```powershell
docker compose -f Util/docker-compose.yml up --build -d
```

If Docker is unavailable, local fallback:

```powershell
$keysPath = Join-Path (Get-Location) '.verify-build/DataProtection-Keys'
New-Item -ItemType Directory -Force -Path $keysPath | Out-Null
$env:ASPNETCORE_URLS='http://localhost:64921'
$env:ASPNETCORE_ENVIRONMENT='Development'
$env:DataProtection__KeysPath=$keysPath
dotnet run --project Portal/Portal.csproj --no-launch-profile --no-restore
```

### Pre-fix UI evidence

```powershell
dotnet test Portal.UiTests/Portal.UiTests.csproj --settings Portal.UiTests/portal-ui.local.runsettings --filter FullyQualifiedName~FIX_061_chat_link_password_switch
```

Expected before production markup change: fail because create-link and inline edit password toggles do not contain `.onoffswitch-inner`.

Actual pre-fix run, 2026-07-07:

- Portal readiness: `Invoke-WebRequest -UseBasicParsing http://localhost:64921/Chats` returned HTTP 200; existing local Portal/IIS Express was used, so compose was not started.
- Initial sandboxed `dotnet test` was blocked by user-level `NuGet.Config` access; rerun used approved escalation.
- Initial full build test command was blocked by local `Portal.dll` output lock from Visual Studio/IIS Express.
- Command used for the actual pre-fix trace:
  `dotnet test Portal.UiTests/Portal.UiTests.csproj --no-restore -p:BuildProjectReferences=false --settings Portal.UiTests/portal-ui.local.runsettings --filter FullyQualifiedName~FIX_061_chat_link_password_switch`
- Result: expected fail, 1 failed / 0 passed.
- Diagnostic: `Create-link Password protected control should use UILib onoffswitch markup.`

### Build

```powershell
dotnet build Portal/Portal.csproj --no-restore
```

Actual build run, 2026-07-07:

- Default command `dotnet build Portal/Portal.csproj --no-restore` was blocked by local Visual Studio/IIS Express lock on `Portal/bin/Debug/net8.0/Portal.dll`; this is an environment lock, not a compile error.
- Alternate compile check command:
  `dotnet build Portal/Portal.csproj --no-restore -o C:\Users\ArtemOganesyan\AppData\Local\Temp\PortalFix061Build`
- Result: passed, 37 warnings / 0 errors. Warnings are existing nullable warnings in Identity pages/helpers, unrelated to FIX-061 Razor markup.

### Relevant backend check

No backend behavior is expected to change. Relevant available chat link tests:

```powershell
dotnet test Portal.Tests/Portal.Tests.csproj --filter "ChatLink|FB006"
```

Focused backend run, 2026-07-07:

- Broad command `dotnet test Portal.Tests/Portal.Tests.csproj --no-restore -p:BuildProjectReferences=false --filter FullyQualifiedName~Portal.Tests.ChatLinks` produced 43 passed / 2 failed. The two failures were existing schema string expectations in `ChatLinkSchemaTests` (`https://chatby.link` seed text and `[DeletedUtc] DATETIME2(7) NULL` spacing) unrelated to this Razor-only UI change.
- Focused relevant command:
  `dotnet test Portal.Tests/Portal.Tests.csproj --no-restore -p:BuildProjectReferences=false --filter "FullyQualifiedName~ChatLinkValidationTests|FullyQualifiedName~ChatLinkAuthorizationTests|FullyQualifiedName~ChatLinkResolutionApiTests|FullyQualifiedName~LinkIdentifierGeneratorTests"`
- Result: passed, 28 passed / 0 failed.

### Post-fix UI regression

```powershell
dotnet test Portal.UiTests/Portal.UiTests.csproj --settings Portal.UiTests/portal-ui.local.runsettings --filter FullyQualifiedName~FIX_061_chat_link_password_switch
```

Expected after Razor markup change: pass.

Actual post-fix run, 2026-07-07:

- Command:
  `dotnet test Portal.UiTests/Portal.UiTests.csproj --no-restore -p:BuildProjectReferences=false --settings Portal.UiTests/portal-ui.local.runsettings --filter FullyQualifiedName~FIX_061_chat_link_password_switch`
- Result: passed, 1 passed / 0 failed.

### Alignment follow-up

Owner screenshot review, 2026-07-07: create-link row had `Password protected` label/switch shifted down relative to `Display name`, `Password`, and `Create`.

- Fix: removed `m-t-lg` from the password switch form groups and used `m-t-xs` on the switch itself so labels align with neighboring labels and the switch aligns with the input/control row.
- UI regression update: `FIX-061` Playwright test now asserts the create-row geometry: `Password protected` label aligns with `Display name`, the switch aligns with the input row, and the `Create` button remains aligned.
- Command:
  `dotnet test Portal.UiTests/Portal.UiTests.csproj --no-restore -p:BuildProjectReferences=false --settings Portal.UiTests/portal-ui.local.runsettings --filter FullyQualifiedName~FIX_061_chat_link_password_switch`
- Result: passed, 1 passed / 0 failed.
- Build command:
  `dotnet build Portal/Portal.csproj --no-restore -o C:\Users\ArtemOganesyan\AppData\Local\Temp\PortalFix061Build`
- Build result: passed, 37 existing nullable warnings / 0 errors.

## Verification notes

- Database checks: not applicable; `git diff --name-only -- Database` returned no files.
- `.env.example`: not applicable; `.env.example`/`Portal/.env.example` had no diff.
- Observability/security: no new server logs, no secrets/PII added; existing password validation remains server-side.
- Static checks: no direct `Chromium.LaunchAsync(...)` calls in FIX-061 UI test; no native `alert(` or `confirm(` in changed Links tab markup.
- Branch/commit: final commit on `FIX-061-chat-link-password-switch` with message `fix(FIX-061): chat link password switch`; commit hash is reported in the final response.
