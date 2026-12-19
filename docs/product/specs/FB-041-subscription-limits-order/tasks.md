# Tasks: Order of limits in the Subscription card

**Input data**: Design documents from `specs/FB-041-subscription-limits-order/`
**Preconditions**: `plan.md`, `spec.md`, `research.md`, `data-model.md`, `contracts/subscription-limit-order.md`, `quickstart.md`

**Tests**: The FB-041 changes the database circuitry, the EF Core model, the data access/projection path and the user-visible order in the `/Billing/Plans`. You need backend/schema tests in `Portal.Tests` and Playwright UI test in `Portal.UiTests/FB-041-subscription-limits-order.cs`.

**Observability**: No new mandatory Serilog events and runtime debug panel messages are required. Check that existing billing diagnostics do not reveal secrets/PIIs and that changing order does not add noise to logs.

## Format: '[ID] [P?] [Story] Description'

- **[P]**: can be executed in parallel if the files are different and there is no dependency
- **[Story]**: user story to which the task relates (`US1`, `US2`)
- The description indicates the exact path to the file or expressly indicates `no file changes`

## Phase 1: Setup (General Training)

**Appointment**: fix the context of the feature and current points of change without production corrections.

- [X] T001 Verify that `specs/FB-041-subscription-limits-order/spec.md`, `plan.md`, `data-model.md` and `contracts/subscription-limit-order.md` are using `PlanLimits.ListOrder` in concert; no file changes
- [X] T002 [P] Check UI reference pages `UILib/ecommerce_payments.html`, `UILib/widgets.html`, `UILib/table_basic.html`, `UILib/buttons.html`, `UILib/badges_labels.html` and confirm that a new UI pattern is not needed; no file changes
- [X] T003 [P] View current entry points `Portal/Services/Billing/BillingPlanCatalogService.cs`, `Portal/Models/Settings/SettingsModels.cs`, `Portal/Data/ApplicationDbContext.cs`, `Database/dbo/Tables/PlanLimits.sql`, `Database/dbo/PostDeployment/SeedSettings.sql`; no file changes

---

## Phase 2: Foundational (Scheme, Model and Common Basis)

**Appointment**: add a common DB/EF foundation without which both user stories cannot be implemented.

**Critical: You cannot start a user story work until this phase is complete.

- [X] T004 Add schema/model regression tests for `PlanLimit.ListOrder` and default `1000` in `Portal.Tests/Settings/FB041_PlanLimitOrderSchemaTests.cs`
- [X] T005 Add Database project text checks for `PlanLimits.ListOrder`, `DF_PlanLimits_ListOrder` and no EF migrations in `Portal.Tests/Settings/FB041_PlanLimitOrderSchemaTests.cs`
- [X] T006 Add the `[ListOrder] INT NOT NULL CONSTRAINT [DF_PlanLimits_ListOrder] DEFAULT (1000)` column to `Database/dbo/Tables/PlanLimits.sql`
- [X] T007 Add property `ListOrder` with default `1000` to `Portal/Models/Settings/SettingsModels.cs`
- [X] T008 Configure EF Core mapping default value for `PlanLimit.ListOrder` in `Portal/Data/ApplicationDbContext.cs`
- [X] T009 [P] Update baseline settings test data for `PlanLimit.ListOrder` in `Portal.Tests/Settings/SettingsTestData.cs`
- [X] T010 [P] Update billing test data helpers so that seeded `PlanLimit` rows can specify `ListOrder`, in `Portal.Tests/Billing/BillingTestData.cs`

**Checkpoint: `PlanLimits.ListOrder` exists in the Database project, EF model and test data.

---

## Phase 3: User Story 1 - Compare tariff limits in understandable order (Priority: P1)

**Purpose**: User opens `Subscription` and sees the same order of limits in Free/Basic/Gold. cards

**Independent verification**: open `/Billing/Plans` and check the order of the labels in the `Limits` block of each card: `Monthly Messages`, `Active Chats`, `Monthly Chat Link Sends`, `Monthly Sms Messages`, `Campaign Contacts`, Z`Campaign Parallel Threads`.

### Tests / Verification for User History 1

- [X] T011 [P] [US1] Add backend test for order `BillingPlanCatalogService` by `ListOrder` in `Portal.Tests/Billing/FB041_SubscriptionLimitOrderTests.cs`
- [X] T012 [US1] Add backend regression test/diagnostic assertion that sorting by `ListOrder` does not introduce additional per-plan requests and N+1 query pattern, in `Portal.Tests/Billing/FB041_SubscriptionLimitOrderTests.cs`
- [X] T013 [P] [US1] Add Playwright UI test for order labels in `/Billing/Plans` and mobile overflow in `Portal.UiTests/FB-041-subscription-limits-order.cs`
- [X] T014 [US1] Add seed helper for six MVP limits with `ListOrder` in `Portal.UiTests/FB-041-subscription-limits-order.cs`

### Implementation of user history 1

- [X] T015 [US1] Change sorting `Limits` from `LimitKey` to `ListOrder`, then `LimitKey`, then `Id`Z to `Portal/Services/Billing/BillingPlanCatalogService.cs`
- [X] T016 [US1] If necessary, add stable `data-testid`/locators for limit rows without changing the visible UI to `Portal/Views/BillingPlans/Index.cshtml`
- [X] T017 [ZUS1] Verify that `BillingPlanCardViewModel` does not disclose `ListOrder` as user text in `Portal/Models/Billing/BillingPlanViewModels.cs`
- [X] T018 [US1] Perform manual UI check `/Billing/Plans` on desktop/mobile: no overlays, save action/status controls,existing subscription POST forms, antiforgery token and confirmation dialog without behavior change; no file changes

**Checkpoint: User history 1 is functional and verifiable independently through service test and UI test.

---

## Phase 4: User History 2 - Manage order through tariff data (Priority: P1)

**Purpose**: The order of tariff limits is maintained through `PlanLimits.ListOrder` data, not through hardcoded UI dictionary.

**Independent verification**: change `ListOrder` in the test base and make sure that `Subscription` follows the data; legacy/default rows are displayed after six MVP limits.

### Tests / Verification for User History 2

- [X] T019 [US2] Add a backend test proving that the non-alphabetic `ListOrder` changes the display order without changing plan order/actions, to `Portal.Tests/Billing/FB041_SubscriptionLimitOrderTests.cs`
- [X] T020 [US2] Add backend test for default/legacy `ListOrder = 1000` and tie fallback ZZXPH1ZZ/ZZXPH2ZZ in `Portal.Tests/Billing/FB041_SubscriptionLimitOrderTests.cs`
- [X] T021 [P] [US2] Add seed verification test for `MonthlyMessages`..`CampaignParallelThreads` order 1..6 to `Database/dbo/PostDeployment/SeedSettings.sql` via `Portal.Tests/Settings/FB041_PlanLimitOrderSchemaTests.cs`

### Implementation of user history 2

- [X] T022 [ZUS2] Update table variable `@PlanLimits` in `Database/dbo/PostDeployment/SeedSettings.sql` by adding a `[ListOrder]` column
- [X] T023 [US2] Update `INSERT INTO @PlanLimits` to `Database/dbo/PostDeployment/SeedSettings.sql` with order 1..6 for Free/Basic/Gold
- [X] T024 [US2] Update `MERGE [dbo].[PlanLimits]` to `Database/dbo/PostDeployment/SeedSettings.sql` so that `UPDATE` and `INSERT` retain `ListOrder`
- [X] T025 [US2] Verify that `UsageLimitDisplaySettings.SortOrder` is not used for Subscription ordering and does not change to `Database/dbo/PostDeployment/SeedSettings.sql`; no file changes

**Checkpoint**: User Stories 1 and 2 work independently, and the order is managed by the tariff data in the database.

---

## Final Phase: Polish and Cross-cutting Concerns

**Appointment**: Final check, Database workflow, UI checks and closeout.

- [X] T026 [P] Check no direct `playwright.Chromium.LaunchAsync(...)` calls in `Portal.UiTests/FB-041-subscription-limits-order.cs`; no file changes
- [X] T027 [P] Check the absence of new secrets, connection strings, tokens and real provider identifiers in the modified files `Portal/`, `Database/`, `Portal.Tests/`, `Portal.UiTests/`; no file changes
- [X] T028 Verify compliance with `docs/Portal-UI-Conventions.md` and UILib references for `/Billing/Plans` without copying demo dependencies from `UILib/` and confirm that existing subscription POST/antiforgery/confirmation patterns have not changed; no file changes
- [X] T029 Perform backend tests `dotnet test Portal.Tests/Portal.Tests.csproj --filter "FB041|BillingPlanCatalog|SettingsDbMapping|PlanLimit" -p:StaticWebAssetsEnabled=false`; no file changes
- [ ] T030 Minimum build of `dotnet build Portal.sln`; no file changes
- [X] T031 Check availability of `http://localhost:64921/Chats`; if Portal is not running, raise `docker compose -f Util/docker-compose.yml up --build -d`; no file changes
- [X] T032 Run UI tests `dotnet test Portal.UiTests/Portal.UiTests.csproj --settings Portal.UiTests/portal-ui.local.runsettings --filter FullyQualifiedName~FB_041_subscription_limits_order`; no file changes
- [X] T033 If compose stack was raised only for UI tests, stop `docker compose -f Util/docker-compose.yml down`; no file changes
- [ ] T034 Check Database schema compare/sync plan for remote target database: only `dbo.PlanLimits.ListOrder` and default constraint, no destructive changes; no file changes
- [X] T035 Perform post-sync verification query from `specs/FB-041-subscription-limits-order/quickstart.md` or lock blocker access to remote target DB; no file changes
- [X] T036 Update `specs/FB-041-subscription-limits-order/quickstart.md` with actual results of build/backend/UI/Database checks or blocker
- [ ] T037 After successful checks, update only the item `FB-041` in `docs/Feature-Backlog.md` with `[ ]` on `[x]`; if the blocker remains, leave the item open and describe the blocker in `specs/FB-041-subscription-limits-order/quickstart.md`

---

## Dependencies and implementation

- **Setup (Phase 1)**: no dependencies
- **Foundational (Phase 2)**: Depends on Setup and blocks both user stories
- **US1 (Phase 3)**: depends on Foundational; gives user-visible order in `/Billing/Plans`
- **US2 (Phase 4)**: depends on Foundational; can be performed in parallel with US1 after T004-ZT010, except for the final check of the overall result
- **Final phase.**: After the selected amount of user stories

## Parallel opportunities

- **Setup**: T002 and T003 can be executed in parallel after T001
- **Foundational**: T004, T009 and T010 can be run in parallel; T005 uses the same test file asT004; T006-T008 depend on the solutions of schema/model and must be coordinated among themselves.
- **US1**: T011 and T013 can be run in parallel; T012 uses the same backend test file asT011; T014 depends on the structure of the UI test; T015-ZT017 goes after the schema/model foundation
- **US2**: T021 can be executed in parallel with ZZXPH1ZZ/ZZXPH2ZZ; T019 and T020 use one test file; T022-T024 run sequentially in one SQL seed file
- **Polish**: T026-T028 can be executed in parallel; T029-T035 depends on the completed implementation

## Implementation strategy

### MVP first

1. Complete Phase 1
2. Complete Phase 2
3. Complete Phase 3 / US1
4. Check that `/Billing/Plans` shows the correct order for seeded test data

### Incremental delivery

1. Foundation ready: schema/model/test data synchronized
2. US1 is ready: catalog and UI show the correct order
3. US2 ready: seed/backfill and fallback confirm DB-backed order management
4. Final build/backend/UI/Database checks

## Notes

- Do not add EF migrations or Code First schema workflow.
- Do not add a new UI framework, icon pack, frontend build pipeline, admin reorder UI or external workflow.
- `UsageLimitDisplaySettings.SortOrder` remains for `/Usage` and should not be a source of order for Subscription cards.
- UI labels remain current; FB-041 changes order, not copy.
- Runtime service debug panel is not used.
- After successful implementation, the backlog item `FB-041` must be closed in `docs/Feature-Backlog.md` until the final commit.
