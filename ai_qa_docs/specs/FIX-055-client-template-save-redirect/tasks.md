# Tasks: FIX-055 Client notification template save redirects to 404

**Input**: `spec.md`, `plan.md`

## Phase 1: Reproduction

- [x] T001 Add `Portal.UiTests/FIX-055-client-template-save-redirect.cs` with a seeded saved Chat Template and email notification template.
- [x] T002 Run the new UI test pre-fix and record the observed failure or environment blocker in `quickstart.md`.

## Phase 2: Implementation

- [x] T003 Inspect `ChatsController` client notification template POST actions and route attributes.
- [x] T004 Bind Chat Template id and notification template id from route values in update/delete/default actions.
- [x] T005 Set the update view model ids from route values before calling the service.

## Phase 3: Verification

- [x] T006 Run the FIX UI test post-fix or record the local blocker if Portal/Playwright is unavailable.
- [x] T007 Run relevant `Portal.Tests` or `Portal` build checks.
- [x] T008 Update `quickstart.md` and close FIX-055 in `docs/Bug-Backlog.md` when checks are complete.
- [x] T009 Commit the FIX-055 changes on `FIX-055-client-template-save-redirect`.
