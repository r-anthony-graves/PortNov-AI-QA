---
Description: "ZFB-032 implementation objectives: Usage visibility and limit notifications"
---

# Tasks: Usage visibility and limit notifications

**Input data**: Design documents from `/specs/FB-032-usage-limit-alerts/`
**Preconditions**: [spec.md](spec.md), [plan.md](plan.md), [research.md](research.md), [data-model.md](data-model.md), [contracts/usage-visibility-contract.md](contracts/usage-visibility-contract.md), [quickstart.md](quickstart.md)

**Tests**: backend/data/service tests are required for quota visibility, subscription validation, threshold idempotency and email/auditbehavior. UI tests are mandatory because the feature adds a new page and sidebar item; all Playwright tests mustbe in `Portal.UiTests/FB-032-usage-limit-alerts.cs` and run the browser through `Portal.UiTests/UiBrowserLauncher.cs`.

**Observability**: The tasks include separate checks for Serilog events, user-facing errors via Portal notification stack, delivery audit and the absence of transcript/attachment/SMS recipient/provider-secret data in UI, email and logs.

## Phase 1: Setup

**Appointment**: Confirm input solutions and local patterns before changes to the production code.

- [X] T001 Check that `specs/FB-032-usage-limit-alerts/spec.md` captures top-level sidebar item `Usage & Limits`, email-only threshold notifications and no in-app notification UI in scope (does not change files)
- [X] T002 Check that `specs/FB-032-usage-limit-alerts/plan.md` passes constitution gates and saves the Database project as a source of truth without EF migrations.
- [X] T003 [P] Verify current quota runtime contracts in `Portal/Services/Quotas/QuotaService.cs`, `Portal/Services/Quotas/QuotaContracts.cs`, `Portal/Services/Quotas/IQuotaService.cs` (does not change files)
- [X] T004 [P] Verify current EF quota/plan models in `Portal/Models/Quotas/QuotaModels.cs`, `Portal/Models/Settings/SettingsModels.cs`, `Portal/Data/ApplicationDbContext.cs` (does not change files)
- [X] T005 [P] Verify UI/navigation conventions and references in `Portal/Views/Shared/_Navigation.cshtml`, `docs/Portal-UI-Conventions.md`, `UILib/metrics.html`, `UILib/table_basic.html`, `UILib/form_basic.html`, `UILib/notifications.html`, `UILib/toast_notifications.html` (does not change files)
- [X] T006 [P] Check existing email sender/test patterns in `Portal/Services/EmailService.cs`, `Portal/Program.cs`, `Portal.Tests/Auth/FakeEmailSender.cs`, `Portal.UiTests/UiBrowserLauncher.cs` (does not change files)

---

## Phase 2: Foundational

**Appointment**: Create a common data/service framework that blocks all user stories.

**Critical**: User story work does not start until schema/model/service contracts in this phase are ready.

- [X] T007 [P] Create a display metadata and visibility table in `Database/dbo/Tables/UsageLimitDisplaySettings.sql` with `ItemType`, `ItemKey`, `DisplayName`, `Description`, `IsCustomerVisible`, `SupportsThresholdNotifications`, Z`SortOrder`, ZZXPH8Z, timestamps, check constraints and unique active constraints
- [X] T008 [P] Create a threshold subscriptions table in `Database/dbo/Tables/UsageLimitNotificationSubscriptions.sql` with FK on `AspNetUsers`, status enum, threshold check `1..100`, unique active index `(OwnerUserId, QuotaKey)` and owner/status index
- [X] T009 [P] Create a delivery table audit/idempotency in `Database/dbo/Tables/UsageLimitNotificationDeliveries.sql` from FK to subscription/user, period fields, rendered metadata, status enum, failure category and unique index `(OwnerUserId, QuotaKey, ThresholdPercent, PeriodStartUtc, PeriodEndUtc)`
- [X] T010 Update `Database/Database.sqlproj` to include new SQL table files from `Database/dbo/Tables/UsageLimitDisplaySettings.sql`, `Database/dbo/Tables/UsageLimitNotificationSubscriptions.sql`, `Database/dbo/Tables/UsageLimitNotificationDeliveries.sql`
- [X] T011 Update seed display rows in `Database/dbo/PostDeployment/SeedSettings.sql` for `MonthlyMessages`, `MonthlyChatLinkSends`, `MonthlySmsMessages`, `Attachments`, `SmsSending`, where threshold enabled only for the first three keys
- [X] T012 [P] Add EF entities and enums to `Portal/Models/Usage/UsageLimitModels.cs` for `UsageLimitDisplaySetting`, `UsageLimitNotificationSubscription`, `UsageLimitNotificationDelivery`, item/status constants and nullable-safe fields
- [X] T013 Update `Portal/Data/ApplicationDbContext.cs`: add `DbSet` for new entities, table mapping, property lengths, status conversions/check-equivalent constraints, relationships and indexes synchronized with Database project
- [X] T014 [P] Add service/view contracts to `Portal/Services/Usage/UsageLimitContracts.cs` for `IUsageLimitOverviewService`, `IUsageLimitSubscriptionService`, `IUsageLimitThresholdEvaluator`, `IUsageLimitEligibilityService`, result records and email delivery abstractions
- [X] T015 Add display/eligibility metadata helper to `Portal/Services/Usage/UsageLimitMetadata.cs` for item types, known keys, threshold-supported keys and capability keys without hardcode Free/Basic/Gold
- [X] T016 [P] Add email masking/safe formatting helper to `Portal/Services/Usage/UsageLimitEmailAddressFormatter.cs` for UI/email/audit without disclosing the full address in the logs
- [X] T017 [P] Add common usage limits test fixtures to `Portal.Tests/Usage/UsageLimitTestData.cs` for users, plans, counters, display settings, subscriptions and fake email sender
- [X] T018 [P] Add schema/model tests to `Portal.Tests/Usage/UsageLimitSchemaTests.cs` for Database.sqlproj include, SQL constraints/indexes, seed rows, threshold flags and EF model mapping
- [X] T019 Update `Portal.Tests/Quotas/QuotaTestData.cs` if new DbSets/constructor dependencies require compatibility of existing quota tests
- [X] T020 Add basic observability constants/categories to `Portal/Services/Usage/UsageLimitLogEvents.cs` for page load, hidden filtered, subscription changes, threshold crossed, delivery sent/skipped/failed and duplicate suppressed

**Checkpoint: Foundation is ready, user stories can be implemented.

---

## Phase 3: User History 1 - View current limits and usage (Priority: P1)

**Purpose**: The account owner opens a new menu item and sees the current tariff, quantitative usage and capability states.

**Independent verification**: log in with the current tariff, open `/Usage`, check plan name, visible rows, limit/consumed/remaining/percent/current period and capacity enabled/disabled without false consumed quota.

### Tests / Verification for User History 1

- [X] T021 [P] [US1] Add service tests to `Portal.Tests/Usage/UsageLimitOverviewServiceTests.cs` for current plan, current-period counters, missing counter = 0over-limit percent > 100, no active plan empty state and capacity display without threshold eligibility
- [X] T022 [US1] Add Playwright UI tests to `Portal.UiTests/FB-032-usage-limit-alerts.cs` for sidebar entry after `Dialog Export`, `fa-pie-chart`, `/Usage` page load, visible quantitative rows, capability rows and desktop/mobile no-overflow
- [X] T023 [US1] Add controller/authorization coverage to `Portal.Tests/Usage/UsageControllerTests.cs` for authenticated-only GET `/Usage` and owner-scoped overview data

### Implementation of user history 1

- [X] T024 [P] [US1] Add view models to `Portal/Models/Usage/UsageLimitViewModels.cs`: `UsageOverviewViewModel`, `UsageLimitRowViewModel`, `UsageLimitSubscriptionViewModel`, `UsageLimitSubscriptionFormViewModel`
- [X] T025 [US1] Implement `UsageLimitOverviewService` in `Portal/Services/Usage/UsageLimitOverviewService.cs` for current effective assignment, plan limits/capabilities, current UTC month counters, missing counterfallback, ZZXPH4Z calculations
- [X] T026 [US1] Implement authenticated `GET /Usage` with owner user id from Identity, safe error handling and model population
- [X] T027 [US1] Create `Portal/Views/Usage/Index.cshtml` on ZZXPH1ZZ/INSPINIA patterns: `wrapper wrapper-content`, `ibox`, Bootstrap table/progress, capability state labels and empty/error states
- [X] T028 [US1] Update `Portal/Views/Shared/_Navigation.cshtml` by adding top-level `Usage & Limits` after `Dialog Export` with `fa fa-pie-chart` and `Html.IsSelected(controller: "Usage")`Z
- [X] T029 [US1] Register `IUsageLimitOverviewService` and related foundation services in `Portal/Program.cs`
- [X] T030 [US1] Add sanitized Serilog logging to `Portal/Services/Usage/UsageLimitOverviewService.cs` and `Portal/Controllers/UsageController.cs` for usage overview loaded/failed and missing active plan
- [X] T031 [US1] Verify that `Portal/Views/Usage/Index.cshtml` does not add in-page feature instructions/marketing copy and uses only functional UI labels (does not change files if the check passes)
- [X] T032 [US1] Update `specs/FB-032-usage-limit-alerts/quickstart.md` section UI checks if the actual selectors/test names for US1 differ from the planned ones

**Checkpoint: US1 is functional and verifiable independently.

---

## Phase 4: User History 2 - Customer Limit Visibility Management (Priority: P1)

**Purpose**: Visibility customer flag hides lines from the client without changing quota enforcement.

**Independent verification**: Mark limit/capability hidden in the data, open `/Usage` and make sure that row/form controls/subscription display is missing, and the quota consume/check continues to work.

### Tests / Verification for User History 2

- [X] T033 [P] [US2] Add visibility tests to `Portal.Tests/Usage/UsageLimitVisibilityTests.cs` for default visible fallback, hidden limit filtering, hidden capability filtering, stable sort order and display-name fallback
- [X] T034 [P] [US2] Add enforcement regression to `Portal.Tests/Quotas/QuotaConsumeTests.cs`, confirming that hidden display setting does not change allow/block behavior `QuotaService`
- [X] T035 [US2] Update `Portal.UiTests/FB-032-usage-limit-alerts.cs` with the test that hidden limit/capability is not on the `/Usage` page and do not create horizontal overflow/empty table artifacts.

### Implementation of user history 2

- [X] T036 [US2] Expand `Portal/Services/Usage/UsageLimitOverviewService.cs` by applying `UsageLimitDisplaySettings` to limits/capabilities with default-visible fallback without row
- [X] T037 [US2] Add threshold eligibility calculation to `Portal/Services/Usage/UsageLimitEligibilityService.cs`: visible, quantitative, positive finite limit, tracked counter path and `SupportsThresholdNotifications = true`
- [X] T038 [US2] Update `Portal/Models/Usage/UsageLimitViewModels.cs` so that rows contain customer display metadata, hidden-filtered sort order and `IsThresholdEligible`Z
- [X] T039 [US2] Update `Portal/Views/Usage/Index.cshtml` to prevent hidden rows from rendering, default-visible rows from having stable labels, and capability rows from showing consumed/remaining/percent
- [X] T040 [US2] Add sanitized log event to `Portal/Services/Usage/UsageLimitOverviewService.cs` for hidden quota/capability filtered without customer PII
- [X] T041 [US2] Verify that `Portal/Services/Quotas/QuotaService.cs` does not read `UsageLimitDisplaySettings` and does not use visibility in the enforcement path (does not change files if the check passes)
- [X] T042 [US2] `specs/FB-032-usage-limit-alerts/quickstart.md` schema verification notes for default visible, hidden filtering and enforcement of unaffected checks

**Checkpoint**: US1 and US2 cover the full P1 usage visibility slice.

---

## Phase 5: User History 3 - Subscription to threshold notifications (Priority: P2)

**Purpose**: The account holder creates/updates/disables email threshold subscriptions, and quota runtime sends idempotent email/audit after successful consume.

**Independent verification**: Subscribe to the eligible visible limit, bring usage to the threshold and check one delivery/audit record and one email for user/quota/period/threshold.

### Tests / Verification for User History 3

- [X] T043 [P] [US3] Add subscription service tests to `Portal.Tests/Usage/UsageLimitSubscriptionServiceTests.cs` for multi-select create/update, one active row per quota key, disable, confirmed email required and owner validation
- [X] T044 [P] [US3] Add threshold validation tests to `Portal.Tests/Usage/UsageLimitSubscriptionValidationTests.cs` for hidden, unknown, capability, zero-limit, unlimited/null and crafted foreign keys
- [X] T045 [P] [US3] Add evaluator tests to `Portal.Tests/Usage/UsageLimitThresholdEvaluatorTests.cs` for threshold crossing, duplicate/parallel suppression, hidden/ineligible subscription skipped, no confirmed email skipped and email failure no rollback
- [X] T046 [P] [US3] Add email content tests to `Portal.Tests/Usage/UsageLimitEmailSenderTests.cs` for plan/display name/threshold/consumed/limit/percent/ZZXPH1ZZ link and no transcripts, attachment contents, SMS recipients, provider secrets, internal table names
- [X] T047 [US3] Update `Portal.UiTests/FB-032-usage-limit-alerts.cs` tests for threshold form multi-select, invalid threshold, no selected limits, successful create/update, disable subscription and Portal notification stack

### Implementation of user history 3

- [X] T048 [US3] Implement `UsageLimitSubscriptionService` in `Portal/Services/Usage/UsageLimitSubscriptionService.cs` with server-side validation, active/disabled transitions, multi-select save and safe result messages
- [X] T049 Implement `UsageLimitThresholdEvaluator` in `Portal/Services/Usage/UsageLimitThresholdEvaluator.cs` with eligibility re-check, percent calculation, delivery row insert-before-send and duplicate unique-key suppression
- [X] T050 [US3] Implement `UsageLimitEmailSender` in `Portal/Services/Usage/UsageLimitEmailSender.cs` on top of the existing `IEmailSender`, confirmed account email lookup, masking and safe subject/body rendering
- [X] T051 [US3] Update `Portal/Controllers/UsageController.cs`: add `[HttpPost] /Usage/Subscriptions`, antiforgery, model validation, redirect-after-POST, TempData info/error and re-render path for validation failures
- [X] T052 [US3] Update `Portal/Controllers/UsageController.cs`: add `[HttpPost] /Usage/Subscriptions/{id}/Disable`, antiforgery, owner validation, safe not-found/forbidden behavior and TempData result
- [X] T053 [US3] Update `Portal/Views/Usage/Index.cshtml`: add form with multiple eligible quota selection, threshold input, active subscriptions list, disable POST forms and no selectable options for capabilities/hidden/zero/unlimited rows
- [X] T054 [US3] Connect shared confirmation dialog attributes for disable action in `Portal/Views/Usage/Index.cshtml` over `docs/Portal-UI-Conventions.md`, without native ZZXPH2ZZ/ZZXPH3ZZ
- [X] T055 [US3] Add Portal notification stack result messages via `TempData["InfoMessage"]`, `TempData["WarningMessage"]`, `TempData["ErrorMessage"]` in `Portal/Controllers/UsageController.cs`
- [X] T056 [US3] Integrate `IUsageLimitThresholdEvaluator` into `Portal/Services/Quotas/QuotaService.cs` after successful persisted consume/accepted overage without triggering an evaluator for rejected/rolled-back/idempotent no-op consume
- [X] T057 [US3] Update `Portal/Program.cs` by registering `IUsageLimitSubscriptionService`, `IUsageLimitThresholdEvaluator`, `IUsageLimitEmailSender`, `IUsageLimitEligibilityService` and related helpers
- [X] T058 [US3] Update `Portal.Tests/Auth/FakeEmailSender.cs` or `Portal.Tests/Usage/UsageLimitTestData.cs` so tests can check email attempts without real SMTP
- [X] T059 [ZUS3] Add sanitized Serilog logging to `Portal/Services/Usage/UsageLimitSubscriptionService.cs`, `Portal/Services/Usage/UsageLimitThresholdEvaluator.cs`, `Portal/Services/Usage/UsageLimitEmailSender.cs` for created/updated/disabled/crossed/sent/skipped/failed/duplicate events
- [X] T060 [US3] Verify that FB-032 does not add a separate in-app notification UI/page/list beyond standard operation result notifications in `Portal/Views/Usage/Index.cshtml` (does not change files if checked)

**Checkpoint: US3 is functional and verifiable independently over P1 visibility.

---

## Polish and cross-cutting concerns

**Appointment**: perform checks, synchronize documentation and close the backlog item only after successful verification.

- [X] T061 Update `specs/FB-032-usage-limit-alerts/quickstart.md` with actual build, backend tests, UI tests, schema verification and known blockers
- [X] T062 Check `.env.example`, `Portal/appsettings*.json`, `Util/docker-compose.yml` for no new real SMTP/provider secrets; if new settings do appear, replace them with secure placeholders
- [X] T063 [P] Check the absence of transcript/attachment/SMS recipient/provider secret/internal table leakage in `Portal/Services/Usage/`, `Portal/Views/Usage/Index.cshtml`, `Portal.Tests/Usage/` and email bodies
- [X] T064 Minimum build of `dotnet build Portal.sln` (does not change files)
- [X] T065 Perform backend/data tests `dotnet test Portal.Tests/Portal.Tests.csproj --filter "FullyQualifiedName~Usage"|FullyQualifiedName~Quota|FullyQualifiedName~Database" (does not change files)
- [X] T066 Check availability of UI test target `Invoke-WebRequest -UseBasicParsing http://localhost:64921/Chats` (does not change files)
- [X] T067 If Portal is not available, pick up Portal/ChatWebApp via `docker compose -f Util/docker-compose.yml up --build -d` and wait for `/Chats` (does not change files to repo)
- [X] T068 Perform UI tests `dotnet test Portal.UiTests/Portal.UiTests.csproj --settings Portal.UiTests/portal-ui.local.runsettings --filter "FullyQualifiedName~FB032"|FullyQualifiedName~UsageLimit"(does not change files)
- [X] T069 If the compose stack was only running for FB-032 UI tests, stop it `docker compose -f Util/docker-compose.yml down` (does not change files to repo)
- [X] T070 Check that feature-specific UI tests do not contain direct browser launch: `rg -n "Chromium\\.LaunchAsync" Portal.UiTests` allows calls only in `Portal.UiTests/UiBrowserLauncher.cs` (does not change files)
- [X] T071 Check desktop/mobile UI states `/Usage`: normal use, no active plan, missing counter, hidden rows, zero/unlimited ineligible rows, subscription success/error and no overlap
- [X] T072 Check compliance with `Portal/Views/Usage/Index.cshtml` and `Portal/Views/Shared/_Navigation.cshtml` `docs/Portal-UI-Conventions.md` and agreed UILib references without new UI frameworks/build pipeline (does not change files)
- [X] T073 Check Database schema compare/sync plan for remote target DB and no deletion/rewriting of ZZXPH0ZZ/ZZXPH1ZZ; fix the result in `specs/FB-032-usage-limit-alerts/quickstart.md`
- [X] T074 Verify that FB-032 has not added EF migrations and that schema changes are in `Database/Database.sqlproj` and `Database/dbo/Tables/*.sql` (does not change files)
- [X] T075 Check the absence of hardcoded tariff grid Free/Basic/Gold outside seed/test data in `Portal/Services/Usage/`, `Portal/Controllers/UsageController.cs`, `Portal/Views/Usage/Index.cshtml` (does not change files)
- [X] T076 Check observability: required serilog events and delivery audit diagnose page failures, hidden filteringsubscription changes, threshold crossing, delivery sent/skipped/failed and duplicate suppression without secrets/excess PIIchanges files
- [X] T077 After successful T064-T076 update only the `FB-032` string in `docs/Feature-Backlog.md` with `[ ]` on `[x]`; if there is a blocker, leave `[ ]` and describe the blocker in `specs/FB-032-usage-limit-alerts/quickstart.md`Z
- [X] T078 Check the final `git status --short` and make sure that staged/unstaged changes are related to FB-032 or pre-agreed spec-kit updates (does not change files)

---

## Dependencies and implementation

- **Setup (Phase 1)**: no dependencies.
- **Foundational (Phase 2)**: Depends on Setup and blocks all user stories.
- **US1 (Phase 3)**: depends on the Foundation; gives the first user value to `/Usage`.
- **US2 (Phase 4)**: depends on the Foundation and integrates with the US1 overview; together US1+US2 gives the full P1 scope.
- **US3 (Phase 5)**: Depends on US1+US2 because form options and evaluator eligibility must take visibility into account.
- **Polish: after the selected user stories volume; `docs/Feature-Backlog.md` is closed only after successful checks.

## Parallel opportunities

- T003-T006 can be performed in parallel, as it is read-only checks of different areas.
- T007-T009 can be run in parallel, as these are different SQL files; T010 depends on them.
- T012, T014, T015, T016, T017, T018 can be performed in parallel after matching schema names.
- T021 and T022 can be started in parallel after Foundation, but implementation tasks US1 go in the order T024-T030.
- T033 and T034 can be executed in parallel; T035 must take into account the final UI selectors.
- T043-T046 can be executed in parallel to implementation US3 if shared test fixtures T017 are ready.
- T061-T063 can be performed in parallel with local checks, as long as the same files do not change.

## Independent verification criteria

- **US1**: `UsageLimitOverviewServiceTests` pass; UI test opens `/Usage` through sidebar and sees current plan, quantitative rows, capability states, current period, no-overflow.
- **US2**: visibility tests pass; hidden rows are not available in UI and form data, and `QuotaService` continues the previous enforcement for the same quota key.
- **US3**: subscription/evaluator/email tests pass; crafted invalid keys rejected server-side; threshold crossing creates one delivery/audit record and does not roll back usage when email failure occurs.

## Implementation strategy

### MVP first

1. Complete Phase 1 and Phase 2.
2. Complete US1 and check `/Usage` independently.
3. For production-ready P1 scope, complete US2 prior to demonstration to the project owner.
4. After P1 go to US3 threshold subscriptions.

### Incremental delivery

1. Foundation schema/model contracts.
2. Read-only usage page.
3. Visibility filtering.
4. Subscription UI/service.
5. Runtime threshold evaluator/email/audit.
6. Full backend/UI/schema/observability verification and Feature Backlog closeout.

## Notes

- Do not add EF migrations or Code First schema workflow.
- Do not add a new UI framework, icon pack or frontend build pipeline.
- Visibility only manages customer-facing display/subscription eligibility; quota enforcement remains in `Portal/Services/Quotas/QuotaService.cs`.
- Threshold subscriptions are available only for visible quantitative positive finite limits with consumed quota path.ZZXPH0ZZ/unlimited/null capabilities, zero-limit and unlimited/null rows are not selectable and server-side rejected.
- In-app notification UI for viewing threshold notifications is not included in FB-032; standard Portal operation notifications via TempData remain in scope.
