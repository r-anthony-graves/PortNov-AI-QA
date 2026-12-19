# FIX-066 Calendar Public Link Sync tab

**Input data**: `specs/FIX-066-calendar-public-link-sync-tab/spec.md`, `plan.md`  
**Preconditions**: dedicated branch `FIX-066-calendar-public-link-sync-tab`

## Phase 1: Setup

- [x] T001 Create a dedicated branch `FIX-066-calendar-public-link-sync-tab` before changing the Bug Backlog/spec/tests/production- code.
- [x] T002 Add a `FIX-066` entry to `docs/Bug-Backlog.md`.
- [x] T003 Create `specs/FIX-066-calendar-public-link-sync-tab/spec.md`, `plan.md`, `tasks.md`, `quickstart.md`.
- [x] T004 Update `.specify/feature.json` and ZZXPH1Z current plan pointer.

## Phase 2: Pre-fix UI reproduction

- [x] T005 Add `Portal.UiTests/FIX-066-calendar-public-link-sync-tab.cs` via `UiBrowserLauncher`.
- [x] T006 Check readiness `http://localhost:64921/Chats`; if necessary, raise compose.
- [x] T007 Run pre-fix UI filter `FullyQualifiedName~FIX_066_calendar_public_link_sync_tab` and record expected fail/diagnostic in `quickstart.md`.

## Phase 3: Implementation

- [x] T008 Add `Sync` tab header/pane in `Portal/Views/Calendars/Details.cshtml` using current calendar tab styling.
- [x] T009 Transfer the existing Public Link block from `Portal/Views/Calendars/_CalendarSettingsTab.cshtml` to new `Portal/Views/Calendars/_CalendarSyncTab.cshtml`.
- [x] T010 Update calendar tab JavaScript mapping so `#calendar-sync-tab` writes `tab=sync`.
- [x] T011 Update `CalendarSettingsService.NormalizeTab` and Public Link redirects/validation render paths in `CalendarsController` to use `sync`.

## Phase 4: Verification

- [x] T012 Launch `dotnet build Portal/Portal.csproj --no-restore`.
- [x] T013 Run post-fix UI filter `FullyQualifiedName~FIX_066_calendar_public_link_sync_tab` and record pass in `quickstart.md`.
- [x] T014 Run adjacent FB-058 UI regression `FullyQualifiedName~FB058_CalendarPublicIcs` if feasible.
- [x] T015 Check browser launch contract scan for direct `Chromium.LaunchAsync` in the new test.
- [x] T016 Confirm no `Database/` or `.env.example` changes.

## Phase 5: Closeout

- [x] T017 `docs/Bug-Backlog.md` `FIX-066` to `[x]` with final evidence after checks.
- [x] T018 Stage only FIX-066 files and create final commit `fix(FIX-066): calendar-public-link-sync-tab`.
