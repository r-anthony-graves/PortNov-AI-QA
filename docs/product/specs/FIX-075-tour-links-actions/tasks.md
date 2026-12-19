# FIX-075 Tour tip action row and compact Links URL actions

**Input data**: `specs/FIX-075-tour-links-actions/spec.md`, `plan.md`

- [x] T001 Create a dedicated branch `FIX-075-tour-links-actions`.
- [x] T002 Add a `FIX-075` entry to `docs/Bug-Backlog.md`.
- [x] T003 Create `spec.md`, `plan.md`, `quickstart.md` and `tasks.md`.
- [x] T004 Add a focused Playwright diagnostic `Portal.UiTests/FIX-075-tour-links-actions.cs`.
- [x] T005 Run pre-fix UI diagnostic and write the expected fail to `quickstart.md`.
- [x] T006 Modify tour template/CSS: multi-step `Prev OK Next` in one row, single-step centered `OK`.
- [x] T007 Modify Links tab markup: keep readonly URL input, copy button and add icon-only open action; remove duplicate standalone URL link.
- [x] T008 Update adjacent UI tests for changed tour/link contract.
- [x] T009 Start post-fix focused UI diagnostic and related relevant tests.
- [x] T010 Launch Portal build and no-schema/no-env checks.
- [x] T011 Close `FIX-075` in Bug Backlog after checks.
- [x] T012 Stage only FIX-075 files and commit `fix(FIX-075): tour links actions`.
