# Tasks: FIX-036 Support chat semantic page context

**Input data**: `specs/FIX-036-support-chat-semantic-page-context/spec.md`, `plan.md`
**Preconditions**: dedicated branch `FIX-036-support-chat-semantic-page-context`

**Tests**: UI Debug Panel provider payload trace plus backend provider request/semantic snapshot tests.

## Phase 1: Setup

- [X] T001 Create dedicated branch `FIX-036-support-chat-semantic-page-context`
- [X] T002 Register `FIX-036` in `docs/Bug-Backlog.md`
- [X] T003 Create `spec.md`, `plan.md`, `tasks.md`, `quickstart.md`
- [X] T004 Update `.specify/feature.json` and `AGENTS.md`

## Phase 2: Pre-Fix Evidence

- [X] T005 Add pre-fix UI diagnostic in `Portal.UiTests/FIX-036-support-chat-semantic-page-context.cs`
- [X] T006 Run pre-fix UI filter and record expected failure in quickstart

## Phase 3: Implementation

- [X] T007 Build client-side semantic page snapshot in `Portal/wwwroot/js/script.js`
- [X] T008 Send semantic current-page system block in `SupportChatStreamingService.BuildProviderRequest`
- [X] T009 Keep top-level `current_page` omitted from provider payload
- [X] T010 Add Debug Panel outgoing/incoming provider message details
- [X] T011 Adjust Debug Panel detail storage/rendering for bounded multiline payload snippets
- [X] T012 Update backend tests for semantic snapshot, request shape, diagnostics and Debug Panel detail cap
- [X] T013 Update adjacent UI/backend tests whose old assertions expected disabled provider page context

## Phase 4: Verification

- [X] T014 Run backend filter `FullyQualifiedName~FB046|FullyQualifiedName~FIX036|FullyQualifiedName~FIX035|FullyQualifiedName~FIX033|FullyQualifiedName~FB038`
- [X] T015 Run post-fix UI filter `FullyQualifiedName~FIX_036_support_chat_semantic_page_context`
- [X] T016 Run `dotnet build Portal/Portal.csproj --no-restore`
- [X] T017 Verify tracked files contain no real secrets/API keys
- [X] T018 Check UI test uses `UiBrowserLauncher` and no direct `Chromium.LaunchAsync`
- [X] T019 Record verification results and schema/config notes in quickstart

## Phase 5: Closeout

- [X] T020 Update Bug Backlog `FIX-036` to `[x]` after verification
- [X] T021 Stage only FIX-036 tracked files and commit on `FIX-036-support-chat-semantic-page-context`
