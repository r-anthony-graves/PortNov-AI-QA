# Tasks: FIX-029 Current page system message

**Input data**: `specs/FIX-029-current-page-system-message/spec.md`, `plan.md`  
**Preconditions**: dedicated branch `FIX-029-current-page-system-message`

**Tests**: mandatory pre/post `Portal.UiTests` diagnostic plus backend provider-payload regression.

## Phase 1: Setup

- [X] T001 Register `FIX-029` in `docs/Bug-Backlog.md`
- [X] T002 Create `specs/FIX-029-current-page-system-message/spec.md`, `plan.md`, `tasks.md`, `quickstart.md`
- [X] T003 Update `.specify/feature.json` and `AGENTS.md` for current fix context

## Phase 2: Pre-Fix Evidence

- [X] T004 Add `Portal.UiTests/FIX-029-current-page-system-message.cs` with nearest browser diagnostic for support chat `CurrentPage`
- [X] T005 Run pre-fix UI filter `FullyQualifiedName~FIX_029_current_page_system_message` and record diagnostic result in quickstart

## Phase 3: Implementation

- [X] T006 Add backend regression in `Portal.Tests/SupportChat/FB046_SupportChatRagTests.cs` for current page `system` message order/content
- [X] T007 Update `Portal/Services/SupportChat/SupportChatStreamingService.cs` to add current page as untrusted `system` block in provider `messages`
- [X] T008 Preserve top-level `current_page`, RAG tool shape, bounded history and sanitized logging behavior

## Phase 4: Verification

- [X] T009 Run focused backend tests for `FIX029|FB046|SupportChat`
- [X] T010 Run `dotnet build Portal/Portal.csproj --no-restore`
- [X] T011 Rerun post-fix UI filter `FullyQualifiedName~FIX_029_current_page_system_message`
- [X] T012 Check feature-specific UI tests use `UiBrowserLauncher` and no direct `playwright.Chromium.LaunchAsync(...)`
- [X] T013 Record verification results and schema/config notes in quickstart

## Phase 5: Closeout

- [X] T014 Update Bug Backlog `FIX-029` to `[x]` after verification
- [X] T015 Stage only FIX-029 files and commit on `FIX-029-current-page-system-message`
