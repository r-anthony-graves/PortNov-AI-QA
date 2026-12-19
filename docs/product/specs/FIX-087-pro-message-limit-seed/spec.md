# Bugfix specification: FIX-087 Pro Message Limit Seed

**Feature Branch**: `FIX-087-pro-message-limit-seed`
**Created.**: 2026-07-26
**Status**: Draft
**Input description**: "fix: Pro MonthlyMessages now 50 instead of BRD 3000; tests should not wipe tariff seed; local database should be cleared of test rates"

## Purpose and boundaries

- **Purpose of the user script**: The user on the `User Settings -> Subscription` page and in the runtime quota receives the Pro monthly chat message limit according to BRD: 3000 messages per month.
- **Outside the region**: Price changes, billing lifecycle, Stripe mappings, capabilities other than cleanup related test-generated plan objects, UI redesign, Database schema, env configuration, new frontend pipeline.
- **User roles affected**: Authorized user Portal on Pro/Free/Business; owner/operator who runs UI tests against local target DB.
- **BRD compliance**: `docs/Product.Name-BRD.md` section 8 tariff matrix: `Messages per month | Free 250 | Pro 3000 | Business 25000`.
- **backlog correspondence**: `docs/Feature-Backlog.md` items `FB-002`, `FB-004`, `FB-030`, `FB-032`, `FB-040`, `FB-042`; bugfix tracked as `FIX-087`.
- **Backlog closeout**: not applicable to backlog feature
- **Bug Backlog Compliance**: `docs/Bug-Backlog.md` item `FIX-087`, status open until pre/post UI trace, backend/source checks and DB cleanup verification complete.
- **Git workflow**: dedicated branch `FIX-087-pro-message-limit-seed` created before backlog/spec/tests/production changes; final commit `fix(FIX-087): protect pro message limit seed` is required.
- **MVP/US market/out-of-scope check**: in-scope MVP tariff/quota correctness; no US-market specific regulated behavior change.

## Current defect

- **Observable behavior**: Local target DB has active visible `Pro.MonthlyMessages = 50`; Subscription card can render Pro as lower than Free for monthly messages.
- **Expected behaviour**: canonical active visible tariff rows are `Free.MonthlyMessages=250`, `Pro.MonthlyMessages=3000`, `Business.MonthlyMessages=25000`; UI-test setup must not overwrite canonical monthly message limits with test-specific values.
- **Reproducibility**: always after affected UI tests run against the shared local target DB.
- **Influence on the user/business**: Pro users can be blocked at 50 chat messages/month and billing UI presents an illogical plan matrix.
- **Probable area of failure**: Playwright UI test seed helpers that upsert `Code = "Pro"` and write `MonthlyMessages = 50`; local DB accumulated non-canonical test plans and assignments.
- **Pre-fix UI evidence**: add `Portal.UiTests/FIX-087-pro-message-limit-seed.cs`; filter `FullyQualifiedName~FIX_087_pro_message_limit_seed`; expected fail because Pro card shows `50 messages Monthly Messages` instead of `3,000 messages Monthly Messages`.

## UI, navigation and coordination

- **Pages affected**: `User Settings -> Subscription`, nearest user-visible diagnostic.
- **Shapes affected**: Nope.
- **Affected tables/lists**: tariff cards `Limits` list.
- **Changes to sidebar/topbar/breadcrumbs/profile/search**: Nope.
- **UI alternatives that require harmonization**: owner explicitly requested data/test correction.
- **Selected and agreed decision**: keep existing Subscription UI and correct data source/test setup.
- **UILib reference examples**: no new UI pattern; existing cards remain unchanged.
- **Component style**: existing Razor/Bootstrap/INSPINIA tariff card rendering remains unchanged.
- **Portal UI Conventions**: no tabs/confirmation/notification changes.

## User scenarios and verification

### User history 1 - Pro limit remains canonical (Priority: P1)

The user sees and receives Pro monthly chat message limit from BRD instead of a legacy test value.

**Why is this a priority?**: this is the reported production-facing tariff/quota defect.

**Independent verification**: run the focused UI diagnostic and a direct data query/source guard; both must show Pro monthly messages as 3000.

**Acceptance scenarios**:

1. **Dano.** active visible Pro plan, ** when** Subscription card renders limits, ** then** monthly messages row shows `3,000 messages Monthly Messages`.
2. **Dano.** quota runtime checks `MonthlyMessages` for Pro, ** when** it resolves `PlanLimits`, **then** effective limit is 3000 unless an explicit user temporary override applies.
3. **Dano.** Playwright UI tests run against local target DB, ** when** they prepare Usage scenarios, **then** they do not overwrite canonical Pro monthly messages with 50.

### User history 2 - Local tariff data is clean (Priority: P2)

Owner/dev local target DB no longer contains accumulated test tariff rows outside canonical Free/Pro/Business.

**Why is this a priority?**: test-generated tariff rows make diagnostics noisy and can affect users assigned to hidden/inactive test plans.

**Independent verification**: direct read-only SQL verification shows only Free/Pro/Business in `dbo.Plans` and no plan-related rows for removed test tariffs.

**Acceptance scenarios**:

1. **Dano.** local DB before cleanup contains test plans, ** when** cleanup runs, **then** `dbo.Plans` contains only Free/Pro/Business.
2. **Dano.** related plan objects reference removed test plans, ** when** cleanup runs, **then** those related rows are removed or detached safely without schema changes.

### Border cases

- Business unlimited chat-link sends remains `2147483647` and displays as `Unlimited`.
- Pro `MonthlyChatLinkSends = 50` and `MonthlySmsMessages = 50` remain unchanged.
- Intentional isolated in-memory unit-test fixtures may use small custom limits for boundary behavior if they do not write target DB.

## Requirements

### Functional requirements

- **FR-001**: Active visible canonical plan limits MUST match BRD for all Free/Pro/Business `PlanLimits`.
- **FR-002**: Playwright UI tests MUST NOT update active `Pro.MonthlyMessages` to `50`.
- **FR-003**: Local DB cleanup MUST remove non-canonical test tariff rows and their related plan objects.
- **FR-004**: Existing Subscription rendering MUST continue to read DB-backed `PlanLimits`.

### Authorization and security

- **AUTH-001**: no new roles/policies.
- **AUTH-002**: no new POST/state-changing web action.
- **AUTH-003**: no Identity API changes.

### Data and models

- **Substances**: `Plan`, `PlanLimit`, `PlanCapability`, `PlanBillingPrice`, `UserPlanAssignment`, billing plan references.
- **Changes to ApplicationDbContext/EF Core models**: Nope.
- **Source of business data**: MS SQL `PlanLimits`; Database post-deployment seed remains canonical.
- **Business settings/tariffs/limits**: Free/Pro/Business tariff limits.
- **File configuration**: Nope.

### Database and Database Project

- **Affected Database Project Objects**: no schema change; source seed already contains canonical values.
- **SQL security bindings: not applicable.
- **Expected schema diff**: Nope.
- **Transfer/backfill/cleanup of data**: local target DB data cleanup/update required for drifted Pro limit and accumulated test plans.
- **Risks of deleting/changing existing data**: cleanup deletes local test-generated tariff rows; canonical Free/Pro/Business and their related objects are preserved.
- **Remote target database for sync**: not performed in this local fix; canonical seed can be applied through existing Database project process if remote target is drifted.
- **Checking plan after schema sync**: run read-only SQL diff against canonical plan limits after sync/cleanup.

## Observations and errors

- **Logated events**: no new runtime logging; existing quota checks log plan and quota key without secrets.
- **Runtime service debug panel**: not used.
- **User errors**: incorrect visible limit disappears after data is corrected.
- **Developer/operational errors**: focused tests and SQL verification detect future drift.

## Criteria for success

- **SC-001**: `Pro.MonthlyMessages` in local target DB is 3000 after cleanup.
- **SC-002**: All active visible Free/Pro/Business plan limits match canonical seed/BRD.
- **SC-003**: Focused UI diagnostic fails before fix and passes after cleanup/test seed fix.
- **SC-004**: Source guard confirms UI tests no longer seed `Pro.MonthlyMessages = 50` into target DB.

## Verification plan

- **Minimum local inspection**: `dotnet build Portal/Portal.csproj --no-restore`.
- **Backend checks**: focused `Portal.Tests` source guard/seed tests.
- **UI checks**: `Portal.UiTests/FIX-087-pro-message-limit-seed.cs`, desktop viewport through `UiBrowserLauncher`.
- **Pre-fix UI Verification for Bugfix**: run focused FIX-087 UI test before test seed/data fix; expected fail on Pro monthly messages value.
- **Post-fix UI Verification for Bugfix**: rerun same focused UI test after DB cleanup and test seed fix; expected pass.
- **Git branch/commit for bugfix**: branch `FIX-087-pro-message-limit-seed`; final commit `fix(FIX-087): protect pro message limit seed`.
- **Launching UI tests**: check `http://localhost:64921/Chats`; if needed run `docker compose -f Util/docker-compose.yml up --build -d`; then `dotnet test Portal.UiTests/Portal.UiTests.csproj --settings Portal.UiTests/portal-ui.local.runsettings --filter FullyQualifiedName~FIX_087_pro_message_limit_seed`.
- **Testing `.env.example`**: It doesn't apply.
- **Database checks**: read-only canonical diff before/after; no schema changes.
- **Feature Backlog Closeout: Not applicable.

## Assumptions

- The local target DB is the `portal` database used by `Portal.UiTests` runsettings.
- Cleanup of non-canonical plans is intended for accumulated local test data, not remote production without separate backup/sync approval.
