# FIX-035 Support chat disable page context

**Input data**: `specs/FIX-035-support-chat-disable-page-context/spec.md`, `plan.md`
**Preconditions**: dedicated branch `FIX-035-support-chat-disable-page-context`

**Tests**: UI Debug Panel provider-context trace plus backend provider request shape tests.

## Phase 1: Setup

- [X] T001 Create dedicated branch `FIX-035-support-chat-disable-page-context`
- [X] T002 Register `FIX-035` in `docs/Bug-Backlog.md`
- [X] T003 Create `spec.md`, `plan.md`, `tasks.md`, `quickstart.md`
- [X] T004 Update `.specify/feature.json` and `AGENTS.md`

## Phase 2: Pre-Fix Evidence

- [X] T005 Add pre-fix UI diagnostic in `Portal.UiTests/FIX-035-support-chat-disable-page-context.cs`
- [X] T006 Run pre-fix UI filter and record expected failure in quickstart

## Phase 3: Implementation

- [X] T007 Omit current-page system message in `SupportChatStreamingService.BuildProviderRequest`
- [X] T008 Omit top-level `current_page` from serialized provider request
- [X] T009 Update support system prompt to stop referencing `current_page HTML context`
- [X] T010 Add Debug Panel request/completion/failure flags for provider page-context disabled state
- [X] T011 Update backend tests for request shape, prompt and diagnostics
- [X] T012 Update adjacent UI/backend tests whose old assertions expected provider page context

## Phase 4: Verification

- [X] T013 Run backend filter `FullyQualifiedName~FB046|FullyQualifiedName~FIX035|FullyQualifiedName~FIX033|FullyQualifiedName~FIX034`
- [X] T014 Run post-fix UI filter `FullyQualifiedName~FIX_035_support_chat_disable_page_context`
- [X] T015 Run `dotnet build Portal/Portal.csproj --no-restore`
- [X] T016 Verify tracked files contain no real secrets/API keys
- [X] T017 Check UI test uses `UiBrowserLauncher` and no direct `Chromium.LaunchAsync`
- [X] T018 Record verification results and schema/config notes in quickstart

## Phase 5: Closeout

- [X] T019 Update Bug Backlog `FIX-035` to `[x]` after verification
- [X] T020 Stage only FIX-035 tracked files and commit on `FIX-035-support-chat-disable-page-context`
