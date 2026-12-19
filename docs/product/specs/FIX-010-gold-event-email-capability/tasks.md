# Tasks: Gold event email capability fallback

**Input**: design documents from `specs/FIX-010-gold-event-email-capability/`
**Prerequisites**: plan.md, spec.md, quickstart.md

## Phase 1: Setup

- [x] T001 Check `docs/Bug-Backlog.md` and assign `FIX-010`
- [x] T002 Create a dedicated branch `FIX-010-gold-event-email-capability` before changes
- [x] T003 Create `specs/FIX-010-gold-event-email-capability/spec.md`, `plan.md`, `quickstart.md`, `tasks.md`

## Phase 2: Foundational

- [x] T004 Confirm that Database schema/config does not change
- [x] T005 Add pre-fix Playwright UI test to `Portal.UiTests/FIX-010-gold-event-email-capability.cs`
- [x] T006 Perform pre-fix UI run and record the result in `quickstart.md`

## Phase 3: User Story 1 - Gold account opens Events tab

- [x] T007 Add backend regression tests for missing capability row fallback and explicit disabled override in ZZXPH0Z
- [x] T008 Implement general capability service in `Portal/Services/EventNotifications/EventNotificationCapabilityService.cs`
- [x] T009 Connect capability service to `Portal/Services/EventNotifications/EventNotificationSettingsService.cs`
- [x] T010 Connect capability service to `Portal/Services/EventNotifications/EventNotificationDispatcher.cs`
- [x] T011 Register service in `Portal/Program.cs` and `ChatWebApp/Program.cs`
- [x] T012 Update test helpers/constructor usage for FB-012 tests

## Final Phase

- [x] T013 Launch `dotnet build Portal/Portal.csproj`
- [x] T014 Run backend regression 'dotnet test Portal.Tests/Portal.Tests.csproj --filter "FB012"|FIX010"`
- [x] T015 Start post-fix UI test filter `FullyQualifiedName~FIX_010_gold_event_email_capability`
- [x] T016 Update `quickstart.md` with actual pre/post results
- [x] T017 Update `docs/Bug-Backlog.md` status after checks or explicitly leave the blocker
- [x] T018 Verify that the FIX-010 UI test uses `UiBrowserLauncher` and does not call `Chromium.LaunchAsync(...)` directly
- [x] T019 Check schema compare/sync not applicable and recommended seed row documented
- [x] T020 Stage only FIX-010 files and create final commit on `FIX-010-gold-event-email-capability`
