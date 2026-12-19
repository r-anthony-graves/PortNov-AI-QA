# Feature specification: Basis of Solution

**Feature Branch**: `FB-001-solution-foundation`  
**Created.**: 2026-04-28  
**Status**: Completed  
**Input description**: “FB-001: The basis of Solution. Create an architectural framework: `Portal`, a separate `ChatWebApp`, a common `Database`, Docker support for `ChatWebApp`, a common MS SQL database.

## Purpose and boundaries

- **Purpose of the user script**: lay the technical foundation of Product.Name MVP so that further features can independently develop the `Portal` administrative office, the `ChatWebApp` chat client web application and the general MS SQL scheme through the `Database` project.
- **Outside the region**: Creation of chat business functions, AI orchestration, tariffs, quotas, Google OAuth, email/SMS/webhook delivery, campaigns, analytics, custom dashboard screens and production deployment pipeline.
- **User roles affected**: The developer/owner of the project as a user of the architectural framework; end users of the platform and recipients of links do not receive a new business scenario in this feature.
- **BRD compliance**: implements an architectural framework of [docs/Product.Name-BRD.md](../../docs/Product.Name-BRD.md), sections 4 "Solution Review", 4.1 "Technology Stack", 5.0 "General architectural requirements: configuration in database" and 7 "Non-functional requirements".
- **backlog correspondence**: implements [FB-001: Basis of Solution] (../../docs/Feature-Backlog.md) from the Foundation section.
- **MVP/US market/out-of-scope check**: The feature is included in the MVP as a technical foundation for the US market and does not add elements outside the scope of the MVP: team accounts, microservices, native mobile applications, formal SLA, direct billing or post-MVP AI scoring.

## Clarifications

### Session 2026-04-28

- Q: What type of.NET web project should `ChatWebApp` use in FB-001? A: ASP.NET Core Razor Pages/Web App.
- Q: In which SQL schema should future `ChatWebApp` objects be created? A: `ChatWebApp` objects are created in a separate `chat` circuit; `Portal` objects remain in the `dbo` circuit.

## UI, navigation and coordination * (required for UI changes) *

- **Pages affected**: existing `Portal` pages must continue to operate without changing the default route; new pages for `ChatWebApp` are only allowed as a minimum start/health page without business chat features.
- **Shapes affected**: Nope.
- **Affected tables/lists**: Nope.
- **Changes to sidebar/topbar/breadcrumbs/profile/search**: Nope.
- **UI alternatives that require harmonization**: No, because FB-001 does not add custom navigation scripts.
- **Selected and agreed decision**: maintain the current structure of `Portal`; `ChatWebApp` is created as a separate ASP.NET Core Razor Pages/Web App without integration into sidebar/topbar `Portal` at this stage.
- **Component style**: Authorized `Portal` pages continue to use `_Layout`, `_Navigation`, `_TopNavbar`, `ibox`, Bootstrap and Font Awesome; for the `ChatWebApp` homepage, minimum Razor Pages markup is allowed without a new UI framework and without a frontend pipeline build.

## User scripts and check *(required)*

### User Story 1 - Unified Solution for Development (Priority: P1)

As a project developer, I want to see `Portal`, `ChatWebApp` and `Database` in one solution so that the following backlog features are added to a consistent architectural framework without manually assembling the structure each time.

**Why is this a priority?**: Without a single solution, it is not possible to safely develop the associated Portal, client chat, and shared database.

**Independent verification**: open or assemble `Portal.sln` and make sure that the projects `Portal`, `ChatWebApp` and `Database` are present.

**Acceptance scenarios**:

1. **Dano.** When the developer opens `Portal.sln`, **then** he sees the projects `Portal`, `ChatWebApp` and `Database` in one solution.
2. **Dano.** When the developer performs the minimum solution assembly, **then **`Portal` and `ChatWebApp` are assembled, and the `Database` project remains available as a common base schema source.

---

### User Story 2 - Separate web chat client application (Priority: P1)

As a product developer, I want to have a separate `ChatWebApp` project, so that the client chat for link recipients develops separately from the administrative office, but remains in the same codebase and architectural model.

**Why is this a priority?**: BRD requires a separate.NET Core web chat application with Docker support; this blocks future FB-007 and associated client scenarios.

**Independent verification**: run or assemble `ChatWebApp` separately and make sure the project is created as ASP.NET Core Razor Pages/Web App, has its own web entry point and Dockerfile.

**Acceptance scenarios**:

1. **Dano.** a new solution, ** when ** the developer checks projects, ** then ** `ChatWebApp` exists as a separate ASP.NET Core Razor Pages/Web App, and not as a folder inside `Portal`.
2. **Dano.** `ChatWebApp` project, ** when** the developer checks Docker support, **then** the project has Dockerfile or an agreed Docker configuration for container launch.

---

### User Story 3 - Common MS SQL Base and Database Project (Priority: P2)

As a developer, I want `Portal` and `ChatWebApp` to be focused on the same MS SQL base, and the circuit is managed through `Database` so that subsequent features do not diverge from data sources and do not enter EF migrations.

**Why is this a priority?**: Code First schema management is an architectural condition of the BRD and the draft constitution.

**Independent verification**: Check the solution, connection configuration keys, and the presence of the `Database` project as the schema source; make sure no EF migrations are added.

**Acceptance scenarios**:

1. **Dano.** `Portal` and `ChatWebApp` projects, ** when** the developer checks the runtime configuration, **then** both projects use a consistent model for connecting to the same MS SQL database.
2. **Dano.** The `Database` project, ** when** you want to change the schema in the future feature, ** then** the change is planned through SQL project/schema compare, and not through EF migrations.

### Border cases

- If there are no local secrets or connection bars, apps should explicitly report the missing critical configuration, rather than tacitly using an insecure fallback.
- If `ChatWebApp` starts without business tables of future features, it should start in a minimal state and not mimic the completed chat functionality.
- If the `Database.sqlproj` build is not available on a machine without an SSDT, this is recorded as a verification limitation; the SQL project must remain in the solution and be used as a circuit source.
- You cannot add EF migrations, separate backend service, queue or microservice boundary within FB-001.

## Requirements * (required)*

### Functional requirements

- **FR-001**: Solution MUST contain projects `Portal`, `ChatWebApp` and `Database` as separate projects of one monorepository.
- **FR-002**: `ChatWebApp` MUST be a ASP.NET Core Razor Pages/Web App with its own entry point, independent build and the ability to add future client chat routes.
- **FR-003**: `ChatWebApp` MUST have Docker support sufficient to build and containerize the application in future environments.
- **FR-004**: `Portal` MUST retain the existing ASP.NET Core MVC/Razor approach, the current default route `{controller=Home}/{action=Main}/{id?}` and the current layout/sidebar/topbar. structure
- **FR-005**: `Portal` and `ChatWebApp` MUST use one common MS SQL database as a runtime data source; connection strings and secrets should not be stored in source code.
- **FR-006**: `Database` MUST remain the primary source of database schema for Identity Tables and future business spreadsheets.
- **FR-007: The implementation MUST NOT add EF migrations or Code First schema management.
- **FR-008**: The implementation MUST NOT add business configurable parameters, tariffs, limits, or provider settings to JSON/YAML/static config; such data will be added to MS SQL through separate backlog features.
- **FR-009**: Minimum start pages or health responses should explicitly reflect that chat business functions are not yet implemented, with no demo data that can be mistaken for production functionality.
- **FR-010**: Database objects created for `ChatWebApp` in FB-001 and future chat features MUST be hosted in a separate `chat` SQL scheme; `Portal` objects, including existing Identity/UserProfile objects, MUST remain in the `dbo` default scheme.
- **FR-011**: When generating tasks to implement observability MUST be presented in separate checkboxes in `tasks.md`: checking the existing Serilog in `Portal`, `ChatWebApp` logging plan, checking the absence of secrets / redundant personal data in the logs and final checking of the diagnostics of errors.

### Authorization and security

- **AUTH-001**: FB-001 does not introduce new user roles or secure business pages; the existing `Portal` Identity configuration must be retained.
- **AUTH-002**: If a state-changing endpoint appears in `ChatWebApp`, it must use server-side validation and CSRF/anti-forgery applicable protection; FB-001 does not require such endpoints.
- **AUTH-003**: Operations with users and roles, if affected by a common database setting, must go through the ASP.NET Core Identity APIs; direct change of Identity data is not included in the scope.
- **AUTH-004**: Secrets, passwords, tokens, connection bars, and API keys should not enter the repository; only secure placeholder configuration keys with no secret values are allowed.

### Data and models

- **Substances**: architectural components of `Portal`, `ChatWebApp`, `Database`; `chat` SQL schema as namespace for future `ChatWebApp` objects; chat business entities, sessions, tariffs and campaigns are not added in this feature.
- **Changes to ApplicationDbContext/EF Core models**: Only minimal changes are allowed to align the existing `ApplicationDbContext` with the common MS SQL framework; new business models are not included in the scope.
- **Source of business data**: Common MS SQL database via EF Core runtime data access in applications; schema is managed by the `Database` project.
- **Business settings/tariffs/limits**: are not added to FB-001; will be implemented in FB-002 and subsequent features through the database.
- **File configuration**: Only bootstrap startup configuration, configuration keys and environment settings are allowed without secrets; business rules are not made into files.

### Database and Database Project

- **Affected Database Project Objects**: The existing `Database` project, its current Identity/UserProfile tables in `dbo`, and a separate `chat` SQL diagram for future `ChatWebApp` objects; new business tables are not required for FB-001.
- **Expected schema diff**: `chat` schema can be added to the `Database` project without business tables; there are no other mandatory schema diffs for business data. If the implementation reveals the absence of basic Identity objects, changes must be made through the `Database` project by a separate verifiable SQL diff.
- **Transfer/backfill/cleanup of data**: No need.
- **Risks of deleting/changing existing data**: Any schema sync operations should be checked for the absence of drop/alter with data loss.
- **Remote target database for sync**: is not required for FB-001 in the absence of schema diff; for future schema changes, the target database must be explicitly specified by the owner before sync.
- **Checking plan after schema sync**: when adding a `chat` scheme, check its presence in the target database, save Identity/UserProfile objects in `dbo` and no unexpected deletion of data; in the absence of sync, it is enough to collect / verify the ZZXPH2Z project.

## Observations and errors

- **Logated events**: Start and stop `Portal` and `ChatWebApp`, critical configuration errors, database connection errors, `ChatWebApp` container launch errors; no secrets and redundant personal data.
- **User errors**: There are no user-generated business errors; minimum pages should show an understandable state of "functionality not yet implemented" only if such a page is present.
- **Developer/operational errors**: A missing connection bar, an inaccessible database, a Docker image build error, or a solution incompatibility must be diagnosed through logs and build results.
- **Task requirement**: The observability section should not remain just the text of the specification; with `/speckit.tasks`, it should be decomposed into separate checkboxes for customization, verification and final validation of the logging.

## Success criteria * (required)*

### Measurable results

- **SC-001**: The new developer can determine the structure of the MVP solution in 5 minutes: where is the administrative office, the client chat app and the draft database scheme.
- **SC-002**: `Portal` and `ChatWebApp` are collected locally from `Portal.sln` without manually moving files or changing the solution; if `Database.sqlproj` requires locally inaccessible SSDT/MSBuild tooling, this is fixed as an environment blocker.
- **SC-003**: `ChatWebApp` can be prepared for container launch via the Docker configuration without adding external services beyond the general MS SQL dependency.
- **SC-004**: The repository does not include EF migrations and hardcoded secrets associated with FB-001.
- **SC-005**: Further features of FB-002-FB-007 can refer to already created projects and the general Database workflow without re-architecting.

## Verification plan

- **Minimum local inspection**: perform `dotnet build Portal.sln`; separately fix if `Database.sqlproj` requires SSDT/MSBuild tooling not available in the current environment.
- **Backend checks**: check that `Portal` continues to start from the previous default route; check that `ChatWebApp` is created as ASP.NET Core Razor Pages/Web App, has a separate startup/entry point and is independent of `Portal` controllers.
- **UI checks**: for `Portal` check no changes to sidebar/topbar/breadcrumb/profile/search; for `ChatWebApp` check the minimum start page or health response on desktop/mobile without overlays if the UI is present.
- **Database checks**: check the presence of `Database` project in solution, the absence of EF migrations, the presence of a `chat` scheme for `ChatWebApp` objects when schema diff is applied, the preservation of `Portal` objects in `dbo`, the absence of mandatory business tables for FB-001 or a documented schema ZZPH6Z plan if necessary.
- **Docker checks**: Build a Docker image for `ChatWebApp` or document a specific local blocker if Docker is not available.

## Assumptions

- Current projects of `Portal` and `Database` already exist and should be retained; `ChatWebApp` is missing and added within FB-001.
- `ChatWebApp` is created as a separate ASP.NET Core Razor Pages/Web App in the current solution, rather than as a microservice with a separate repository or separate database.
- FB-001 must not implement client chat UI from FB-007; only a minimum technical launch surface is allowed for launch verification.
- The common MS SQL base in FB-001 stands for the consistent connection/configuration pattern and Database project workflow; the business scheme will be expanded with separate backlog features.
- Separation of SQL schemas (`dbo` for `Portal`, `chat` for `ChatWebApp`) is necessary for easier future database scaling without introducing a separate database or microservice architecture in FB-001.
