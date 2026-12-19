# Tasks: FIX-065 Calendar tabs style

**Input data**: `specs/FIX-065-calendar-tabs-style/spec.md`, `plan.md`  
**Preconditions**: dedicated branch `FIX-065-calendar-tabs-style`

## Phase 1: Setup

- [x] T001 Create a dedicated branch `FIX-065-calendar-tabs-style` before changing the Bug Backlog/spec/tests/production- code.
- [x] T002 Add a `FIX-065` entry to `docs/Bug-Backlog.md`.
- [x] T003 Create `specs/FIX-065-calendar-tabs-style/spec.md`, `plan.md`, `tasks.md`, `quickstart.md`.
- [x] T004 Update `.specify/feature.json` and ZZXPH1Z current plan pointer.

## Phase 2: Pre-fix UI reproduction

- [x] T005 Add `Portal.UiTests/FIX-065-calendar-tabs-style.cs` via `UiBrowserLauncher`.
- [x] T006 Check readiness `http://localhost:64921/Chats`; if necessary, raise compose.
- [x] T007 Run pre-fix UI filter `FullyQualifiedName~FIX_065_calendar_tabs_style` and record expected fail/diagnostic in `quickstart.md`.

## Phase 3: Implementation

- [x] T008 Align `#calendar-detail-tabs` colors/hover/active states with `#chat-template-tabs` in `Portal/Views/Calendars/Details.cshtml`.
- [x] T009 Remove direct `.ibox-title` from `Portal/Views/Calendars/_CalendarMonthTab.cshtml` without changing month control/data attributes.

## Phase 4: Verification

- [x] T010 Launch `dotnet build Portal/Portal.csproj --no-restore`.
- [x] T011 Run post-fix UI filter `FullyQualifiedName~FIX_065_calendar_tabs_style` and record pass in `quickstart.md`.
T012 Run adjacent calendar UI regression 'FullyQualifiedName~FIX 049 calendar tab polish|FullyQualifiedName~FB054_CalendarMonthView` if feasible.
- [x] T013 Check browser launch contract scan for direct `Chromium.LaunchAsync` in the new test.
- [x] T014 Confirm no `Database/` or `.env.example` changes.

## Phase 5: Closeout

- [x] T015 `docs/Bug-Backlog.md` `FIX-065` to `[x]` with final evidence.
- [x] T016 Stage only FIX-065 files and create final commit `fix(FIX-065): calendar-tabs-style`.
