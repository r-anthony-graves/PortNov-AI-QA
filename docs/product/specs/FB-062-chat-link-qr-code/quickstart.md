# Quickstart: FB-062 QR code for chat

## Implementation outline

1. Add QR generation package/reference to `Portal/Portal.csproj` (`QRCoder`) and keep restore/build scoped to app projects.
2. Add `IChatLinkQrCodeService` / `ChatLinkQrCodeService` in `Portal/Services/ChatLinks`.
3. Add transient QR modal/image view models under `Portal/Models/ChatLinks`.
4. Add read-only `ChatsController` GET actions:
   - `/Chats/{id}/Links/{linkId}/QrCode`
   - `/Chats/{id}/Links/{linkId}/QrCode/Image`
5. Add `_ChatLinkQrCodeModal.cshtml` and a modal host in `_LinksTab.cshtml`.
6. Add QR action button in the existing `Actions` cell, disabled for inactive/limit-reached links.
7. Add `Portal/wwwroot/js/chat-link-qr-code.js` and include it from `_EditorScripts.cshtml`.
8. Add backend tests in `Portal.Tests/ChatLinks/FB062_ChatLinkQrCodeTests.cs`.
9. Add UI tests in `Portal.UiTests/FB-062-chat-link-qr-code.cs` through `UiBrowserLauncher`.
10. After successful implementation checks, update only `FB-062` in `docs/Feature-Backlog.md` from `[ ]` to `[x]`.

## Local checks

Backend/app build:

```powershell
dotnet build Portal/Portal.csproj --no-restore
```

Focused backend tests:

```powershell
dotnet test Portal.Tests/Portal.Tests.csproj --filter FullyQualifiedName~FB062
```

UI readiness:

```powershell
Invoke-WebRequest -Uri http://localhost:64921/Chats -UseBasicParsing
```

If Portal is not running, start compose:

```powershell
docker compose -f Util/docker-compose.yml up --build -d
```

If Docker is unavailable in the current context, the verified local fallback is:

```powershell
$keysPath = Join-Path (Get-Location) '.verify-build/DataProtection-Keys'
New-Item -ItemType Directory -Force -Path $keysPath | Out-Null
$env:ASPNETCORE_URLS='http://localhost:64921'
$env:ASPNETCORE_ENVIRONMENT='Development'
$env:DataProtection__KeysPath=$keysPath
dotnet run --project Portal/Portal.csproj --no-launch-profile --no-restore
```

Run focused Playwright UI tests:

```powershell
dotnet test Portal.UiTests/Portal.UiTests.csproj --settings Portal.UiTests/portal-ui.local.runsettings --filter FullyQualifiedName~FB_062_chat_link_qr_code
```

If compose was started only for tests, stop it:

```powershell
docker compose -f Util/docker-compose.yml down
```

If the local fallback was used, stop the `dotnet run` process after the UI test.

## Verified implementation checks

The implementation was verified with:

```powershell
dotnet restore Portal/Portal.csproj
dotnet build Portal/Portal.csproj --no-restore
dotnet test Portal.Tests/Portal.Tests.csproj --filter FullyQualifiedName~FB062
dotnet test Portal.UiTests/Portal.UiTests.csproj --settings Portal.UiTests/portal-ui.local.runsettings --filter FullyQualifiedName~FB_062_chat_link_qr_code
git diff --name-only -- Database
rg "Chromium\\.LaunchAsync" Portal.UiTests/FB-062-chat-link-qr-code.cs
```

No feature blockers remain. In this run Docker Desktop was not available, so the UI test used the local fallback above.

## UI checks

- `Links` tab opens for saved template.
- Active link row shows QR action.
- Inactive and limit-reached link rows do not allow QR modal generation.
- QR action opens modal preview.
- Modal read-only URL equals row URL.
- QR image endpoint returns PNG and test decodes/checks exact payload where feasible; otherwise verify image response and modal URL contract.
- Copy-link notification uses Portal notification stack.
- Download PNG action points to authorized image endpoint.
- Desktop and mobile viewport do not show horizontal overflow or overlapping actions.

## Database checks

No `Database` project changes are expected.

Before closeout, verify:

```powershell
git diff --name-only -- Database
```

If Database files changed unexpectedly, return to spec/plan and use Visual Studio MSBuild with SSDT for `Database.sqlproj`/full-solution validation.

## Closeout

- Run applicable build/tests.
- Update `docs/Feature-Backlog.md` item `FB-062` to `[x]` only after successful implementation and checks.
- Include spec/plan/tasks/tests/source changes and the `FB-062` backlog closeout in the final commit.
