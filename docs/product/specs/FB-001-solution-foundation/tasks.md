# Tasks: The Basis of Solution

**Input**: design documents from `/specs/FB-001-solution-foundation/`  
**Prerequisites**: [plan.md](plan.md), [spec.md](spec.md), [research.md](research.md), [data-model.md](data-model.md), [contracts/chatwebapp-foundation.md](contracts/chatwebapp-foundation.md), [quickstart.md](quickstart.md)

**Tests**: Automatic tests are not mandatory for FB-001 because the feature creates an architectural foundation without branching backend logic, user data access, and state-changing UI. Mandatory build, Docker, Database/schema and manual UI/route checks from `quickstart.md`.

**Organization: Tasks are grouped by user story so that each story can be implemented and verified independently after the foundational phase is completed.

## Format: `[ID] [P?] [Story] Description`

- **[P]**: can be executed in parallel if the files are different and there is no dependency
- **[Story]**: user story to which the task relates (`US1`, `US2`, `US3`).
- The description specifies the exact path to the file or explicitly states that the task does not change files.

## Phase 1: Setup (Shared Infrastructure)

**Purpose**: confirm the initial state and prepare the workspace without changing behavior.

- [x] T001 Check that the active feature directory is listed as `specs/FB-001-solution-foundation` in `.specify/feature.json`
- [x] T002 Check that `Portal.sln` already contains projects `Portal/Portal.csproj` and `Database/Database.sqlproj`
- [x] T003 [P] Verify that `Portal` keeps the current default route `{controller=Home}/{action=Main}/{id?}` in `Portal/Program.cs`
- [x] T004 [P] Check the absence of an existing `ChatWebApp/ChatWebApp.csproj` project; if it already exists, check it with `specs/FB-001-solution-foundation/plan.md`
- [x] T005 [P] Check the absence of EF migrations in `Portal/` and fix the result without changing files

---

## Phase 2: Foundational (Blocking Prerequisites)

**Purpose: Create common premises that block all user stories.

**Critical: You cannot start a user story work until this phase is complete.

- [x] T006 Create a `ChatWebApp/` directory for a separate ASP.NET Core Razor Pages/Web App
- [x] T007 Create a `Database/chat/` SQL directory for future `ChatWebApp` objects
- [x] T008 Add the `chat` schema file to `Database/chat/chat.sql` with the definition of `CREATE SCHEMA [chat]`
- [x] T009 Update `Database/Database.sqlproj` by adding folder/build entry for `Database/chat/chat.sql` without changing existing `dbo` entries
- [x] T010 Verify that `Database/dbo/Tables/*.sql` remain in the `dbo` circuit and do not move to `chat`
- [x] T011 Prepare a minimum configuration check without secrets in `specs/FB-001-solution-foundation/quickstart.md`
- [x] T012 [P] Prepare an observability checklist for `Portal` and `ChatWebApp` in `specs/FB-001-solution-foundation/quickstart.md`
- [x] T013 [P] Check the existing Serilog configuration of `Portal` in `Portal/Program.cs` and `Portal/appsettings.json` without changing Identity/navigation behavior
- [x] T014 Prepare logging requirements for startup/shutdown/configuration/database/docker failures for `ChatWebApp` in `specs/FB-001-solution-foundation/quickstart.md` without recording secrets and redundant personal data

**Checkpoint**: workspace is ready to add `ChatWebApp`, schema namespace `chat` is defined via `Database` project.

---

## Phase 3: User Story 1 - Unified Solution for Development (Priority: P1)

**Goal**: `Portal`, `ChatWebApp` and `Database` are seen and assembled as projects of the same solution.

**Independent Test**: Open or assemble `Portal.sln` and ensure that `Portal`, `ChatWebApp` and `Database` are present.

### Tests / Verification for User Story 1

- [x] T015 [US1] Schedule an inspection of `dotnet build Portal.sln` in `specs/FB-001-solution-foundation/quickstart.md`
- [x] T016 [P] [US1] Verify that `Portal/Portal.csproj` remains an existing MVC/Razor web project without changing the target framework
- [x] T017 [P] [US1] Verify that `Database/Database.sqlproj` remains included in `Portal.sln` without removing the SSDT configuration

### Implementation for User Story 1

- [x] T018 [US1] Add `ChatWebApp/ChatWebApp.csproj` to `Portal.sln`
- [x] T019 [US1] Check that `Portal.sln` contains exactly one project entry for `ChatWebApp/ChatWebApp.csproj`
- [x] T020 [US1] Update `specs/FB-001-solution-foundation/quickstart.md` if the actual solution build command differs from the planned one
- [x] T021 [US1] Perform local `dotnet build Portal.sln` validation without changing files; if `Database.sqlproj` blocks SSDT tooling, lock the blocker as a result of implementation

Checkpoint: User Story 1 is functional and verifiable independently.

---

## Phase 4: User Story 2 - Separate client web chat app (Priority: P1)

**Goal**: `ChatWebApp` exists as a standalone ASP.NET Core Razor Pages/Web App with Docker support and minimal starter surface without business chat features.

**Independent Test**: build/run `ChatWebApp` separately and make sure the project has its own web entry point, start page or health-like response and Dockerfile.

### Tests / Verification for User Story 2

- [x] T022 [US2] Schedule an inspection of `dotnet build ChatWebApp/ChatWebApp.csproj` in `specs/FB-001-solution-foundation/quickstart.md`
- [x] T023 [US2] Schedule Docker build `docker build -t chatwebapp-foundation -f ChatWebApp/Dockerfile .` in `specs/FB-001-solution-foundation/quickstart.md`
- [x] T024 [P] [US2] Prepare a manual UI check of the `ChatWebApp/Pages/Index.cshtml` start page on desktop/mobile without overlays

### Implementation for User Story 2

- [x] T025 [US2] Create `ChatWebApp/ChatWebApp.csproj` as ASP.NET Core Razor Pages/Web App on `net8.0`
- [x] T026 [US2] Create a startup entry point in `ChatWebApp/Program.cs` without depending on `Portal` controllers
- [x] T027 [US2] Create a minimal Razor Pages structure in `ChatWebApp/Pages/_ViewImports.cshtml`
- [x] T028 [US2] Create a page model for the start page in `ChatWebApp/Pages/Index.cshtml.cs`
- [x] T029 [US2] Create a start page in `ChatWebApp/Pages/Index.cshtml`, clearly showing that the chat business functions are not yet implemented
- [x] T030 [P] [US2] Create `ChatWebApp/Properties/launchSettings.json` for local run without secrets
- [x] T031 [US2] Create `ChatWebApp/Dockerfile` to build and run `ChatWebApp` as.NET 8 web app
- [x] T032 [US2] Configure minimum startup/error logging for `ChatWebApp` in `ChatWebApp/Program.cs` without recording secrets and redundant personal data
- [x] T033 [US2] Verify that `ChatWebApp/Program.cs` and `ChatWebApp/appsettings.json` do not log connection strings, tokens, passwords or redundant personal data
- [x] T034 [US2] Verify that `ChatWebApp/appsettings.json` does not contain hardcoded connection strings, passwords, tokens or business settings
- [x] T035 [US2] Perform local check `dotnet build ChatWebApp/ChatWebApp.csproj` without changing files
- [x] T036 [US2] Run Docker build for `ChatWebApp/Dockerfile` without changing files; if Docker is not available, lock the blocker as a result of the implementation

Checkpoint: User Story 2 is functional and verifiable independently.

---

## Phase 5: User Story 3 - Shared MS SQL Base and Database Project (Priority: P2)

**Goal**: `Portal` and `ChatWebApp` are focused on one MS SQL base, the scheme is managed through `Database`, `Portal` remains in `dbo`, future `ChatWebApp` objects go to `chat`, EF migrations are not added.

**Independent Test**: check `Portal.sln`, `Database/Database.sqlproj`, schema object `Database/chat/chat.sql`, no EF migrations and schema compare/sync plan.

### Tests / Verification for User Story 3

- [x] T037 [US3] Schedule Database verification of `dbo` and `chat` circuits in `specs/FB-001-solution-foundation/quickstart.md`
- [x] T038 [US3] Schedule schema compare/sync check target database in `specs/FB-001-solution-foundation/quickstart.md`
- [x] T039 [P] [US3] Check the absence of EF migrations folders/files in `Portal/` and `ChatWebApp/` without changing files

### Implementation for User Story 3

- [x] T040 [US3] Check that `Database/chat/chat.sql` is included in `Database/Database.sqlproj` build items
- [x] T041 [US3] Verify that `Database/dbo/Tables/AspNetUsers.sql` and other Identity/UserProfile objects remain in `dbo`
- [x] T042 [US3] Check that `ChatWebApp/ChatWebApp.csproj` does not contain EF migrations tooling or Code First schema workflow
- [x] T043 [US3] Verify that `Portal/Portal.csproj` has not received new EF migrations tasks/packages within FB-001
- [x] T044 [US3] Build or open `Database/Database.sqlproj` through available SSDT/MSBuild tooling; if tooling is not available, lock the blocker as a result of implementation
- [x] T045 [US3] Prepare the actual schema compare/sync result for the target database without applying destructive changes; if the target database is not specified, fix this as a result of the implementation

Checkpoint: User Story 3 is functional and verifiable independently.

---

## Final Phase: Polish & Cross-Cutting Concerns

**Purpose**: Final verification of foundation features and documentation.

- [x] T046 Update `specs/FB-001-solution-foundation/quickstart.md` with actual commands and local blockers detected during implementation
- [x] T047 Check no secrets, connection strings, tokens and passwords in `ChatWebApp/`, `Portal/appsettings*.json` and `Portal.sln`
- [x] T048 Minimum build of `dotnet build Portal.sln` without changing files
- [x] T049 Verify that `Portal/Views/Shared/_Navigation.cshtml`, `Portal/Views/Shared/_TopNavbar.cshtml` and `Portal/Views/Shared/_Layout.cshtml` have not received navigation changes within FB-001
- [x] T050 Check the `ChatWebApp/Pages/Index.cshtml` homepage on desktop/mobile, empty/error state messaging and no overlays
- [x] T051 Verify that `specs/FB-001-solution-foundation/spec.md`, `specs/FB-001-solution-foundation/plan.md` and `specs/FB-001-solution-foundation/tasks.md` are consistent descriptions of `chat` schema and Razor Pages `ChatWebApp`
- [x] T052 Record the final result of build/Docker/Database/schema sync checks in the user response without changing files

---

## Dependencies & Execution Order

- **Setup (Phase 1)**: no dependencies.
- **Foundational (Phase 2)**: Depends on Setup and blocks all user stories.
- **US1 (Phase 3)**: Depends on Foundational; required for a single solution and subsequent complete assembly.
- **US2 (Phase 4)**: depends on Foundational; can run in parallel with a part of US1 after `ChatWebApp/` is created, but the final validation of US2 depends on adding the project to the solution.
- **US3 (Phase 5)**: depends on Foundational; can be performed after adding `chat` schema, independent of the UI `ChatWebApp`.
- **Final Phase**: After the selected user stories

## Parallel Execution Examples

### After Phase 1

- T003 T004 can be run in parallel because they read different areas (`Portal/Program.cs` and `ChatWebApp/`).
- T005 You can run in parallel with ZZXPH0ZZ/ZZXPH1ZZ because it is a read-only EF migration check.

### After Phase 2

- US2 tasks T027-T030 can be performed in parallel after T025-ZT026 because they affect different Razor Pages/support files.
- US3 task T039 can be performed in parallel with ZZXPH2ZZ/ZZXPH3ZZ because it is a read-only check migration artifacts.
- Final polish T046 can be run in parallel with T049 after completion of related story tasks.

## Implementation Strategy

### MVP First

1. Complete Phase 1 and Phase 2.
2. Complete US1 so that `Portal.sln` becomes a single assembly point.
3. Check `dotnet build Portal.sln` or fix SSDT tooling blocker.

### Incremental Delivery

1. Implement `ChatWebApp` as a separate Razor Pages project and check separately.
2. Add/check the `chat` SQL circuit in the `Database` project.
3. Perform final checks build, Docker, Database/schema and UI/route.

## Notes

- Do not add EF migrations or Code First schema workflow.
- Do not add business chat tables to FB-001.
- Do not change sidebar/topbar/breadcrumb/profile/search to `Portal`.
- Do not add a new UI framework, icon pack or frontend build pipeline.
- Do not add microservices, queues, separate databases or production deployment pipelines.
