# Tasks: ChatWebApp bot opening message

**Input**: design documents from `specs/FIX-005-chatwebapp-bot-opening-message/`
**Prerequisites**: plan.md, spec.md, research.md, data-model.md, contracts/

## Phase 1: Setup

- [x] T001 Check `docs/Bug-Backlog.md` and assign `FIX-005`
- [x] T002 Create a `specs/FIX-005-chatwebapp-bot-opening-message/spec.md`
- [x] T003 Create plan/research/data-model/contracts/quickstart/tasks for FIX-005

## Phase 2: Foundational

- [x] T004 Confirm that routes, forms, auth and Database do not change
- [x] T005 Add pre-fix Playwright UI test to `Portal.UiTests/FIX-005-chatwebapp-bot-opening-message.cs`
- [x] T006 Perform pre-fix UI run and record the result in `quickstart.md`

## Phase 3: User Story 1 - User sees the bot's launch message

- [x] T007 Update `ChatWebApp/Services/ChatSessions/ChatSessionService.cs` to keep the new bot-initiated session as the first assistant message
- [x] T008 Check that reload does not create duplicate opening message
- [x] T009 Check that client-initiated sessions retain empty transcript behavior
- [x] T010 Check PII-safe logging without opening message
- [x] T010A Add the initial AI turn endpoint/client flow so that the bot asks the first question after the greeting.
- [x] T010B idempotency initial AI turn: reload/re-entry does not create a repeat question
- [x] T010C Transfer the initial AI turn from server-side page load to client-side streaming after the first render so that the page does not wait for LLM to load
- [x] T010D Remove the `Thinking...` text from the initial AI streaming bubble, saving the empty indicator
- [x] T010E Fix simple-mode completion detection so that `CompletionMessage` is created with `StructuredDataState.IsComplete=true`
- [x] T010F Transmit the completion message to the final SSE event and display it in ChatWebApp without reload

## Final Phase

- [x] T011 Run relevant backend/service tests, including initial AI question regression
- [x] T012 Launch `dotnet build ChatWebApp/ChatWebApp.csproj`
- [x] T013 Start post-fix UI test filter `FullyQualifiedName~FIX_005_chatwebapp_bot_opening_message`
- [x] T014 Update `quickstart.md` with actual pre/post results
- [x] T015 Update `docs/Bug-Backlog.md` status after checks or explicitly leave the blocker
