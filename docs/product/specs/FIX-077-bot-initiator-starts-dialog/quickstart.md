# Quickstart: FIX-077 Bot initiator starts dialog

## Pre-Fix UI Evidence

Result: expected fail captured before production changes.

Command:

```powershell
dotnet test Portal.UiTests/Portal.UiTests.csproj --settings Portal.UiTests/portal-ui.local.runsettings --filter FullyQualifiedName~FIX_077_bot_initiator_starts_dialog
```

Observed pre-fix result:

```text
Failed: 1, Passed: 0, Total: 1
Bot-initiated chat without Opening message must emit an initial-question stream URL on first render.
```

## Post-Fix Evidence

Command:

```powershell
dotnet test Portal.UiTests/Portal.UiTests.csproj --settings Portal.UiTests/portal-ui.local.runsettings --filter "FullyQualifiedName~FIX_077_bot_initiator_starts_dialog"
```

Observed post-fix result:

```text
Passed! - Failed: 0, Passed: 1, Skipped: 0, Total: 1
```

## Backend Checks

Command:

```powershell
dotnet test Portal.Tests/Portal.Tests.csproj --filter "FullyQualifiedName~ChatSessionEntryTests|FullyQualifiedName~ChatOrchestrationStreamingTests"
```

Observed result:

```text
Passed! - Failed: 0, Passed: 19, Skipped: 0, Total: 19
```

## Build And Static Checks

Commands:

```powershell
docker compose -f Util/docker-compose.yml up --build -d
Invoke-WebRequest -UseBasicParsing http://localhost:64921/Chats | Select-Object -ExpandProperty StatusCode
git diff -- Database
```

Observed result:

```text
Portal/ChatWebApp compose release build and publish succeeded.
/Chats readiness returned 200.
Database diff is empty.
```

## Closeout

- Branch: `FIX-077-bot-initiator-starts-dialog`
- Commit message: `fix(FIX-077): bot initiator starts dialog`
