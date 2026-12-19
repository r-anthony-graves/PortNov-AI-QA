# Tasks: Settings, tariffs and limits in the database

**Input**: design documents from `/specs/FB-002-db-settings-tariffs/`  
**Prerequisites**: [plan.md](plan.md), [spec.md](spec.md), [research.md](research.md), [data-model.md](data-model.md), [contracts/settings-read-contract.md](contracts/settings-read-contract.md), [quickstart.md](quickstart.md)

**Tests**: backend logic with data access, validation and branching requires tests. The project does not have an existing test project, so the tasks include creating a `Portal.Tests`.

**Observability**: FB-002 requires separate Serilog/error handling checks and no secrets in logs.

**Organization: Tasks are grouped by user story so that each story can be implemented and verified independently after Foundational phase.

## Format: `[ID] [P?] [Story] Description`

- **[P]**: can be executed in parallel if the files are different and there is no dependency
- **[Story]**: user story to which the task relates (`US1`, `US2`,...)
- Each task specifies a specific path to the file or explicitly states that the files do not change.

## Phase 1: Setup (Shared Infrastructure)

**Purpose**: Prepare an implementation without changing the user UI.

- [X] T001 Verify that `specs/FB-002-db-settings-tariffs/spec.md` records no UI/navigation changes and the location of FB-002 objects in `dbo`
- [X] T002 Check Constitution Check and clarified baseline values in `specs/FB-002-db-settings-tariffs/plan.md`
- [X] T003 [P] Create a `Portal.Tests/Portal.Tests.csproj` test project with xUnit, FluentAssertions and a link to `Portal/Portal.csproj`
- [X] T004 Add `Portal.Tests/Portal.Tests.csproj` to `Portal.sln`
- [X] T005 [P] Create a `Portal/Models/Settings` catalog for read-oriented models and a `Portal/Services/Settings` catalog for runtime settings read layer
- [X] T006 [P] Create a `Portal.Tests/Settings` directory for settings data access and validation tests

---

## Phase 2: Foundational (Blocking Prerequisites)

**Purpose: A common base without which user stories should not start.

**Critical: You cannot start a user story work until this phase is complete.

- [X] T007 Create SQL table definition `Database/dbo/Tables/Plans.sql` with `Id`, `Code`, `Name`, `IsActive`, `SortOrder`, `CreatedAtUtc`, `UpdatedAtUtc`Z and unique constraint for `Code`
- [X] T008 Create SQL table definition `Database/dbo/Tables/PlanLimits.sql` with FK on `dbo.Plans`, `LimitKey`, `NumericValue`, `Unit`, `IsActive`, timestamps, positive-value check and active-key uniqueness
- [X] T009 Create SQL table definition `Database/dbo/Tables/PlanCapabilities.sql` with FK on `dbo.Plans`, `CapabilityKey`, `IsEnabled`, `IsActive`, timestamps and active-key uniqueness
- [X] T010 Create SQL table definition `Database/dbo/Tables/LinkGenerationRules.sql` with `RuleKey`, `SlugLength`, `AllowedCharacters`, `MaxUniquenessAttempts`, `IsActive`, timestamps and validation checks
- [X] T011 Create SQL table definition `Database/dbo/Tables/SystemLimits.sql` with `LimitKey`, `NumericValue`, `Unit`, `IsActive`, timestamps, positive-value check and active-key uniqueness
- [X] T012 Create SQL table definition `Database/dbo/Tables/ProviderSettings.sql` with `ProviderKey`, `SettingKey`, `ValueType`, `Value`, `IsSecretReference`, `IsActive`, timestamps and active-key uniqueness
- [X] T013 Create SQL table definition `Database/dbo/Tables/RuntimeSettings.sql` with `ScopeKey`, `SettingKey`, `ValueType`, `Value`, `IsActive`, timestamps and active-key uniqueness
- [X] T014 Update `Database/Database.sqlproj` to include new SQL files from `Database/dbo/Tables`
- [X] T015 Create reference-data script `Database/dbo/PostDeployment/SeedSettings.sql` for Free/Basic/Gold, system limits and random link baseline
- [X] T016 Update `Database/Database.sqlproj` to include `Database/dbo/PostDeployment/SeedSettings.sql` in post-deploy workflow without EF migrations
- [X] T017 Create EF/read models for `Plan`, `PlanLimit`, `PlanCapability`, `LinkGenerationRule`, `SystemLimit`, `ProviderSetting`, `RuntimeSetting` in `Portal/Models/Settings/SettingsModels.cs`Z
- [X] T018 Sync `Portal/Data/ApplicationDbContext.cs` with `dbo` objects from the Database project via DbSet/read mapping without EF migrations
- [X] T019 Create exceptions/value result types for setting errors in `Portal/Services/Settings/SettingsReadResult.cs`
- [X] T020 Create a `ISettingsReader` interface in `Portal/Services/Settings/ISettingsReader.cs` according to `specs/FB-002-db-settings-tariffs/contracts/settings-read-contract.md`
- [X] T021 Register settings read services in DI without UI/navigation changes in ZZXPH0Z
- [X] T022 Create baseline test fixture for settings reader in `Portal.Tests/Settings/SettingsTestData.cs`
- [X] T023 [P] Add a test confirming the absence of EF migrations directory to `Portal.Tests/Settings/NoEfMigrationsTests.cs`

**Checkpoint**: `Database` schema objects, read models, DI contracts and test foundation ready.

---

## Phase 3: User Story 1 - Rates and limits are available from the database (Priority: P1)

**Goal**: Free/Basic/Gold and their quotas are available from MS SQL/reference data and read via runtime data access without file business rules.

**Independent Test**: Perform plans/limit reading tests and SQL verification queries from `specs/FB-002-db-settings-tariffs/quickstart.md`.

### Tests / Verification for User Story 1

- [X] T024 [P] [US1] Add tests to read active Free/Basic/Gold plans in `Portal.Tests/Settings/PlanSettingsReaderTests.cs`
- [X] T025 [P] [US1] Add tests for Free/Basic/Gold limits from BRD to `Portal.Tests/Settings/PlanLimitReaderTests.cs`
- [X] T026 [P] [US1] Add tests for duplicate/missing active plan errors to `Portal.Tests/Settings/PlanSettingsValidationTests.cs`

### Implementation for User Story 1

- [X] T027 [US1] Implement a plan lookup and active plan validation in `Portal/Services/Settings/SettingsReader.cs`
- [X] T028 [US1] Plan limit lookup and numeric validation in `Portal/Services/Settings/SettingsReader.cs`
- [X] T029 [US1] Add Free/Basic/Gold seed values to `Database/dbo/PostDeployment/SeedSettings.sql`
- [X] T030 [US1] Add Serilog events to successfully download plan settings and missing/duplicate/invalid plan errors in `Portal/Services/Settings/SettingsReader.cs`
- [X] T031 [US1] Update SQL verification examples for plan/limit facts in `specs/FB-002-db-settings-tariffs/quickstart.md`

**Checkpoint: US1 operates independently: plans and limits can be checked through tests and SQL.

---

## Phase 4: User Story 2 - Data-driven Link Rules (Priority: P1)

**Goal: baseline random link rule and Gold-only custom link capability are presented in the database and read runtime layer.

**Independent Test**: check the reading of `SlugLength=10`, `AllowedCharacters=A-Z a-z 0-9`, `MaxUniquenessAttempts=5` and the capability of `CustomLink` for Gold only.

### Tests / Verification for User Story 2

- [X] T032 [P] [US2] Add tests for random link baseline rule to `Portal.Tests/Settings/LinkGenerationRuleTests.cs`
- [X] T033 [P] [US2] Add tests for Gold-only `CustomLink` capability to `Portal.Tests/Settings/PlanCapabilityReaderTests.cs`
- [X] T034 [P] [US2] Add tests for invalid link rule values in `Portal.Tests/Settings/LinkGenerationRuleValidationTests.cs`

### Implementation for User Story 2

- [X] T035 [US2] Plan capability lookup in `Portal/Services/Settings/SettingsReader.cs`
- [X] T036 [US2] Implement link generation rule lookup and validation in `Portal/Services/Settings/SettingsReader.cs`
- [X] T037 [US2] Add `CustomLink` capabilities and random link baseline seed to `Database/dbo/PostDeployment/SeedSettings.sql`
- [X] T038 [US2] Add Serilog events for successful link rule load and invalid link rule errors in `Portal/Services/Settings/SettingsReader.cs`
- [X] T039 [US2] Update link rule SQL verification query in `specs/FB-002-db-settings-tariffs/quickstart.md`

**Checkpoint**: US2 operates independently: rules/capabilities for the future FB-006 is available without UI.

---

## Phase 5: User Story 3 - Provider settings and runtime settings have a single source (Priority: P2)

**Goal**: SMS/email/AI/Logstash provider settings and general runtime settings are read from MS SQL as non-secret values or secret references; missing optional provider settings are considered disabled.

**Independent Test: check typed read, secret-reference handling, optional provider disabled behavior and required baseline configuration errors.

### Tests / Verification for User Story 3

- [X] T040 [P] [US3] Add tests for typed provider settings read in `Portal.Tests/Settings/ProviderSettingsReaderTests.cs`
- [X] T041 [P] [US3] Add tests for secret reference behavior without plaintext exposure to `Portal.Tests/Settings/ProviderSecretReferenceTests.cs`
- [X] T042 [P] [US3] Add tests for missing optional provider setting returns disabled in `Portal.Tests/Settings/OptionalProviderSettingsTests.cs`
- [X] T043 [P] [US3] Add tests for missing required runtime setting configuration error to `Portal.Tests/Settings/RuntimeSettingsValidationTests.cs`

### Implementation for User Story 3

- [X] T044 [US3] Provider setting lookup, value type parsing and secret-reference guard in ZZXPH0Z
- [X] T045 [US3] Runtime setting lookup, required baseline validation and missing-required errors in ZZXPH0Z
- [X] T046 [US3] Add non-secret baseline provider/runtime settings seed to `Database/dbo/PostDeployment/SeedSettings.sql`
- [X] T047 [US3] Add Serilog events for provider/runtime settings load, disabled optional provider and configuration errors to `Portal/Services/Settings/SettingsReader.cs`
- [X] T048 [US3] Check that `Portal/Program.cs` and `ChatWebApp/Program.cs` do not contain new hardcoded business settings or provider secrets

**Checkpoint**: US3 works independently: settings are read from the database, optional providers are safely disabled.

---

## Phase 6: User Story 4 - Schema workflow ready for future quota application (Priority: P2)

**Goal**: Database project, EF/read models and verification workflow are consistent, without EF migrations and without the risk of data loss in schema sync.

**Independent Test**: Collect/check the Database project or document the SSDT blocker, perform schema compare checklist and runtime read tests.

### Tests / Verification for User Story 4

- [X] T049 [P] [US4] Add tests to match DbContext mapping with expected `dbo` table names in `Portal.Tests/Settings/SettingsDbMappingTests.cs`
- [X] T050 [P] [US4] Add tests for duplicate active keys across settings in `Portal.Tests/Settings/SettingsUniquenessValidationTests.cs`
- [X] T051 [US4] Prepare a schema compare checklist for the target database in `specs/FB-002-db-settings-tariffs/quickstart.md`

### Implementation for User Story 4

- [X] T052 [US4] Check and update `Database/Database.sqlproj` if necessary so that all new `dbo` objects and post-deploy script are included in the build
- [X] T053 [US4] Check `Portal/Data/ApplicationDbContext.cs` for `Database/dbo/Tables/*.sql` compliance and no schema creation via EF migrations
- [X] T054 [US4] Add diagnosable error for incompatibility settings schema/read models in `Portal/Services/Settings/SettingsReader.cs`
- [X] T055 [US4] Update `specs/FB-002-db-settings-tariffs/quickstart.md` with actual commands/checks for Database build, schema compare and post-sync verification

**Checkpoint**: US4 operates independently: schema workflow is ready for further quota/enforcement feature.

---

## Final Phase: Polish & Cross-Cutting Concerns

**Purpose: Final quality, safety and constitutional review.

- [X] T056 [P] Check no changes to `Portal/Views/Shared/_Navigation.cshtml`, `Portal/Views/Shared/_TopNavbar.cshtml` and `Portal/Views/Shared/_Layout.cshtml`
- [X] T057 [P] Check no secrets/API keys/tokens/connection strings in `Portal/Program.cs`, `Portal/appsettings.json`, `Portal/appsettings.Development.json`, `ChatWebApp/appsettings.json` and `Database/dbo/PostDeployment/SeedSettings.sql`
- [X] T058 Run `dotnet test Portal.Tests/Portal.Tests.csproj` or write a specific blocker to `specs/FB-002-db-settings-tariffs/quickstart.md`
- [X] T059 Run `dotnet build Portal.sln` or write a specific blocker to `specs/FB-002-db-settings-tariffs/quickstart.md`
- [X] T060 Check `Database/Database.sqlproj` build using available SSDT/MSBuild tooling or write environment blocker in `specs/FB-002-db-settings-tariffs/quickstart.md`
- [X] T061 Check Database schema compare/sync plan for confirmed remote target database and no destructive changes, file task does not change
- [X] T062 Check observability: successful settings load, missing required baseline, disabled optional provider, duplicate key, invalid value and DB error logged without secrets, file task does not change
- [X] T063 Check that `Portal` default route `{controller=Home}/{action=Main}/{id?}` and Identity flow are not changed in `Portal/Program.cs`
- [X] T064 Update `specs/FB-002-db-settings-tariffs/tasks.md`, noting performed checks and documented blockers after implementation

---

## Dependencies & Execution Order

- **Phase 1 Setup: no dependencies.
- **Phase 2 Foundational**: Depends on Setup; blocks all user story phases.
- **US1 Tariffs and limits**: It depends on the Foundational; MVP scope.
- **US2 Rules of reference**: It depends on the Foundational and partially uses the plan capability foundation of US1, but is tested separately.
- **US3 Provider/runtime settings**: Depends on Foundational; can be executed after US1 or in parallel with US2 after creating shared `SettingsReader`.
- **US4 Schema workflow**: depends on Foundational and checks the final schema/read-model changes after US1-US3.
- **Final Phase**: After the selected user stories

## Parallel Execution Examples

### After Phase 2

```text
Task A: T024, T025, T026 tests for US1
Task B: T032, T033, T034 tests for US2
Task C: T040, T041, T042, T043 tests for US3
```

### Within Database Work

```text
Task A: T007-T009 plan tables
Task B: T010-T011 link/system tables
Task C: T012-T013 provider/runtime tables
```

### Final Verification

```text
Task A: T056 UI/navigation no-change check
Task B: T057 secrets scan
Task C: T060 Database build check
```

## Implementation Strategy

### MVP First

1. Complete Phase 1.
2. Complete Phase 2.
3. Complete Phase 3 / US1.
4. Run US1 tests and SQL verification for Free/Basic/Gold plans and limits.

### Incremental Delivery

1. Add US2 link generation/capabilities after US1 foundation.
2. Add US3 provider/runtime settings and secret-reference behavior.
3. Complete US4 schema workflow checks.
4. Run Final Phase verification before implementation handoff.

## Notes

- Do not add EF migrations or Code First schema workflow.
- Do not add UI to manage settings to FB-002.
- Do not add business settings to JSON/YAML/static config.
- All FB-002 tables/reference data is hosted in `dbo`; `chat` only for future chat data.
- Secrets of providers are not stored in plaintext; use only secret references.
