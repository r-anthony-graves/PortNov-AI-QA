# Tasks: FIX-070 Support ticket requires description

**Input data**: `specs/FIX-070-support-ticket-requires-description/spec.md`, `plan.md`
**Preconditions**: dedicated branch `FIX-070-support-ticket-requires-description`

## Phase 1: Setup

- [x] T001 Create a dedicated branch `FIX-070-support-ticket-requires-description` before changing the Bug Backlog/spec/tests/production- code.
- [x] T002 Add a `FIX-070` entry to `docs/Bug-Backlog.md`.
- [x] T003 Create `specs/FIX-070-support-ticket-requires-description/spec.md`, `plan.md`, `tasks.md`, `quickstart.md`.

## Phase 2: Pre-fix UI reproduction

- [x] T004 Add `Portal.UiTests/FIX-070-support-ticket-requires-description.cs` via `UiBrowserLauncher`.
- [x] T005 Check readiness `http://localhost:64921/Chats`; if necessary, raise compose or documented local fallback.
- [x] T006 Run pre-fix UI filter `FullyQualifiedName~FIX_070_support_ticket_requires_description` and record expected fail/diagnostic in `quickstart.md`.

## Phase 3: Implementation

- [x] T007 Add focused backend regression for new ticket intent after non-ticket history in `Portal.Tests/SupportChat/FB066_SupportTicketIntentTests.cs`.
- [x] T008 Correct new-draft extraction boundary in `Portal/Services/SupportChat/SupportChatStreamingService.cs` or adjacent support-ticket service without changing existing draft multi-turn behavior.
- [x] T009 Confirm all-fields-in-one-message and non-ticket RAG regressions remain covered.
- [x] T010 Check observability/no PII: no raw problem/contact values added to logs or debug panel.

## Phase 4: Verification

T011 Run focused backend tests `dotnet test Portal.Tests/Portal.Tests.csproj --no-restore --filter "FB066"|FIX070"`.
- [x] T012 Launch `dotnet build Portal/Portal.csproj --no-restore --output TestResults/FIX-070-build/out`.
- [x] T013 Run post-fix UI filter `FullyQualifiedName~FIX_070_support_ticket_requires_description` and record pass in `quickstart.md`.
- [x] T014 Check browser launch contract scan for direct `Chromium.LaunchAsync` in the new test.
- [x] T015 Confirm no Database/env-template changes.
- [x] T016 Check out `git diff --check`.

## Phase 5: Closeout

- [x] T017 `docs/Bug-Backlog.md` `FIX-070` to `[x]` with final evidence after checks.
- [x] T018 Stage only FIX-070 files and create final commit `fix(FIX-070): support ticket requires description`.
