# Tasks: Runtime email event notification delivery

**Input**: design documents from `specs/FIX-011-event-email-runtime-delivery/`
**Prerequisites**: plan.md, spec.md, quickstart.md

## Phase 1: Setup

- [x] T001 Check `docs/Bug-Backlog.md` and assign `FIX-011`
- [x] T002 Create a dedicated branch `FIX-011-event-email-runtime-delivery` before changes
- [x] T003 Create `specs/FIX-011-event-email-runtime-delivery/spec.md`, `plan.md`, `quickstart.md`, `tasks.md`

## Phase 2: Foundational

- [x] T004 Confirm that Database schema/config does not change
- [x] T005 Add pre-fix Playwright/UI diagnostic test to `Portal.UiTests/FIX-011-event-email-runtime-delivery.cs`
- [x] T006 Perform pre-fix UI run and record the result in `quickstart.md`

## Phase 3: User Story 1 - Runtime events send email notifications

- [x] T007 Add backend regression tests for Portal realtime -> FB-012 event source dispatch to `Portal.Tests/ChatSessions/ChatSessionRealtimeAttachmentTests.cs` or a separate FIX-011 file
- [x] T008 Connect `IChatEventSource` to `Portal/Services/ChatSessions/ChatSessionRealtimeEventService.cs`
- [x] T009 Dispatch `ChatStarted` with accepted `SessionStarted` internal notification
- [x] T010 Dispatch `AttachmentUploaded` with accepted `ClientAttachmentUploaded` internal notification after attachment availability check
- [x] T011 Remove direct ChatWebApp-side event-email dispatch from `ChatWebApp/Services/ChatSessions/ChatSessionService.cs`
- [x] T012 Remove direct attachment event-email from `Portal/Services/Attachments/ChatSessionAttachmentService.cs`
- [x] T013 Check best-effort logging without email/PII

## Final Phase

- [x] T014 Launch `dotnet build Portal/Portal.csproj`
- [x] T015 Run backend regression 'dotnet test Portal.Tests/Portal.Tests.csproj --filter "FB012"|FIX011|FB026"`
- [x] T016 Start post-fix UI test filter `FullyQualifiedName~FIX_011_event_email_runtime_delivery`
- [x] T017 Update `quickstart.md` with actual pre/post results
- [x] T018 Update `docs/Bug-Backlog.md` status after checks or explicitly leave the blocker
- [x] T019 Verify that the FIX-011 UI test uses `UiBrowserLauncher` and does not call `Chromium.LaunchAsync(...)` directly
- [x] T020 schema/config not applicable and no new secrets
- [x] T021 Stage only FIX-011 files and create final commit on `FIX-011-event-email-runtime-delivery`
