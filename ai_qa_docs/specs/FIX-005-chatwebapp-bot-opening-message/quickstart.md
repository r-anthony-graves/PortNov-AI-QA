# Quickstart: ChatWebApp bot opening message

## Pre-fix UI evidence

- Date: 2026-05-12
- Command:
  `dotnet test Portal.UiTests/Portal.UiTests.csproj --settings Portal.UiTests/portal-ui.local.runsettings --filter FullyQualifiedName~FIX_005_chatwebapp_bot_opening_message`
- Expected before fix: failing diagnostic because the configured opening message is not visible on first ChatWebApp render and is not persisted as a `ChatMessage`.
- Result: failed as expected. Assertion: `Bot opening message was not visible on first entry.`
- Artifacts:
  - `Portal.UiTests/TestResults/FIX-005-chatwebapp-bot-opening-message/20260512-052312-ClientInitiatedChat_KeepsEmptyTranscriptPrompt`
  - `Portal.UiTests/TestResults/FIX-005-chatwebapp-bot-opening-message/20260512-052324-BotInitiatedChat_ShowsOpeningMessageOnFirstEntryAndDoesNotDuplicateOnReload`

## Post-fix checks

- Date: 2026-05-12
- `dotnet build ChatWebApp/ChatWebApp.csproj` - passed.
- `docker compose -f Util/docker-compose.yml up --build -d` - passed for refreshed Portal/ChatWebApp images; existing Portal nullable warnings only.
- `dotnet test Portal.Tests/Portal.Tests.csproj --filter "FullyQualifiedName~ChatSessionEntryTests|FullyQualifiedName~ChatSessionServiceTests"` - passed, 13/13; existing test-project nullable warnings only.
- `dotnet test Portal.UiTests/Portal.UiTests.csproj --settings Portal.UiTests/portal-ui.local.runsettings --filter FullyQualifiedName~FIX_005_chatwebapp_bot_opening_message` - passed, 2/2.
- Follow-up initial-question refinement, 2026-05-12:
  - `dotnet build ChatWebApp/ChatWebApp.csproj` - passed; existing Portal nullable warnings only.
  - `dotnet test Portal.Tests/Portal.Tests.csproj --filter "FullyQualifiedName~ChatOrchestrationStreamingTests|FullyQualifiedName~ChatSessionEntryTests|FullyQualifiedName~ChatSessionServiceTests"` - passed, 17/17; existing test-project nullable warnings only.
  - `dotnet test Portal.UiTests/Portal.UiTests.csproj --settings Portal.UiTests/portal-ui.local.runsettings --filter FullyQualifiedName~FIX_005_chatwebapp_bot_opening_message` - passed, 2/2.
- Non-blocking initial-question refinement, 2026-05-12:
  - `dotnet build ChatWebApp/ChatWebApp.csproj` - passed.
  - `dotnet test Portal.Tests/Portal.Tests.csproj --filter "FullyQualifiedName~ChatOrchestrationStreamingTests|FullyQualifiedName~ChatSessionEntryTests|FullyQualifiedName~ChatSessionServiceTests"` - passed, 17/17; existing test-project nullable warnings only.
  - `dotnet test Portal.UiTests/Portal.UiTests.csproj --settings Portal.UiTests/portal-ui.local.runsettings --filter FullyQualifiedName~FIX_005_chatwebapp_bot_opening_message` - passed, 2/2.
  - UX note: ChatWebApp no longer waits for LLM during `OnGet`/password POST; opening message renders immediately and initial question streams through `?handler=InitialQuestionStream` with an empty assistant streaming bubble.
- Completion-message refinement, 2026-05-12:
  - `dotnet test Portal.Tests/Portal.Tests.csproj --filter "FullyQualifiedName~CompletionDetectionTests|FullyQualifiedName~ChatOrchestrationSimpleModeTests|FullyQualifiedName~ChatOrchestrationStreamingTests"` - passed, 11/11; existing nullable warnings only.
  - `docker compose -f Util/docker-compose.yml up --build -d` - passed for refreshed Portal/ChatWebApp images; existing Portal nullable warnings only.
  - `dotnet test Portal.UiTests/Portal.UiTests.csproj --settings Portal.UiTests/portal-ui.local.runsettings --filter "FullyQualifiedName~FIX_005_chatwebapp_bot_opening_message"` - passed, 3/3.
  - `docker compose -f Util/docker-compose.yml down` - completed after UI verification.
- Post-fix artifacts:
  - `Portal.UiTests/TestResults/FIX-005-chatwebapp-bot-opening-message/20260512-052603-ClientInitiatedChat_KeepsEmptyTranscriptPrompt`
  - `Portal.UiTests/TestResults/FIX-005-chatwebapp-bot-opening-message/20260512-052614-BotInitiatedChat_ShowsOpeningMessageOnFirstEntryAndDoesNotDuplicateOnReload`
  - Latest completion-message UI artifacts are under `Portal.UiTests/TestResults/FIX-005-chatwebapp-bot-opening-message/` for the 3/3 run.

## Environment

1. Check `http://localhost:64921/Chats`.
2. If Portal/ChatWebApp are not running, use `docker compose -f Util/docker-compose.yml up --build -d`.
3. Use `CHATWEBAPP_UI_BASE_URL` when ChatWebApp is not at `http://localhost:2515`.
4. Stop compose only if this workflow started it.

## Database and config

- Database schema changes: not applicable.
- `.env.example` changes: not applicable.
