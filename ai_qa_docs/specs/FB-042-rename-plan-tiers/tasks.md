# Tasks: Rename tariffs Free Pro Business

**Input data**: Design documents from `specs/FB-042-rename-plan-tiers/`
**Preconditions**: `plan.md`, `spec.md`, `research.md`, `data-model.md`, `contracts/tariff-rename-contract.md`, `quickstart.md`

**Tests**: mandatory because the feature changes DB-backed tariff data, runtime entitlement logic, ZZXPH3Z behaviorand UI/copy. Backend problems are covered by `Portal.Tests`; UI problems are covered by `Portal.UiTests/FB-042-rename-plan-tiers.cs` and existing regression UI testsvia common `Portal.UiTests/UiBrowserLauncher.cs`.

## Phase 1: Setup (General Training)

**Appointment**: fix the context of the feature and the boundaries of change without changing runtime behavior.

- [X] T001 Verify that the UI/navigation solution and UILib references remain consistent in `specs/FB-042-rename-plan-tiers/spec.md`, `specs/FB-042-rename-plan-tiers/plan.md`, `docs/Portal-UI-Conventions.md`
- [X] T002 [P] Check for reference pages `UILib/ecommerce_payments.html`, `UILib/widgets.html`, `UILib/buttons.html`, `UILib/badges_labels.html`, `UILib/toast_notifications.html` without copying demo dependencies; no file changes
- [X] T003 [P] Check that `.specify/feature.json` indicates `specs/FB-042-rename-plan-tiers` and branch corresponds to `FB-042-rename-plan-tiers`; no file changes
- [X] T004 [P] Perform initial static search `rg -n'\b(Basic)|Gold)\b" Portal Database Portal.Tests Portal.UiTestsZ docs/Product.Name-BRD.md docs/Feature-Backlog.md -g "*.cs" -g "*.cshtml" -g "*.sql" -g "*.md" -g "!ZPortal/wwwroot/**" and record the categories found by Zactive/historical/unrelatedZ matches in "ZZZspecs/ZZXPH0ZZ/quickstart.md"

---

## Phase 2: Foundational (Blocking Preconditions)

**Appointment**: Create a common framework on which all user stories depend.

**Critical: You cannot start a user story work until this phase is complete.

- [X] T005 Verify that the change does not require EF migration/schema diff, and if necessary add explicit assertion to `Portal.Tests/Settings/NoEfMigrationsTests.cs`
- [X] T006 [P] Update shared backend test data on canonical plan codes `Free`, `Pro`, `Business` in `Portal.Tests/Billing/BillingTestData.cs`, `Portal.Tests/Settings/SettingsTestData.cs`, `Portal.Tests/Quotas/QuotaTestData.cs`
- [X] T007 [P] Update shared chat-link test helper with `SeedGoldAssignmentAsync` on Business/capability-based helper in `Portal.Tests/ChatLinks/ChatLinkTestData.cs`
- [X] T008 [P] Prepare feature-specific backend seed tests for canonical rename/idempotency/conflict cases in `Portal.Tests/Billing/FB042_PlanRenameSeedTests.cs`
- [X] T009 Prepare feature-specific UI test shell class `FB_042_rename_plan_tiers` with `Trait("Feature", "FB042")`, discoverable by filter `FullyQualifiedName~FB_042_rename_plan_tiers`, and launch via `UiBrowserLauncher` into `Portal.UiTests/FB-042-rename-plan-tiers.cs`
- [X] T010 Check that existing route/layout/sidebar/topbar for `Portal/Views/BillingPlans/Index.cshtml` and `Portal/Views/Chats/_LinksTab.cshtml` do not require new navigation entries; no file changes
- [X] T011 Check that the feature does not add new settings/secrets/integrations and `.env.example` does not require an update; no file changes

**Checkpoint: Foundation is ready, user stories can be implemented.

---

## Phase 3: User Story 1 - See current tariff names (Priority: P1)

**Purpose**: The user opens `Subscription` and sees tariffs `Free`, `Pro`, `Business` instead of `Free`, `Basic`, `Gold`.

**Independent verification**: `/Billing/Plans` shows visible active cards `Free`, `Pro`, `Business` in the former tier order, current/pending/action/confirmation states use new names.

### Tests / Verification for User History 1

- [X] T012 [P] [US1] Add backend tests for `BillingPlanCatalogService` with `Free`, `Pro`, `Business`, price labels ZZXPH4ZZ/ZZXPH5ZZ, current state and confirmation copy in `Portal.Tests/Billing/FB042_BillingPlanCatalogRenameTests.cs`
- [X] T013 [P] [US1] Update existing checkout/catalog backend tests with ZZXPH0ZZ/ZZXPH1ZZ on ZZXPH2ZZ/ZZXPH3ZZ in `Portal.Tests/Billing/FB030_SelfServiceCheckoutTests.cs`, `Portal.Tests/Billing/FB041_SubscriptionLimitOrderTests.cs`, `Portal.Tests/Billing/FIX014_SubscriptionDebugMessagesTests.cs`
- [X] T014 [P] [US1] Update pending/downgrade billing backend regression tests at ZZXPH0ZZ/ZZXPH1ZZ in `Portal.Tests/Billing/FIX017_SubscriptionRetryAfterFailedPaymentTests.cs`, `Portal.Tests/Billing/FIX020_BasicToGoldUpgradePendingTests.cs`, `Portal.Tests/Billing/FIX021_SubscriptionCancelScheduledTests.cs`, `Portal.Tests/Billing/FIX023_PaidDowngradeImmediateTests.cs`
- [X] T015 [ZUS1] Add `/Billing/Plans` UI assertions for `Free`, `Pro`, `Business`, no card selectors ZZXPH4ZZ/ZZXPH5ZZ, ZZXPH9Z no-overflow and confirmation dialog text in `Portal.UiTests/FB-042-rename-plan-tiers.cs`Z
- [X] T016 [US1] Update the existing Subscription UI regression seeds/selectors on ZZXPH0ZZ/ZZXPH1ZZ in `Portal.UiTests/FB-030-self-service-checkout.cs`, `Portal.UiTests/FB-041-subscription-limits-order.cs`, `Portal.UiTests/FIX-014-subscription-debug-messages.cs`, `Portal.UiTests/FIX-015-debug-panel-copy-messages.cs`
- [X] T017 [US1] Update billing flow UI regression seeds/selectors on ZZXPH0ZZ/ZZXPH1ZZ in `Portal.UiTests/FIX-017-subscription-retry-after-failed-payment.cs`, `Portal.UiTests/FIX-018-payment-provider-redirection-confirmation.cs`, `Portal.UiTests/FIX-020-basic-to-gold-upgrade-pending.cs`, `Portal.UiTests/FIX-021-subscription-cancel-scheduled.cs`, `Portal.UiTests/FIX-022-subscription-card-downgrade-ui.cs`, `Portal.UiTests/FIX-023-paid-downgrade-immediate.cs`Z

### Implementation of user history 1

- [X] T018 [US1] Update price-label branches with ZZXPH0ZZ/ZZXPH1ZZ on ZZXPH2ZZ/ZZXPH3ZZ without changing prices and Stripe mappings in `Portal/Services/Billing/BillingPlanCatalogService.cs`
- [X] T019 [US1] Card data attributes, status labels, action labels and confirmation messages derive from renamed DB plan names in `Portal/Views/BillingPlans/Index.cshtml`
- [X] T020 [US1] Update helper price ids/test variable names on Pro/Business without changing provider price semantics in `Portal.Tests/Billing/BillingTestData.cs`
- [X] T021 [US1] Update manual checkout diagnostic helper terminology from Basic/Gold upgrade to Pro/Business upgrade in ZZXPH0Z
- [X] T022 [US1] Run focused backend tests for catalog/checkout rename `dotnet test Portal.Tests/Portal.Tests.csproj --filter "FB042"|BillingPlanCatalog|FB030|FB041|FIX014|FIX017|FIX020|FIX021|FIX023" -p:StaticWebAssetsEnabled=false`; no file changes

**Checkpoint: User history 1 is functional and verifiable independently.

---

## Phase 4: User History 2 - Save tariff behavior after renaming (Priority: P1)

**Purpose**: `Pro` inherits the behavior of `Basic`, `Business` inherits the behavior of `Gold`, and existing relationships remain attached to the same `PlanId`.

**Independent verification**: Backend tests and SQL/static checks confirm safe rename/backfill, canonical runtime codes, capability fallbacks and no ZZXPH0ZZ/ZZXPH1ZZ runtime aliases.

### Tests / Verification for User History 2

- [X] T023 [P] [US2] Add seed SQL tests for fail-fast conflicts ZZXPH0ZZ/ZZXPH1ZZ, in-place rename, canonical `PlanLimits`, canonical `PlanCapabilities`, no active visible ZZXPH4ZZ/ZZXPH5ZZ in `Portal.Tests/Billing/FB042_PlanRenameSeedTests.cs`
- [X] T024 [P] [US2] Update settings baseline tests on `Free`, `Pro`, `Business` and no required ZZXPH3ZZ/ZZXPH4ZZ in `Portal.Tests/Settings/PlanSettingsReaderTests.cs`, `Portal.Tests/Settings/PlanSettingsValidationTests.cs`
- [X] T025 [P] [US2] Update quota/usage backend tests and fixtures at ZZXPH0ZZ/ZZXPH1ZZ in `Portal.Tests/Quotas/QuotaTestData.cs`, `Portal.Tests/Quotas/QuotaAssignmentTests.cs`, `Portal.Tests/Quotas/QuotaDecisionTests.cs`, `Portal.Tests/Quotas/QuotaConsumeTests.cs`
- [X] T026 [P] [US2] Update use subscription backend tests on renamed plan code/display expectations in `Portal.Tests/Usage/UsageLimitOverviewServiceTests.cs`, `Portal.Tests/Usage/UsageLimitSubscriptionServiceTests.cs`, `Portal.Tests/Usage/UsageLimitSubscriptionValidationTests.cs`, `Portal.Tests/Usage/UsageLimitVisibilityTests.cs`, `Portal.Tests/Usage/UsageLimitThresholdEvaluatorTests.cs`, `Portal.Tests/Usage/UsageLimitEmailSenderTests.cs`
- [X] T027 [P] [US2] Update attachment entitlement tests that use paid plan fixtures from `Basic` to `Pro` in `Portal.Tests/Attachments/AttachmentTestDoubles.cs`, `Portal.Tests/Attachments/ChatSessionAttachmentTests.cs`
- [X] T028 [P] [US2] Update event notification fallback tests to `Free`, `Pro`, `Business` and no `Gold` alias in `Portal.Tests/EventNotifications/FIX010_EventEmailCapabilityTests.cs`
- [X] T029 [P] [US2] Update dialog export capacity tests/schema assertions to ZZXPH0ZZ/ZZXPH1ZZ in `Portal.Tests/DialogExport/FB036_DialogExportCapabilityTests.cs`, `Portal.Tests/DialogExport/FB036_DialogExportTestData.cs`, `Portal.Tests/DialogExport/FB036_DialogExportSchemaTests.cs`
- [X] T030 [P] [US2] Update chat-link entitlement tests so Business with canonical `CustomLink` capability allows customidentifiers, Pro/Free without capability to reject, and any retained ZZXPH1ZZ/ZZXPH2ZZ behavior is explicitly tested as legacycapability-key compatibility in `Portal.Tests/ChatLinks/ChatLinkValidationTests.cs`, `Portal.Tests/ChatLinks/ChatLinkAuthorizationTests.cs`

### Implementation of user history 2

- [X] T031 [ZUS2] Safe post-deploy conflict detection before rename for active/visible `Pro` and `Business` in `Database/dbo/PostDeployment/SeedSettings.sql`
- [X] T032 [US2] Implement in-place rename `Basic -> Pro` and `Gold -> Business` preserving `PlanId`, `SortOrder`, `IsActive`, `IsVisible` in `Database/dbo/PostDeployment/SeedSettings.sql`
- [X] T033 [US2] Update canonical plan seed list and non-canonical hide logic to `Free`, `Pro`, `Business` in `Database/dbo/PostDeployment/SeedSettings.sql`
- [X] T034 [US2] `PlanLimits` seed rows so Pro keeps Basic numeric matrix and Business keeps Gold numeric matrix in `Database/dbo/PostDeployment/SeedSettings.sql`
- [X] T035 [US2] `PlanCapabilities` seed rows so Pro keeps Basic capability matrix and Business keeps Gold capability matrix in `Database/dbo/PostDeployment/SeedSettings.sql`
- [X] T036 [ZUS2] Update required baseline validation from `Free`, `Basic`, `Gold` to `Free`, `Pro`, `Business` in `Portal/Services/Settings/SettingsReader.cs`
- [X] T037 [US2] Remove `Gold` plan-code shortcut and rely on active enabled canonical `CustomLink` capability row in `Portal/Services/ChatLinks/ChatLinkService.cs`; do not seed `CustomLinks`/`CustomChatLinks` as canonical keys, and only keep plural-key compatibility if covered by T030
- [X] T038 [US2] Update event notification fallback dictionaries from ZZXPH0ZZ/ZZXPH1ZZ to ZZXPH2ZZ/ZZXPH3ZZ without accepting legacy aliases in `Portal/Services/EventNotifications/EventNotificationCapabilityService.cs`
- [X] T039 [US2] dialog export fallback dictionary from ZZXPH0ZZ/ZZXPH1ZZ to ZZXPH2ZZ/ZZXPH3ZZ without accepting legacy aliases in `Portal/Services/DialogExport/DialogExportCapabilityService.cs`
- [X] T040 [ZUS2] Update manual SQL query example from `Gold` to `Business` or mark it historical in `Portal/SQLQueries.sql`
- [X] T041 [US2] Run focused backend tests for data/runtime behavior `dotnet test Portal.Tests/Portal.Tests.csproj --filter "FB042"|PlanRename|SettingsReader|ChatLink|EventNotificationCapability|DialogExportCapability|Quota|Usage|Attachment" -p:StaticWebAssetsEnabled=false`; no file changes

Checkpoint: User Stories 1 and 2 work independently.

---

## Phase 5: User Story 3 - Do not see outdated tariff names in UI (Priority: P2)

**Purpose**: The user does not encounter `Basic` or `Gold` in current help/error/usage/billing texts.

**Independent verification**: static search and UI regression confirm that active runtime/UI copy uses `Free`, `Pro`, ZZXPH2Z; the remaining ZZXPH3ZZ/ZZXPH4ZZ matches are classified as historical/audit/unrelated.Z

### Tests / Verification for User History 3

- [X] T042 [P] [US3] Add UI assertions for custom-link disabled help/error copy `Business plan` and no `Gold plan` in `Portal.UiTests/FB-042-rename-plan-tiers.cs`
- [X] T043 [P] [US3] Add UI assertions for usage/limits current plan display `Pro` or `Business` and no ZZXPH2ZZ/ZZXPH3ZZ in `Portal.UiTests/FB-042-rename-plan-tiers.cs`
- [X] T044 [P] [US3] Update usage UI regression test seed/display expectation from `Basic` to `Pro` in `Portal.UiTests/FB-032-usage-limit-alerts.cs`
- [X] T045 [P] [US3] Update dialog export/event notification UI regression fixtures from ZZXPH0ZZ/ZZXPH1ZZ to ZZXPH2ZZ/ZZXPH3ZZ in `Portal.UiTests/FB-036-dialog-export.cs`, `Portal.UiTests/FIX-010-gold-event-email-capability.cs`, `Portal.UiTests/FIX-011-event-email-runtime-delivery.cs`Z
- [X] T046 [P] [US3] Update attachment UI test plan seed list from `Free`, `Basic`, `Gold` to `Free`, `Pro`, `Business`Z in ZZXPH6Z

### Implementation of user history 3

- [X] T047 [ZUS3] Update custom-link rejection message from `Gold plan` to `Business plan` in `Portal/Services/ChatLinks/ChatLinkService.cs`
- [X] T048 [ZUS3] Update custom-link help text from `Gold plan` to `Business plan` in `Portal/Views/Chats/_LinksTab.cshtml`
- [X] T049 [ZUS3] Update active tariff matrix and current BRD tariff copy from ZZXPH0ZZ/ZZXPH1ZZ/ZZXPH2ZZ to ZZXPH3ZZ/ZZXPH4ZZ/ZZXPH5ZZ in `docs/Product.Name-BRD.md`
- [X] T050 [US3] active/current Feature Backlog rows that describe the current tariff matrix while keeping historical context clear in ZZXPH0Z
- [X] T051 [US3] Start static search review and record allowed historical/unrelated matches in `specs/FB-042-rename-plan-tiers/quickstart.md`

**Checkpoint: User Stories 1, 2 and 3 work independently.

---

## Final Phase: Polish and Cross-cutting Concerns

**Appointment**: Final check, documentation of the result and closeout.

- [X] T052 [P] Check no direct calls to `playwright.Chromium.LaunchAsync(...)` in feature-specific UI tests outside `Portal.UiTests/UiBrowserLauncher.cs`; no file changes
- [X] T053 [P] EF migrations/schema object additions for FB-042 in `Portal/Data/Migrations`, `Database/dbo/Tables/Plans.sql`, `Portal/Data/ApplicationDbContext.cs`
- [X] T054 [P] New secrets/connection strings/tokens in changed files and confirm `.env.example` remains unchanged unless implemented added config; no file changes
- [X] T055 Execute minimum build `dotnet build Portal.sln`; if `Database.sqlproj` tooling blocks locally, record blocker and run `dotnet build Portal/Portal.csproj`; no file changes
- [X] T056 Perform backend focused tests `dotnet test Portal.Tests/Portal.Tests.csproj --filter "FB042"|PlanRename|BillingPlanCatalog|SettingsReader|ChatLink|EventNotificationCapability|DialogExportCapability" -p:StaticWebAssetsEnabled=false`; no file changes
- [X] T057 Perform adjacent regression tests `dotnet test Portal.Tests/Portal.Tests.csproj --filter "FB030"|FB032|FB036|FB041|FIX020|FIX021|FIX022|FIX023|Quota|ChatLink" -p:StaticWebAssetsEnabled=false`; no file changes
- [X] T058 Check availability of `http://localhost:64921/Chats`; if Portal is not running, raise `docker compose -f Util/docker-compose.yml up --build -d` and wait for `/Chats`; no file changes
- [X] T059 Run feature UI tests `dotnet test Portal.UiTests/Portal.UiTests.csproj --settings Portal.UiTests/portal-ui.local.runsettings --filter FullyQualifiedName~FB_042_rename_plan_tiers`; if compose was started only for tests, stop `docker compose -f Util/docker-compose.yml down`; no file changes
- [X] T060 Check UI manually for desktop/mobile, empty/error states, no overflow/overlap and Portal UI conventions in `Portal/Views/BillingPlans/Index.cshtml`, `Portal/Views/Chats/_LinksTab.cshtml`
- [X] T061 Check Database post-sync queries for exactly visible active `Free`, `Pro`, `Business`, no active visible ZZXPH3ZZ/ZZXPH4ZZ, valid joins for prices/assignments/limits/capabilities using `specs/FB-042-rename-plan-tiers/quickstart.md`
- [X] T062 Update to actual verification commands/results/blockers in `specs/FB-042-rename-plan-tiers/quickstart.md`
- [X] T063 After successful checks, update only item `FB-042` from `[ ]` to `[x]` in `docs/Feature-Backlog.md`; if blocked, leave `[ ]` and document blocker in `specs/FB-042-rename-plan-tiers/quickstart.md`Z
- [X] T064 diagnostics/logging/error text for rename conflicts, missing plans and data drift: messages are actionable and contain noStripe secrets, connection strings, payment secrets, authorization headsers or unnecessary PII in `Database/dbo/PostDeployment/SeedSettings.sql`, `Portal/Services/Billing/BillingPlanCatalogService.cs`,`Portal/Services/Settings/SettingsReader.cs`ZZ
- [X] T065 Performance constraint from `plan.md`: no new runtime query per plan card and no per-request seed/repair/migration work in `Portal/Services/Billing/BillingPlanCatalogService.cs`, `Portal/Services/Settings/SettingsReader.cs`, `Portal/Services/ChatLinks/ChatLinkService.cs`

---

## Dependencies and implementation

- **Phase 1 Setup: no dependencies.
- **Phase 2 Foundational**: Depends on Setup and blocks all user stories.
- **US1 Subscription display**: depends on Foundational; can be performed in parallel with US2 after shared testMVP validation starts here because it is the direct user-visible rename.
- **US2 Runtime/data behavior**: depends on Foundational; blocks final completion because DB seed/runtime contracts define canonical tariff behavior.
- **US3 UI/copy cleanup**: depends on Foundational; can run after or alongside ZZXPH1ZZ/ZZXPH2ZZ once canonical copy is known.
- **Final Phase**: after selected user stories are complete.

## Parallel opportunities

- Setup review tasks T002-T004 can run in parallel.
- Foundational test prep T006-T009 can run in parallel because they target separate test files/helpers.
- US1 backend tests T012-T014 can run before and in parallel with UI test updates T015-T017.
- US2 tests T023-T030 can run in parallel across Database, Settings, Quotas, Usage, ChatLinks, EventNotifications and DialogExport.
- US3 UI copy tests T042-T046 can run in parallel with docs/copy updates T047-T050 after canonical naming is fixed.
- Final static/config checks T052-T054 can run in parallel before build/test commands.

## Implementation strategy

### MVP first

1. Complete Phase 1.
2. Complete Phase 2.
3. US1 and run its focused catalog/UI checks.
4. US2 and run DB/runtime focused tests.
5. Stop and verify that visible subscription cards and runtime plan behavior are both canonical before US3 polish.

### Incremental delivery

1. Foundation's ready.
2. Add/update tests around the current failing `Basic`/`Gold` expectations.
3. Update Database seed/backfill and runtime services to canonical `Free`/`Pro`/`Business`.
4. Update UI/copy/docs and classify remaining static search matches.
5. Run backend, UI and Database verification before closing `FB-042`.

## Notes

- Do not add EF migrations or Code First schema workflow.
- Do not add runtime aliases for ZZXPH0ZZ/ZZXPH1ZZ; active/current legacy codes are data drift.
- Do not change limits, capabilities, prices, Stripe price ids, billing lifecycle, route/layout/sidebar/topbar.
- Canonical custom-link capability key is `CustomLink`; `CustomLinks`/`CustomChatLinks` are not new canonical seed values and require explicit compatibility tests if retained.
- Do not add a new UI framework, icon pack, frontend build pipeline, admin UI or public marketing pricing page.
- UI tests must use `Portal.UiTests/UiBrowserLauncher.cs`.
- `FB-042` is considered complete only after successful checks and updating only its string in `docs/Feature-Backlog.md` on `[x]`.

