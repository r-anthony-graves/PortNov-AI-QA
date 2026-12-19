# Tasks: FIX-030 Support chat session history

**Input data**: `specs/FIX-030-support-chat-session-history/spec.md`, `plan.md`  
**Preconditions**: dedicated branch `FIX-030-support-chat-session-history`

**Tests**: mandatory pre/post `Portal.UiTests` trace for navigation persistence.

## Phase 1: Setup

- [X] T001 Register `FIX-030` in `docs/Bug-Backlog.md`
- [X] T002 Create `specs/FIX-030-support-chat-session-history/spec.md`, `plan.md`, `tasks.md`, `quickstart.md`
- [X] T003 Update `.specify/feature.json` and `AGENTS.md` for current fix context

## Phase 2: Pre-Fix Evidence

- [X] T004 Add `Portal.UiTests/FIX-030-support-chat-session-history.cs` to reproduce lost support chat history after navigation
- [X] T005 Run pre-fix UI filter `FullyQualifiedName~FIX_030_support_chat_session_history` and record expected failure in quickstart

## Phase 3: Implementation

- [X] T006 Add authenticated user scoped storage key to `Portal/Views/Shared/_SupportChatWidget.cshtml`
- [X] T007 Update `Portal/wwwroot/js/script.js` to restore bounded transcript from `sessionStorage`
- [X] T008 Update `Portal/wwwroot/js/script.js` to save transcript after user/support message changes and keep restored history in `HistoryJson`
- [X] T009 Verify storage parse/access failures degrade silently and do not log transcript

## Phase 4: Verification

- [X] T010 Run post-fix UI filter `FullyQualifiedName~FIX_030_support_chat_session_history`
- [X] T011 Run `dotnet build Portal/Portal.csproj --no-restore`
- [X] T012 Optionally rerun adjacent support chat UI filters if change touches shared widget behavior
- [X] T013 Check feature-specific UI tests use `UiBrowserLauncher` and no direct `playwright.Chromium.LaunchAsync(...)`
- [X] T014 Record verification results and schema/config notes in quickstart

## Phase 5: Closeout

- [X] T015 Update Bug Backlog `FIX-030` to `[x]` after verification
- [X] T016 Stage only FIX-030 files and commit on `FIX-030-support-chat-session-history`
