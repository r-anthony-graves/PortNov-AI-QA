# Tasks: Logout links

**Input**: design documents from `specs/FIX-007-logout-links/`
**Prerequisites**: plan.md, spec.md, research.md, data-model.md, contracts/

## Phase 1: Setup

- [x] T001 Check `docs/Bug-Backlog.md` and assign `FIX-007`
- [x] T002 Create a `specs/FIX-007-logout-links/spec.md`
- [x] T003 Create plan/research/data-model/contracts/quickstart/tasks for FIX-007

## Phase 2: Foundational

- [x] T004 Confirm that Database/schema/config does not change
- [x] T005 Add pre-fix Playwright UI test to `Portal.UiTests/FIX-007-logout-links.cs`
- [x] T006 Perform pre-fix UI run and record the result in `quickstart.md`

## Phase 3: User Story 1 - Logout from the top menu

- [x] T007 Add backend security regression for logout route to `Portal.Tests/Auth/LogoutRouteSecurityTests.cs`
- [x] T008 Implement POST logout endpoint in ZZXPH0Z
- [x] T009 Switch topbar logout form to `Portal/Views/Shared/_TopNavbar.cshtml` to stable MVC route
- [x] T010 Check that the topbar logout does not generate `/Chats/Edit?page=%2F`

## Phase 4: User Story 2 - Logout from User Settings

- [x] T011 Replace `href="#"` logout in `Portal/Views/Shared/_Navigation.cshtml` with POST form/button
- [x] T011A Switch legacy logout forms to `Portal/Views/Shared/_LoginPartial.cshtml` and `Portal/Areas/Identity/Pages/Account/Logout.cshtml` to the same MVC POST route
- [x] T012 Check that dropdown logout uses the same route, antiforgery and visual style
- [x] T013 Check PII-safe logout logging and no secrets/redundant data

## Final Phase

- [x] T014 Launch `dotnet build Portal/Portal.csproj`
- [x] T015 Launch `dotnet test Portal.Tests/Portal.Tests.csproj --filter "FullyQualifiedName~Logout"`
- [x] T016 Start post-fix UI test filter `FullyQualifiedName~FIX_007_logout_links`
- [x] T017 Update `quickstart.md` with actual pre/post results
- [x] T018 Update `docs/Bug-Backlog.md` status after checks or explicitly leave the blocker
- [x] T019 Verify that feature-specific UI test uses `UiBrowserLauncher` and does not call `Chromium.LaunchAsync(...)` directly
- [x] T020 Check that schema compare/sync is not applicable
