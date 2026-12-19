# Tasks: FIX-067 Usage summary card heights

**Input data**: `specs/FIX-067-usage-summary-card-heights/spec.md`, `plan.md`  
**Preconditions**: dedicated branch `FIX-067-usage-summary-card-heights`

## Phase 1: Setup

- [x] T001 Create a dedicated branch `FIX-067-usage-summary-card-heights` before changing the Bug Backlog/spec/tests/production- code.
- [x] T002 Add a `FIX-067` entry to `docs/Bug-Backlog.md`.
- [x] T003 Create `specs/FIX-067-usage-summary-card-heights/spec.md`, `plan.md`, `tasks.md`, `quickstart.md`.
- [x] T004 Update `.specify/feature.json` and ZZXPH1Z current plan pointer.

## Phase 2: Pre-fix UI reproduction

- [x] T005 Add `Portal.UiTests/FIX-067-usage-summary-card-heights.cs` via `UiBrowserLauncher`.
- [x] T006 Check readiness `http://localhost:64921/Chats`; if necessary, raise compose.
- [x] T007 Run pre-fix UI filter `FullyQualifiedName~FIX_067_usage_summary_card_heights` and record expected fail/diagnostic in `quickstart.md`.

## Phase 3: Implementation

- [x] T008 Add local summary row/card classes in `Portal/Views/Usage/Index.cshtml`.
- [x] T009 Add equal-height CSS rules in `Portal/wwwroot/css/style.css` without changing global `ibox` behavior.

## Phase 4: Verification

- [x] T010 Launch `dotnet build Portal/Portal.csproj --no-restore`.
- [x] T011 Run post-fix UI filter `FullyQualifiedName~FIX_067_usage_summary_card_heights` and record pass in `quickstart.md`.
- [x] T012 Check browser launch contract scan for direct `Chromium.LaunchAsync` in the new test.
- [x] T013 Confirm no `Database/` or `.env.example` changes.
- [x] T014 Check out `git diff --check`.

## Phase 5: Closeout

- [x] T015 `docs/Bug-Backlog.md` `FIX-067` to `[x]` with final evidence after checks.
- [ ] T016 Stage only FIX-067 files and create final commit `fix(FIX-067): usage summary card heights`.
