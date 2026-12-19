# Challenges: Tariffs and quotas

**Input**: design documents from `/specs/FB-004-tariffs-quotas/`  
**Prerequisites**: [plan.md](plan.md), [spec.md](spec.md), [research.md](research.md), [data-model.md](data-model.md), [contracts/quota-service-contract.md](contracts/quota-service-contract.md), [quickstart.md](quickstart.md)

**Tests**: backend logic contains branching, validation, data access, authorization-sensitive operations and concurrency, so test tasks are mandatory. No UI is added, but the final check must confirm no changes to navigation/layout.

## Format: `[ID] [P?] [Story] Description`

- **[P]**: can be executed in parallel if the files are different and there is no dependency
- **[Story]**: user story to which the task relates (`US1`, `US2`, `US3`, `US4`, `US5`).
- The description specifies the exact path to the file or explicitly states that the task does not change the files.

## Phase 1: Setup (Shared Infrastructure)

**Purpose: Prepare a feature structure without changing behavior.

- [x] T001 Verify that no UI/navigation changes are recorded in specs/ZZXPH0ZZ/spec.md
- [x] T002 Check Constitution Check and planned source structure in specs/ZZXPH0ZZ/plan.md
- [x] T003 [P] Create a catalog of quota models ZZXPH0Z/
- [x] T004 [P] Create a catalog of quota services ZZXPH0Z/
- [x] T005 [P] Create a catalog of quota tests ZZXPH0Z/

---

## Phase 2: Foundational (Blocking Prerequisites)

**Purpose**: General schema, models, DI and test helper bases that block user stories.

**Critical: You cannot start a user story work until this phase is complete.

- [x] T006 Create a table of tariff assignments in Database/dbo/Tables/UserPlanAssignments.sql
- [x] T007 Create a table of aggregate quota counters in Database/dbo/Tables/QuotaUsageCounters.sql
- [x] T008 Create an append-only table of usage events in Database/dbo/Tables/QuotaUsageEvents.sql
- [x] T009 Create a reset/override audit table in Database/dbo/Tables/QuotaAdjustments.sql
- [x] T010 Update Database/Database.sqlproj to include new SQL table files
- [x] T011 Add EF Core models UserPlanAssignment, QuotaUsageCounter, QuotaUsageEvent and QuotaAdjustment to Portal/Models/Quotas/QuotaModels.cs
- [x] T012 Synchronize DbSet and Fluent API mapping for quota entities in Portal/Data/ApplicationDbContext.cs
- [x] T013 Add DTO/value objects QuotaPeriod, QuotaDecision, QuotaConsumeResult, UserPlanAssignmentResult and QuotaAdjustmentResult to Portal/Services/Quotas/QuotaContracts.cs
- [x] T014 Add the IQuotaService interface according to contracts/quota-service-contract.md to Portal/Services/Quotas/IQuotaService.cs
- [x] T015 Add skeleton QuotaService with constructor dependencies ApplicationDbContext, ISettingsReader and ILogger to Portal/Services/Quotas/QuotaService.cs
- [x] T016 Register IQuotaService as a scoped service in Portal/Program.cs
- [x] T017 [P] Add test helper for seeded users/plans/limits/capabilities to Portal.Tests/Quotas/QuotaTestData.cs
- [x] T018 [P] Add schema text tests for new Database table files in Portal.Tests/Quotas/QuotaSchemaTests.cs
- [x] T019 Add no-EF-migrations coverage for quota feature in Portal.Tests/Settings/NoEfMigrationsTests.cs

**Checkpoint**: Database/EF/service skeleton agreed, user stories can be implemented.

---

## Phase 3: User Story 1 - Application of active user tariff (Priority: P1)

**Goal**: the user receives a quota decision according to his effective plan, the operation within the limit is allowed, the operation over the limit is blocked by a secure reason.

**Independent Test**: assign the user an active plan, execute `CheckAsync` within and above the limit, make sure that `QuotaDecision` is correct without debiting usage.

### Tests / Verification for User Story 1

- [x] T020 [P] [US1] Add effective plan lookup and missing assignment configuration error to Portal.Tests/Quotas/QuotaDecisionTests.cs
- [x] T021 [P] [US1] Add the allowed/blocked decision test for MonthlyMessages to Portal.Tests/Quotas/QuotaDecisionTests.cs
- [x] T022 [P] [US1] Add UTC calendar month boundaries to Portal.Tests/Quotas/QuotaPeriodTests.cs

### Implementation for User Story 1

- [x] T023 [US1] Calendar month UTC QuotaPeriod in Portal/Services/Quotas/QuotaService.cs
- [x] T024 [US1] Implement effective UserPlanAssignment lookup in Portal/Services/Quotas/QuotaService.cs
- [x] T025 [US1] Implement plan limit/capability resolution through ISettingsReader and assigned Plan in Portal/Services/Quotas/QuotaService.cs
- [x] T026 [US1] Implement CheckAsync without debiting usage in Portal/Services/Quotas/QuotaService.cs
- [x] T027 [US1] Add safe BlockReason values and validation for positive requestedQuantity in Portal/Services/Quotas/QuotaContracts.cs
- [x] T028 [US1] Add Serilog events for quota check allowed/blocked/configuration error to Portal/Services/Quotas/QuotaService.cs

**Checkpoint**: US1 is functional and verifiable independently through `QuotaDecisionTests` and `QuotaPeriodTests`.

---

## Phase 4: User Story 2 - Flexible tariff grid without a hard three plans (Priority: P1)

**Goal: runtime supports more than three tariffs, non-hardcodes Free/Basic/Gold, prohibits new assignments on a deactivated plan, and saves legacy assignments.

**Independent Test**: Add a fourth active plan to the test data, assign it to the user, deactivate another plan, and verify a new/existing assignment behavior.

### Tests / Verification for User Story 2

- [x] T029 [P] [US2] Add the fourth active plan test without hardcoded tariff grid to Portal.Tests/Quotas/QuotaDecisionTests.cs
- [x] T030 [P] [US2] Add a new assignment ban test to a deactivated plan in Portal.Tests/Quotas/QuotaAssignmentTests.cs
- [x] T031 [P] [US2] Add an existing assignment after deactivation plan to Portal.Tests/Quotas/QuotaAssignmentTests.cs

### Implementation for User Story 2

- [x] T032 [US2] Implement AssignPlanAsync with validation of active plan and supersede of previous assignment in Portal/Services/Quotas/QuotaService.cs
- [x] T033 [US2] Support legacy/deactivated assignment with CheckAsync in Portal/Services/Quotas/QuotaService.cs
- [x] T034 [US2] Add the assignment result DTO and validation reason handling to Portal/Services/Quotas/QuotaContracts.cs
- [x] T035 [US2] Add Serilog events for plan assigned and legacy/deactivated assignment used in Portal/Services/Quotas/QuotaService.cs
- [x] T036 [US2] Add backfill guidance for existing users to the default active plan in specs/ZZXPH0ZZ/quickstart.md

**Checkpoint**: US2 operates independently of reset/consume: assignments and flexible plan grid are tested by tests.

---

## Phase 5: User Story 3 - Urgent Customer Unlocking via reset/override (Priority: P1)

**Goal**: Operator can perform reset usage or temporary override for user/Zquota/period with audit trail without deleting usage events.

**Independent Test**: bring the user to the limit, apply reset usage and temporary override separately, check decision and audit records.

### Tests / Verification for User Story 3

- [x] T037 [P] [US3] Add the reset usage test resets the counter and saves events to Portal.Tests/Quotas/QuotaResetOverrideTests.cs
- [x] T038 [P] [US3] Temporary override changes effective limit to expiration in Portal.Tests/Quotas/QuotaResetOverrideTests.cs
- [x] T039 [P] [US3] Add validation test for empty reason, invalid period, negative override and missing operator to Portal.Tests/Quotas/QuotaResetOverrideTests.cs

### Implementation for User Story 3

- [x] T040 Implement ResetUsageAsync with transactional counter reset and QuotaAdjustment insert in Portal/Services/Quotas/QuotaService.cs
- [x] T041 Implement ApplyTemporaryOverrideAsync with active/expiration validation in Portal/Services/Quotas/QuotaService.cs
- [x] T042 [US3] Integrate active temporary override into effective limit calculation in Portal/Services/Quotas/QuotaService.cs
- [x] T043 [US3] Add adjustment validation helpers for allowed types, period and operator fields in Portal/Services/Quotas/QuotaService.cs
- [x] T044 [US3] Add Serilog events for reset applied, override applied, override expired and validation failures in Portal/Services/Quotas/QuotaService.cs

**Checkpoint**: US3 unlocks the user through two separate audited operations and is independent of the future admin UI.

---

## Phase 6: User Story 4 - Accounting for Quotas in Runtime (Priority: P2)

**Goal**: Successful actions debit usage, rejected/erroneous actions are not debited, parallel consumes do not exceed the limit.

**Independent Test**: Perform a series of consume calls, rejected calls and concurrent calls, check counters/events and no over-consume.

### Tests / Verification for User Story 4

- [x] T045 [P] [US4] ConsumeAsync creates counter/event and increases usage in Portal.Tests/Quotas/QuotaConsumeTests.cs
- [x] T046 [P] [US4] Consume rejected does not create a usage event in Portal.Tests/Quotas/QuotaConsumeTests.cs
- [x] T047 [P] [US4] Add a concurrency test on 20 parallel attempts of the last quota in Portal.Tests/Quotas/QuotaConcurrencyTests.cs

### Implementation for User Story 4

- [x] T048 Implement ConsumeAsync as transactional check-and-consume in Portal/Services/Quotas/QuotaService.cs
- [x] T049 [US4] Implement create-or-update QuotaUsageCounter with rowversion/concurrency handling in Portal/Services/Quotas/QuotaService.cs
- [x] T050 [US4] Append-only QuotaUsageEvent insert for successful consumes in Portal/Services/Quotas/QuotaService.cs
- [x] T051 [US4] Add ConcurrencyConflict handling without over-consume to Portal/Services/Quotas/QuotaService.cs
- [x] T052 [US4] Add Serilog events for quota consumed and concurrency conflict in Portal/Services/Quotas/QuotaService.cs

**Checkpoint**: US4 gives full runtime usage accounting over US1-US3.

---

## Phase 7: User Story 5 - Documented SQL Chart Transaction Templates (Priority: P2)

**Goal**: Owner/operator receives verified SQL templates for basic tariffs/quotas prior to admin UI.

**Independent Test**: run templates on a test base or check SQL contract/schema references without ad hoc SQL.

### Tests / Verification for User Story 5

- [x] T053 [P] [US5] Add tests that sql-templates.md covers operations from FR-017 to Portal.Tests/Quotas/QuotaSqlTemplatesTests.cs
- [x] T054 [P] [US5] Add tests that sql-templates.md does not contain real emails/secrets/tokens and uses placeholders in Portal.Tests/Quotas/QuotaSqlTemplatesTests.cs.
- [x] T055 [P] [US5] sql-templates.md contains transaction, pre-check SELECT and rollback guidance in Portal.Tests/Quotas/QuotaSqlTemplatesTests.cs

### Implementation for User Story 5

- [x] T056 [US5] Clarify the tariff creation template with a complete mandatory limit/capability set in specs/ZZXPH0ZZ/sql-templates.md
- [x] T057 [US5] Deactivation, assignment, usage lookup, reset usage, temporary override and audit trail in specs/ZZXPH0ZZ/sql-templates.md
- [x] T058 [US5] Add expected-result and production-like safety notes for each SQL template in specs/ZZXPH0ZZ/sql-templates.md
- [x] T059 [US5] Add manual SQL-template verification checklist to specs/ZZXPH0ZZ/quickstart.md

**Checkpoint**: US5 provides documented controlled database workflow and remains independent of admin UI.

---

## Final Phase: Polish & Cross-Cutting Concerns

**Purpose**: Final inspection, documentation and security.

- [x] T060 Update specs/ZZXPH0ZZ/quickstart.md with actual commands and local inspection results
- [x] T061 [P] Check absence of UI/navigation changes in Portal/Views/Shared/_Navigation.cshtml, Portal/Views/Shared/_TopNavbar.cshtml and Portal/Views/Shared/_Layout.cshtml
- [x] T062 Check the absence of EF migrations and Code First schema workflow in Portal and Portal.Tests
- [x] T063 Check the absence of hardcoded tariff grid Free/Basic/Gold in Portal/Services/Quotas/QuotaService.cs
- [x] T064 Check Serilog coverage and no secrets/extra PII in quota logs in Portal/Services/Quotas/QuotaService.cs
- [x] T065 Run backend tests with dotnet test Portal.Tests/Portal.Tests.csproj --no-restore
- [x] T066 Dotnet build Portal/Portal.csproj --no-restore
- [x] T067 Perform dotnet build Portal.sln or fix that Database.sqlproj requires inaccessible SSDT tooling
- [x] T068 Check Database schema compare/sync plan for remote target database without unexpected drop/alter data-loss operations
- [x] T069 Check post-sync SQL queries and SQL-template dry run on the test base according to specs/ZZXPH0ZZ/quickstart.md

---

## Dependencies & Execution Order

- **Phase 1 Setup: no dependencies.
- **Phase 2 Foundational**: Depends on Setup and blocks all user stories.
- **US1 (P1): depends on Foundational; MVP scope for basic effective plan check.
- **US2 (P1)**: Depends on US1 for shared `CheckAsync` and assignment contract.
- **US3 (P1)**: depends on US1 and schema/model foundation; can run parallel to US2 after Foundational, if not touching the same sections of `QuotaService.cs`.
- **US4 (P2)**: depends on US1 and uses US3 adjustments for effective limit/reset behavior.
- **US5 (P2): depends on Foundation schema names; can run parallel to US1-ZUS4 after table names have been stabilized.
- **Final Phase**: After the selected user stories

## Parallel Execution Examples

### After Phase 1

- T006, T007, T008, T009 can be drafted together only if one owner coordinates Database naming before T010.
- T017 and T018 can run while T011-T016 are being implemented.

### US1

- T020, T021, T022 can be written in parallel.
- T023 and T024 can be split after QuotaContracts are present, but T026 depends on both.

### US2

- T029, T030, T031 can be written in parallel.
- T036 can run in parallel with T032-T035.

### US3

- T037, T038, T039 can be written in parallel.
- T040 and T041 can be implemented in parallel only if they avoid conflicting edits in `QuotaService.cs`.

### US4

- T045, T046, T047 can be written in parallel.
- T050 can be implemented after T048 defines transaction boundaries.

### US5

- T053, T054, T055 can be written in parallel.
- T056, T057, T058 can be edited sequentially in `sql-templates.md` to avoid conflicts.

## Implementation Strategy

### MVP First

1. Complete Phase 1.
2. Complete Phase 2.
3. Complete Phase 3 / US1.
4. Run `QuotaDecisionTests` and `QuotaPeriodTests`.
5. Stop and validate that effective plan checks work without UI changes.

### Incremental Delivery

1. Add US2 to make the tariff grid flexible and deactivation-safe.
2. Add US3 to support emergency unblock operations.
3. Add US4 to enable real runtime consume/accounting.
4. Add US5 to provide controlled SQL operations documentation.
5. Run Final Phase checks, including Database schema compare/sync verification.

## Notes

- Do not add EF migrations or Code First schema workflow.
- Do not add admin UI, new pages, navigation entries or frontend dependencies to FB-004.
- Not hardcode number of tariffs or tariff names in quota enforcement logic.
- SQL templates are documentation artifact, not runtime configuration source.
- Each user story must remain independently verifiable through tests and quickstart checks.
