# Tasks: FIX-033 Support chat debug panel diagnostics

**Input data**: `specs/FIX-033-support-chat-debug-panel/spec.md`, `plan.md`
**Preconditions**: dedicated branch `FIX-033-support-chat-debug-panel`

**Tests**: backend diagnostics tests plus nearest `/Chats` + Debug Panel UI trace.

## Phase 1: Setup

- [X] T001 Create dedicated branch `FIX-033-support-chat-debug-panel`
- [X] T002 Register `FIX-033` in `docs/Bug-Backlog.md`
- [X] T003 Create `spec.md`, `plan.md`, `tasks.md`, `quickstart.md`
- [X] T004 Update `.specify/feature.json` and `AGENTS.md`

## Phase 2: Pre-Fix Evidence

- [X] T005 Add pre-fix UI diagnostic in `Portal.UiTests/FIX-033-support-chat-debug-panel.cs`
- [X] T006 Run pre-fix UI filter and record expected failure in quickstart

## Phase 3: Implementation

- [X] T007 Add safe API key source metadata to `Portal/Services/SupportChat/BotOptions.cs` and resolver
- [X] T008 Inject `IServiceDebugMessageSink` into `SupportChatStreamingService`
- [X] T009 Emit sanitized request-accepted and request-prepared Debug Panel messages
- [X] T010 Emit sanitized completion, missing configuration, provider failure, interrupted and empty response Debug Panel messages
- [X] T011 Add backend diagnostics/no-secret tests in `Portal.Tests/SupportChat`

## Phase 4: Verification

- [X] T012 Run backend filter `FullyQualifiedName~FB038|FullyQualifiedName~FB046|FullyQualifiedName~FIX033|FullyQualifiedName~LiteLlmConfigurationTests`
- [X] T013 Run post-fix UI filter `FullyQualifiedName~FIX_033_support_chat_debug_panel`
- [X] T014 Run `dotnet build Portal/Portal.csproj --no-restore`
- [X] T015 Verify tracked files contain no real secrets/API keys
- [X] T016 Check UI test uses `UiBrowserLauncher` and no direct `Chromium.LaunchAsync`
- [X] T017 Record verification results and schema/config notes in quickstart

## Phase 5: Closeout

- [X] T018 Update Bug Backlog `FIX-033` to `[x]` after verification
- [X] T019 Stage only FIX-033 tracked files and commit on `FIX-033-support-chat-debug-panel`
