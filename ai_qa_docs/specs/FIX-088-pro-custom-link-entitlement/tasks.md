# FIX-088 Pro Custom Link Entitlement

**Input data**: `specs/FIX-088-pro-custom-link-entitlement/spec.md`, `plan.md`

- [x] T001 Create a dedicated branch `FIX-088-pro-custom-link-entitlement`.
- [x] T002 Add a `FIX-088` entry to `docs/Bug-Backlog.md`.
- [x] T003 Create `spec.md`, `plan.md`, `quickstart.md` and `tasks.md`.
- [x] T004 Add a focused Playwright diagnostic `Portal.UiTests/FIX-088-pro-custom-link-entitlement.cs`.
- [x] T005 Run pre-fix UI diagnostic and write the expected fail to `quickstart.md`.
- [x] T006 `ChatLinkService` so only canonical `CustomLink` grants entitlement.
- [x] T007 Backend tests for Pro legacy plural rejection and Business canonical allow.
- [x] T008 Do local DB cleanup for active ZZXPH0ZZ/ZZXPH1ZZ rows.
- [x] T009 Start focused backend tests.
- [x] T010 Start post-fix UI diagnostic.
- [x] T011 Launch Portal build and no-schema/no-env checks.
- [x] T012 Close `FIX-088` in Bug Backlog after checks.
- [x] T013 Stage only FIX-088 files and commit `fix(FIX-088): restrict custom links to business`.
