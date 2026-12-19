# FIX-077 Bot initiator starts dialog

**Input data**: `spec.md`, `plan.md`  
**Preconditions**: dedicated branch `FIX-077-bot-initiator-starts-dialog`

## Phase 1: Setup

- [x] T001 Create dedicated branch `FIX-077-bot-initiator-starts-dialog` before file changes.
- [x] T002 Add Bug Backlog entry `FIX-077` to `docs/Bug-Backlog.md`.
- [x] T003 Create `spec.md`, `plan.md`, `tasks.md`, `quickstart.md`.

## Phase 2: Pre-Fix Evidence

- [x] T004 Add `Portal.UiTests/FIX-077-bot-initiator-starts-dialog.cs` before production changes.
- [x] T005 Run pre-fix UI filter `FullyQualifiedName~FIX_077_bot_initiator_starts_dialog` and record expected fail in `quickstart.md`.

## Phase 3: Implementation

- [x] T006 Add initial-question pending contract to `Portal/Models/ChatSessions/ChatSessionContracts.cs`, `ChatWebApp/Models/ChatPageViewModels.cs`, and `ChatWebApp/Pages/Link.cshtml.cs`.
- [x] T007 Update `ChatWebApp/Services/ChatSessions/ChatSessionService.cs` so Bot without Opening message returns initial-question pending for fresh/eligible sessions.
- [x] T008 Update `ChatWebApp/Pages/Link.cshtml` so the empty client-start prompt is not rendered while Bot initial question is pending.
- [x] T009 Update `Portal/Services/ChatAi/ChatPromptBuilder.cs` and `ChatOrchestrationService.cs` so initial question can stream without opening message.

## Phase 4: Tests

- [x] T010 Add/update focused backend tests in `Portal.Tests/ChatSessions/ChatSessionEntryTests.cs` and `Portal.Tests/ChatAi/ChatOrchestrationStreamingTests.cs`.
- [x] T011 Run focused backend tests and record results in `quickstart.md`.
- [x] T012 Run post-fix UI filter and record pass in `quickstart.md`.
- [x] T013 Run relevant app builds and no Database/env checks.

## Phase 5: Closeout

- [x] T014 Update `docs/Bug-Backlog.md` item `FIX-077` to closed only after checks.
- [x] T015 Stage only FIX-077 files and commit `fix(FIX-077): bot initiator starts dialog`.
