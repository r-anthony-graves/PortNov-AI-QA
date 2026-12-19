# Tasks: FIX-049 Calendar tab polish

**Input data**: `specs/FIX-049-calendar-tab-polish/spec.md`, `plan.md`  
**Tests**: mandatory UI pre/post trace through `Portal.UiTests`; backend tests only if touched logic warrants it.  
**Observability**: no new logging; verify no secrets/PII or Database/env changes.

## Phase 1: Setup

- [X] T001 Read `docs/Bug-Backlog.md`, `docs/Feature-Backlog.md`, spec/plan/tasks templates.
- [X] T002 `FIX-049` and create branch `FIX-049-calendar-tab-polish` before file changes.
- [X] T003 Add Bug Backlog entry for `FIX-049`.
- [X] T004 Create spec/plan/tasks/quickstart for `specs/FIX-049-calendar-tab-polish/`.
- [X] T005 Update `.specify/feature.json` and `AGENTS.md` for active fix context.

## Phase 2: Pre-fix evidence

- [X] T006 Add `Portal.UiTests/FIX-049-calendar-tab-polish.cs` that asserts expected Calendar-first UX, US time labels and modal cleanup.
- [X] T007 Check `http://localhost:64921/Chats`; start Portal if needed.
- [X] T008 Run pre-fix UI test and record expected fail in `quickstart.md`.

## Phase 3: Implementation

- [X] T009 Rename Month tab to Calendar, make it first/default, and rename View to Events in `Portal/Views/Calendars/Details.cshtml`.
- [X] T010 Update tab normalization/backward compatibility in `Portal/Services/Calendars/CalendarSettingsService.cs` and controller/view state as needed.
- [X] T011 Update appointment event title/display time to US format without duplicate military time.
- [X] T012 Remove calendar/modal fade animation, modal close X, read-only subtitle and Source field; center footer Close in `_CalendarMonthTab.cshtml` and CSS.
- [X] T013 Adjust calendar toolbar CSS so view switcher is right and title centered.

## Phase 4: Verification and closeout

- [X] T014 Run `dotnet build Portal/Portal.csproj --no-restore`.
- [X] T015 Run post-fix UI test `FullyQualifiedName~FIX_049_calendar_tab_polish`.
- [X] T016 Run FB054 regression UI test filter `FB054`.
- [X] T017 Run direct browser launch scan for Portal.UiTests.
- [X] T018 Verify no Database, Portal/Data, `.env.example`, ChatWebApp unexpected changes.
- [X] T019 Update `quickstart.md` with pre/post results and any tooling caveats.
- [X] T020 Close `FIX-049` in `docs/Bug-Backlog.md` only after successful checks.
- [X] T021 Stage only fix-related files and commit `fix(FIX-049): calendar tab polish`.
