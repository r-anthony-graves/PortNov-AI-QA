# Tasks: FIX-025 Long email in nav-header

**Input data**: `specs/FIX-025-nav-header-email-truncate/`  
**Preconditions**: [plan.md](plan.md), [spec.md](spec.md), [contracts/nav-header-email-truncate-contract.md](contracts/nav-header-email-truncate-contract.md), [quickstart.md](quickstart.md)

**Tests**: UI-only bugfix requires pre-fix and post-fix Playwright regression in `Portal.UiTests/FIX-025-nav-header-email-truncate.cs` via `UiBrowserLauncher`.

## Phase 1: Setup

- [x] T001 Check the clean working tree and create a branch `FIX-025-nav-header-email-truncate` before changes; the task does not change files after branch creation
- [x] T002 Create Bug Backlog entry `FIX-025` in `docs/Bug-Backlog.md`
- [x] T003 Create `specs/FIX-025-nav-header-email-truncate/spec.md`, `plan.md`, `quickstart.md`, contract and update ZZXPH3ZZ/ZZXPH4ZZ

## Phase 2: Foundational

- [x] T004 Add `Portal.UiTests/FIX-025-nav-header-email-truncate.cs` with long-email Identity user seed and browser launch only via `UiBrowserLauncher`
- [x] T005 Add assertions: email length > 29 renders first 27 chars + `...`, literal full long email absent from identity label, ZZXPH1Z absent
- [x] T006 Add dropdown/desktop/mobile checks for existing `User settings`, `/Profile/Main`, `/Billing/Plans`, logout POST form, no overflow/overlap
- [x] T007 Run pre-fix `dotnet test Portal.UiTests/Portal.UiTests.csproj --settings Portal.UiTests/portal-ui.local.runsettings --filter FIX025` and record expected fail in quickstart

## Phase 3: US1 - Truncated long email

- [x] T008 Update `Portal/Views/Shared/_Navigation.cshtml`: if email/identity label length > 29, display first 27 chars + `...`
- [x] T009 Existing Identity source fallback, brand/logo, `User settings`, routes and logout POST form
- [x] T010 Check that there are no Database/config/runtime logging changes; the task does not change files

## Final phase.

- [x] T011 Run `dotnet build Portal/Portal.csproj --no-restore -v minimal` and record the result in quickstart
- [x] T012 Check readiness `http://localhost:64921/Chats`; if necessary, raise compose and record the result in quickstart
- [x] T013 Run post-fix UI regression `--filter FIX025` and record pass/fail in quickstart
- [x] T014 If the compose has been raised only for FIX-025, stop `docker compose -f Util/docker-compose.yml down` and write cleanup
- [x] T015 Verify UI conformance with `UILib/layouts.html`, `UILib/profile.html`, `UILib/profile_2.html`; task does not change files
- [x] T016 Check no-schema/no-config impact for `Database/`, `Portal/Data/ApplicationDbContext.cs`, `.env.example`, `Portal/.env.example`, `Util/.env.portal.example`; task does not change files
- [x] T017 After successful checks, update `docs/Bug-Backlog.md` item `FIX-025` to `[x]` and closed status
- [x] T018 Stage only FIX-025 files and commit `fix(FIX-025): nav-header-email-truncate`
