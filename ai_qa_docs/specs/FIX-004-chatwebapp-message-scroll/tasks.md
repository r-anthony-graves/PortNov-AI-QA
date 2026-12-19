# Tasks: ChatWebApp message scroll

**Input**: design documents from `specs/FIX-004-chatwebapp-message-scroll/`
**Prerequisites**: plan.md, spec.md, research.md, data-model.md, contracts/

## Phase 1: Setup

- [x] T001 Check `docs/Bug-Backlog.md` and assign `FIX-004`
- [x] T002 Create a `specs/FIX-004-chatwebapp-message-scroll/spec.md`
- [x] T003 Create plan/research/data-model/contracts/quickstart/tasks for FIX-004

## Phase 2: Foundational

- [x] T004 Confirm that routes, forms, auth and Database do not change
- [x] T005 Add pre-fix Playwright UI test to `Portal.UiTests/FIX-004-chatwebapp-message-scroll.cs`
- [x] T006 Perform pre-fix UI run and record the result in `quickstart.md`

## Phase 3: User Story 1 - Long Chat on Mobile

- [x] T007 Update `ChatWebApp/wwwroot/css/chat.css` so that only `.chat-transcript` has scroll
- [x] T008 Remove unnecessary top/bottom edge offsets on mobile and save desktop frame

## Phase 4: User Story 2 - WhatsApp-like bubbles

- [x] T009 Update bubble colors, shape and tails in `ChatWebApp/wwwroot/css/chat.css`
- [x] T010 Check attachment/status layout after bubble changes

## Final Phase

- [x] T011 Launch `dotnet build ChatWebApp/ChatWebApp.csproj`
- [x] T012 Start post-fix UI test filter `FullyQualifiedName~FIX_004_chatwebapp_message_scroll`
- [x] T013 Update `quickstart.md` with actual pre/post results
- [x] T014 Update `docs/Bug-Backlog.md` status after checks or explicitly leave the blocker
