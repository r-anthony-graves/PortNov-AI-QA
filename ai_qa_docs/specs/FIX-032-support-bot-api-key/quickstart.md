# Quickstart: FIX-032 Support bot API key override

## Verification Commands

```powershell
dotnet test Portal.Tests/Portal.Tests.csproj --filter FullyQualifiedName~LiteLlmConfigurationTests
dotnet test Portal.UiTests/Portal.UiTests.csproj --settings Portal.UiTests/portal-ui.local.runsettings --filter FullyQualifiedName~FIX_032_support_bot_api_key
dotnet build Portal/Portal.csproj --no-restore
```

For browser-backed UI checks:

1. Check `http://localhost:64921/Chats`.
2. If unavailable, run `docker compose -f Util/docker-compose.yml up --build -d`.
3. Stop compose if it was started only for tests.

## Expected Client State

- `Bot__ApiKey` is optional and secret.
- Support bot uses `Bot__ApiKey` when present.
- Support bot falls back to `LiteLlm__ApiKey` when `Bot__ApiKey` is absent or blank.
- General LiteLLM flows keep using `LiteLlm__ApiKey`.
- Tracked env examples contain only placeholders; ignored local env files may contain real runtime values.

## Actual Results

- Pre-fix backend reproduction: `dotnet test Portal.Tests/Portal.Tests.csproj --filter FullyQualifiedName~LiteLlmConfigurationTests` failed as expected; `SupportBotResolver_PrefersBotApiKeyOverLiteLlmApiKey` resolved `test-litellm-key` instead of `test-support-bot-key`.
- Pre-fix nearest UI diagnostic: passed, 1/1, after confirming `http://localhost:64921/Chats` returned HTTP 200.
- Post-fix backend regression: passed, 11/11, `dotnet test Portal.Tests/Portal.Tests.csproj --filter "FullyQualifiedName~LiteLlmConfigurationTests|FullyQualifiedName~EnvConfigurationTests"`; sandbox required escalation to read user `NuGet.Config`.
- Post-fix nearest UI diagnostic: passed, 1/1, `dotnet test Portal.UiTests/Portal.UiTests.csproj --settings Portal.UiTests/portal-ui.local.runsettings --filter FullyQualifiedName~FIX_032_support_bot_api_key`.
- Build: passed, `dotnet build Portal/Portal.csproj --no-restore`, 0 warnings, 0 errors.
- No-secret check: passed; precise tracked scan `rg -n "sk-[A-Za-z0-9_=-]{8,}" ...` returned no matches. Broad `sk-` scan only matched test/assertion text and spec criteria, not values.
- UI test launcher check: passed; `Portal.UiTests/FIX-032-support-bot-api-key.cs` uses `UiBrowserLauncher.LaunchAsync` and has no direct `Chromium.LaunchAsync`.
- Schema/config: no Database or EF model changes; config-only runtime secret split. Tracked env examples updated with placeholders only.
- Local ignored env: `Bot__ApiKey` is set in `Portal/.env` and `Util/.env.portal` without changing `LiteLlm__ApiKey`; real values are not committed or printed.
- Branch/commit: dedicated branch `FIX-032-support-bot-api-key`; final commit message `fix(FIX-032): support-bot-api-key`.
