# Tasks: FIX-034 Support chat debug clear

**Input data**: `specs/FIX-034-support-chat-debug-clear/spec.md`, `plan.md`
**Preconditions**: dedicated branch `FIX-034-support-chat-debug-clear`

**Tests**: UI clear-history regression plus backend prompt/sanitizer diagnostics tests.

## Phase 1: Setup

- [X] T001 Create dedicated branch `FIX-034-support-chat-debug-clear`
- [X] T002 Register `FIX-034` in `docs/Bug-Backlog.md`
- [X] T003 Create `spec.md`, `plan.md`, `tasks.md`, `quickstart.md`
- [X] T004 Update `.specify/feature.json` and `AGENTS.md`

## Phase 2: Pre-Fix Evidence

- [X] T005 Add pre-fix UI diagnostic in `Portal.UiTests/FIX-034-support-chat-debug-clear.cs`
- [X] T006 Run pre-fix UI filter and record expected failure in quickstart

## Phase 3: Implementation

- [X] T007 Add Debug Panel `Clear chat history` button in `Portal/Views/Shared/Components/ServiceDebugPanel/Default.cshtml`
- [X] T008 Expose support-chat client clear-history API in `Portal/wwwroot/js/script.js`
- [X] T009 Wire Debug Panel button to confirmation dialog and notification stack
- [X] T010 Adjust Debug Panel action CSS for compact desktop/mobile layout
- [X] T011 Remove temporary broad secret-disclosure refusal sentence from `SupportChatPromptBuilder`
- [X] T012 Add backend tests for prompt relaxation and preserved sanitizer/debug no-secret behavior

## Phase 4: Verification

- [X] T013 Run backend filter `FullyQualifiedName~FB046|FullyQualifiedName~FIX034|FullyQualifiedName~FIX033`
- [X] T014 Run post-fix UI filter `FullyQualifiedName~FIX_034_support_chat_debug_clear`
- [X] T015 Run `dotnet build Portal/Portal.csproj --no-restore`
- [X] T016 Verify tracked files contain no real secrets/API keys
- [X] T017 Check UI test uses `UiBrowserLauncher` and no direct `Chromium.LaunchAsync`
- [X] T018 Record verification results and schema/config notes in quickstart

## Phase 5: Closeout

- [X] T019 Update Bug Backlog `FIX-034` to `[x]` after verification
- [X] T020 Stage only FIX-034 tracked files and commit on `FIX-034-support-chat-debug-clear`
