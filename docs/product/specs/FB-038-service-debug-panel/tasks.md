# Tasks: Runtime debug panel of service messages

**Input data**: Design documents from `specs/FB-038-service-debug-panel/`  
**Preconditions**: plan.md, spec.md, research.md, data-model.md, contracts/

## Phase 1: Setup

- [x] T001 Verify that spec.md contains the agreed footer UI/navigation solution in `specs/FB-038-service-debug-panel/spec.md`
- [x] T002 Check the constitutional gates in `specs/FB-038-service-debug-panel/plan.md`
- [x] T003 Fix runtime-only/no-Database boundaries in `specs/FB-038-service-debug-panel/data-model.md`

## Phase 2: Foundational

- [x] T004 Add runtime message contracts/view models to `Portal/Models/Diagnostics/`
- [x] T005 Implement wildcard access evaluator and bounded in-memory store in `Portal/Services/Diagnostics/`
- [x] T006 Register diagnostics services in `Portal/Program.cs`
- [x] T007 Update `Portal/.env.example` and `Util/.env.portal.example` optional setting `ServiceDebugPanel__LoginPattern`
- [x] T007A Separate SignalR debug hub `/hubs/service-debug` and login-hash group naming in `Portal/Hubs/` and `Portal/Services/Diagnostics/`

## Phase 3: US1 - Footer debug panel

- [x] T008 Add shared ViewComponent to `Portal/ViewComponents/ServiceDebugPanelViewComponent.cs`
- [x] T009 Add component view to `Portal/Views/Shared/Components/ServiceDebugPanel/Default.cshtml`
- [x] T010 Connect the component to `Portal/Views/Shared/_Footer.cshtml`
- [x] T011 Add footer panel styles to `Portal/wwwroot/css/style.css`
- [x] T011A Add client-side subscription to SignalR debug stream in `Portal/wwwroot/js/script.js`

## Phase 4: US2 - Reusable message sink

- [x] T012 Implement the `IServiceDebugMessageSink` API to add messages to the current user and explicit login
- [x] T013 Add secure behavior without HTTP context/login
- [x] T014 Verify that adding a message publishes live update via realtime notifier and does not require DB persistence/ZZXPH0ZZ

## Phase 5: Tests

- [x] T015 Add backend tests `Portal.Tests/Diagnostics/FB038_ServiceDebugPanelTests.cs` including wildcard, bound storage and realtime notifier
- [x] T016 Add UI test `Portal.UiTests/FB-038-service-debug-panel.cs` via `UiBrowserLauncher`
- [x] T017 Check for no direct `playwright.Chromium.LaunchAsync(...)` in the new UI test

## Final phase.

- [x] T018 Update the Constitution and Spec Kit templates with a description of the service debug panel mechanism
- [x] T019 Update `AGENTS.md` to `specs/FB-038-service-debug-panel/plan.md` plan
- [x] T020 `dotnet build Portal/Portal.csproj` passed; `dotnet build Portal.sln` blocked by local missing SSDT targets for `Database.sqlproj`
- [x] T021 Perform `dotnet test Portal.Tests/Portal.Tests.csproj --filter FB038`
- [x] T022 Check `http://localhost:64921/Chats` and perform UI tests `--filter FB038` if Portal is available or can be lifted
- [x] T023 After successful checks, update `docs/Feature-Backlog.md` FB-038 with `[ ]` on `[x]`
