# FIX-087 Pro Message Limit Seed

**Input data**: `specs/FIX-087-pro-message-limit-seed/spec.md`, `plan.md`

- [x] T001 Create a dedicated branch `FIX-087-pro-message-limit-seed`.
- [x] T002 Add a `FIX-087` entry to `docs/Bug-Backlog.md`.
- [x] T003 Create `spec.md`, `plan.md`, `quickstart.md` and `tasks.md`.
- [x] T004 Add a focused Playwright diagnostic `Portal.UiTests/FIX-087-pro-message-limit-seed.cs` that checks for `Pro` Subscription card monthly messages.
- [x] T005 Run pre-fix UI diagnostic and write the expected fail to `quickstart.md`.
- [x] T006 UI-test seed helpers so they do not overwrite canonical `Pro.MonthlyMessages`.
- [x] T007 Add backend/source guard test that fails if UI tests reintroduce `Pro.MonthlyMessages = 50`.
- [x] T008 Follow local DB cleanup: align Free/Pro/Business limits to BRD and remove non-canonical test tariff rows with related objects.
- [x] T009 Start focused backend/source tests.
- [x] T010 Start post-fix focused UI diagnostic.
- [x] T011 Launch Portal build and no-schema/no-env/browser-launch checks.
- [x] T012 Close `FIX-087` in Bug Backlog after checks.
- [x] T013 Stage only FIX-087 files and commit `fix(FIX-087): protect pro message limit seed`.
