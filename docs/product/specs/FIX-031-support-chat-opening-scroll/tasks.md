# FIX-031 Support chat opening message and scroll

**Input data**: `specs/FIX-031-support-chat-opening-scroll/spec.md`, `plan.md`
**Preconditions**: dedicated branch `FIX-031-support-chat-opening-scroll`

**Tests**: mandatory pre/post `Portal.UiTests` trace for opening message and bottom-scroll behavior.

## Phase 1: Setup

- [X] T001 Register `FIX-031` in `docs/Bug-Backlog.md`
- [X] T002 Create `specs/FIX-031-support-chat-opening-scroll/spec.md`, `plan.md`, `tasks.md`, `quickstart.md`
- [X] T003 Update `.specify/feature.json` and `AGENTS.md` for current fix context

## Phase 2: Pre-Fix Evidence

- [X] T004 Add `Portal.UiTests/FIX-031-support-chat-opening-scroll.cs` to reproduce missing opening guidance and assert bottom-scroll diagnostics
- [X] T005 Run pre-fix UI filter `FullyQualifiedName~FIX_031_support_chat_opening_scroll` and record expected failure in quickstart

## Phase 3: Implementation

- [X] T006 Add exact opening support message in `Portal/wwwroot/js/script.js` for empty chat state
- [X] T007 Exclude the opening message from `sessionStorage` and `HistoryJson`
- [X] T008 Centralize and apply bottom-scroll behavior on open, restore, append and streaming token updates
- [X] T009 Update adjacent support chat UI tests for the new local opening message behavior

## Phase 4: Verification

- [X] T010 Run post-fix UI filter `FullyQualifiedName~FIX_031_support_chat_opening_scroll`
- [X] T011 Run adjacent UI filters `FB_045_support_chat_widget|FB_046_support_chat_rag|FIX_030_support_chat_session_history`
- [X] T012 Run `dotnet build Portal/Portal.csproj --no-restore`
- [X] T013 Check feature-specific UI tests use `UiBrowserLauncher` and no direct `playwright.Chromium.LaunchAsync(...)`
- [X] T014 Record verification results and schema/config notes in quickstart

## Phase 5: Closeout

- [X] T015 Update Bug Backlog `FIX-031` to `[x]` after verification
- [X] T016 Stage only FIX-031 files and commit on `FIX-031-support-chat-opening-scroll`
