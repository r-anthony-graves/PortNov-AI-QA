# Fee specification: Renaming tariffs Free Pro Business

**Feature Branch**: `FB-042-rename-plan-tiers`
**Created.**: 2026-06-03
**Status**: Draft
**Input description**: "Free Basic Gold rates should be renamed Free Pro Business, respectively. Need to.Check if the logic somewhere relies on these names and adjust if necessary. Also check and change.UI.

## Purpose and boundaries

- **Purpose of the user script**: an authorized Portal user must see the current `Free` tariff line,`Pro`, `Business` in all billing/usage/UI scenarios instead of the previous line of `Free`, `Basic`, `Gold`, and runtime logicshall continue to apply the same limits and facilities to the respective tariff levels.
- **Outside the region**: changes in prices, limits, capabilities, Stripe price identifiers, billing ZZXPH0Z behavior,creation of new tariff levels, new admin UI for tariff management, public marketing pricing page, new fronten d dframework or frontend pipeline.
- **User roles affected**: Authorized Portal user who watches `Subscription`, usage/limits and tariff-dependent prompts; project owner/operator who synchronizes DB-backed tariff data through the `Database` project.
- **BRD compliance**: clarifies [docs/Product.Name-BRD.md](Z../../docs/Product.Name-BRD.md), section 5.0 General architectural requirements: configuration in the databaseSections 5.1, 5.2.2, 5.8.1, 6.6, 8 and 9, where tariff names should be transferred from ZZXPH0ZZ/ZZXPH1ZZ/ZZXPH2ZZ to ZZXPH3ZZ/ZZXPH4ZZ/ZZXPH5ZZ withoutChanges to the MVP-matrix of limits and opportunities.
- **backlog correspondence**: implements [FB-042: Tariff Rename Free/Basic/Gold](../../docs/Feature-Backlog.md); relies on `ZFB-002:Settings, tariffs and limits in the database", "ZFB-004: Tariffs and quotas", "ZFB-030: tariff selection and self-servicecheckout', `ZFB-032: Usage visibility and limit notifications', `FB-040: Chat and SMS Message Quotas' and `ZFB-041:The order of limits in the Subscription card.
- **Backlog closeout**: After successful implementation of item `FB-042` in `docs/Feature-Backlog.md` should be updated to `[x]` until final commit; if blocker is expected, item remains open and blocker is fixed.
- **Bug Backlog Compliance**: Not applicable.
- **Git workflow**: The current branch `FB-042-rename-plan-tiers` created a pre-specify hook prior to changing the spec/checklist artifacts.
- **MVP/US market/out-of-scope check**: The feature is included in the MVP for the U.S. market because tariff names are part of the user's billing/usage UX; out-of-scope billing items from the Section 10 BRD are not affected.

## Current context and baseline

- Current DB-backed tariffs seedd are `Free`, `Basic`, `Gold`; the new line should be `Free`, `Pro`, `Business`.
- The renaming should update existing tariff records rather than create parallel new visible plans: `Basic` becomes `Pro`, `Gold` becomes `Business`, `Free` remains `Free`.
- Existing `PlanId` for renamed tariffs should be stored where the line already exists so that `UserPlanAssignments`, `PlanLimits`, `PlanCapabilities`, `PlanBillingPrices`, checkout intentions and billing subscriptions do not lose touch.
- Static review revealed clear dependencies on old names in seed SQL, baseline validation, Subscription price/actioncopy, custom-link entitlement copy, fallback capability dictionaries, backend tests and UI tests. These dependencies shouldbe revised as part of the feature.
- Limit values and capabilities remain the same: `Pro` inherits the current `Basic` matrix, `Business` inherits the current `Gold` matrix.

## Clarifications

### Session 2026-06-03

- Q: What if the target database already has active/visible `Pro` or `Business` before renaming legacy tariffs? A: Fail fast: seed/backfill diagnoses conflict and does not make merge/hide automatically.
- Q: Should runtime after DB rename accept legacy ZZXPH0ZZ/ZZXPH1ZZ as aliases for ZZXPH2ZZ/ZZXPH3ZZ? A: No aliases: after DB rename runtime accepts only ZZXPH4ZZ/ZZXPH5ZZ/ZZXPH6ZZ; legacy ZZXPH7ZZ/ZZXPH8ZZ are data drift.

## UI, navigation and coordination

- *Pages affected**: existing `/Billing/Plans` (`Subscription`), existing usage/limits page from FB-032, existing Chats link settings UIwhere custom links mention the top plan, and any existing Portal-visible billing/debug/notification text that names `Basic` or `Gold`.
- **Shapes affected**: The existing POST-form `Billing/Plans/Start` is saved without new fields; the existing chat link form saves the behavior, but the tariff prompt should say `Business`, not `Gold`.
- **Affected tables/lists**: billing plan cards, current plan labels, plan status/action states, usage current-plan block, tariff-dependent help/error messages.
- **Changes to sidebar/topbar/breadcrumbs/profile/search**: No; reference `User settings -> Subscription`, existing breadcrumbs and sidebar/topbar layout are retained.
- **UI alternatives that require harmonization**: No; the owner has explicitly specified new fare names, and the change remains copy/data update in existing pages and listings.
- **Selected and agreed decision**: show and use customer-facing line of `Free`, `Pro`, `Business`All new/current user states. After DB rename runtime, new entries do not accept ZZXPH3ZZ/historical/audit ashistorical/audit text that does not drive current entitlement or checkout behavior.
- **UILib reference examples**: verified by `UILib/ecommerce_payments.html` for billing/payment cards, `UILib/widgets.html` for compact ibox/list blocks, `UILib/buttons.html` forsave action style, `UILib/badges_labels.html` for status labels and `UILib/toast_notifications.html` for existing notification tone. New navigationalNo structure required.
- **Component style**: save `_Layout`, `_Navigation`, `_TopNavbar`, `wrapper wrapper-content`, `ibox`, Bootstrap card/list classes, Font Awesome icons, current responsive card grid and existing notification/confirmation behavior.
- **Portal UI Conventions: confirmation dialog for subscription POST actions and notification stack remain under existing conventions; tabs do not apply or add.

## User scenarios and verification

### User History 1 - See current tariff names (Priority: P1)

The user opens `Subscription` and sees tariffs `Free`, `Pro`, `Business` to select or compare the current commercial line without the outdated names `Basic` and `Gold`.

**Why is this a priority?**: This is a direct user effect feature; if the cards continue to show old names, the renaming is not performed.

**Independent verification**: open `/Billing/Plans` with visible tariffs and check that the cards, current-plan state, pending/confirmation copy and plan actions use `Free`, `Pro`, `Business`.

**Acceptance scenarios**:

1. **Dano.** The user opens `Subscription`, ** when** the tariff cards are displayed, **then** the card names go as `Free`, `Pro`, `Business` in the same order of levels.
2. **Dano.** The user has a current paid tariff, ** when** active/current state is displayed, **then** the current plan label uses `Pro` or `Business` rather than `Basic` or `Gold`.
3. **Dano.** The user launches upgrade/downgrade confirmation, **When** the confirmation message contains the target plan name, **then** it uses the new tariff names.

---

### User History 2 - Save tariff behavior after renaming (Priority: P1)

The user receives the same limits, capabilities, billing actions and checkout eligibility after renaming, so that the name change does not change the actual access to the functions.

**Why is this a priority?**: The tariff name is used next to runtime entitlement logic; renaming should not accidentally disable paid functions or create duplicate plan rows.

**Independent verification**: perform backend tests for entitlement/checkout/usage scenarios with `Pro` and `Business` and check for DB state after seed/backfill.

**Acceptance scenarios**:

1. **Dano.** The existing `Basic` tariff is already in the database, **When** the data update is performed, **then** the same plan row.becomes `Pro`, and related assignments, limits, capabilities and price mappings remain tied to the same`PlanId`.
2. **Dano.** The existing `Gold` tariff is already in the database, ** when** the data update is performed, ** then** the same plan row becomes `Business`, and top-level features, including custom links, remain available.
3. **Dano.** runtime logic checks paid/top-tier behavior, ** when** the user is on `Pro` or `Business`, **then** the checks give the same result that previously corresponded to ZZXPH2Z or `Gold`.

---

### User Story 3 - Do not see outdated tariff names in UI (Priority: P2)

The user does not encounter `Basic` or `Gold` in prompts, errors, usage blocks and billing messages, so that the interface does not mix old and new tariff terminology.

**Why is this a priority?**: Incomplete renaming creates mistrust and confusion, especially in paid checkout and plan restrictions.

**Independent verification**: Perform a static search for user-facing copy and UI regression for pages where tariff names are displayed directly.

**Acceptance scenarios**:

1. **Dano.** The user creates a custom chat link without top-tier entitlement, ** when** the system shows a help/error message, **then** the message says custom links are available on the `Business` plan.
2. **Dano.** The user opens usage/limits, ** when** page shows the current plan, **then** displays `Free`, `Pro` or `Business`.
3. **Dano.** In production UI/copy, a search is performed by `Basic` and `Gold`, ** when** the feature is completed, **then** the matches remain only in explicitly labeled historical/migration docs or tests, or unrelated terminology.

### Border cases

- The target database already has legacy rows ZZXPH0ZZ/ZZXPH1ZZ: they are renamed ZZXPH2ZZ/ZZXPH3ZZ without removing the associated history.
- In the target base suddenly already exist active/visible rows `Pro` or `Business`: seed/backfill should stop with understandableDiagnostic error and must not automatically merge, hide or re-link paid rows.
- After DB rename, the application sees legacy ZZXPH0ZZ/ZZXPH1ZZ in active/current plan data: this is data drift/configuration error, not a supported runtime alias path.
- Historical records that stored `RequestedTargetPlanCode`, logs or old audit snapshots may retain ZZXPH1ZZ/rows/PlanId; current UI, entitlementchecks and checkout behavior must resolve current state through canonical plan rows/PlanId, not by treating legacy namesas aliases.
- Stripe price mappings remain attached by `PlanId`; renaming should not require new provider price ids.
- Static search may find `Basic` as HTTP Basic authentication term or unrelated user profile `Business Name`; such matches are not tariff names and must be separated in verification.

## Requirements

### Functional requirements

- **FR-001**: The system MUST rename the canonical MVP tariff line: `Free` remains `Free`, `Basic` becomes `Pro`, `Gold` becomes `Business`.
- **FR-002**: Rename MUST update existing `Plans.Code` and customer-visible `Plans.Name` for `Basic -> Pro` and `Gold -> Business` without creating duplicate visible tariff rows when existing rows are present.
- **FR-003**: Rename MUST NOT change numeric limits, units, capabilities, SortOrder, visibility, Stripe pricemappings, checkout lifecycle states, quota counters, usage history, chat data or attachments.
- **FR-004**: `Pro` MUST use the restored MVP matrix: 3,000 monthly messages, 10 active chats, 50monthly chat-link sends, 50 monthly SMS messages, 300 campaign contacts, 5 campaign parallel threads, paid capabilitiesas currently configured for `Pro`.
- **FR-005**: `Business` MUST use the restored MVP matrix: 25,000 monthly messages, 50 active chats,unlimited monthly chat-link sends, 200 monthly SMS messages, 1500 campaign contacts, 20 campaign parallel threadstop-tier capabilities as currently configured for `Business`.
- **FR-006**: Runtime checks and fallback capability logic that currently depend on `Basic` or `Gold` names MUST beupdated to ZZXPH2ZZ/ZZXPH3ZZ or to DB-backed capabilities so the same entitlement decisions remain true after rename.
- **FR-007**: Top-tier customer-facing copy MUST use `Business plan` instead of `Gold plan`, including custom-link restrictions and any related help/error text.
- **FR-008**: Subscription UI MUST show exactly the visible active tariff cards `Free`, `Pro`, `Business` for theMVP tariff matrix, preserving existing card layout, current/active labels, actions and confirmation dialog behavior.
- **FR-009**: Usage/limits UI and notification-related copy MUST display the current plan using new names when the effective plan is `Pro` or `Business`.
- **FR-010**: Existing checkout intentions, billing subscriptions and plan assignments MUST continue to resolve by`PlanId`; new user-facing billing messages and new audit details should use ZZXPH1ZZ/ZZXPH2ZZ for active renamed plans.
- **FR-011**: Post-deploy seed/backfill MUST be idempotent: repeated execution must not create duplicate `Plans`, duplicate active `PlanLimits` or duplicate active `PlanCapabilities`.
- **FR-012**: Static verification MUST distinguish tariff-name usages from unrelated occurrences such as HTTP `Basic` auth and `Business Name`.
- **FR-013**: Project documentation touched by the tariff matrix MUST be updated so active BRD/backlog/spec references useZZXPH0ZZ/ZZXPH1ZZ/ZZXPH2ZZ; historical specs may keep old names when they describe completed pre-rename behavior.
- **FR-014**: If active/visible canonical rows `Pro` or `Business` already exist in the target database, the system MUSTFail fast with diagnostics and must not automatically merge, hide or reassign those rows.
- **FR-015**: After DB rename runtime MUST consider `Free`, `Pro`, `Business` the only canonical plan codes.`Basic` and `Gold` MUST NOT be supported as runtime aliases for new lookups, entitlement checks or checkoutactions.
- **FR-016**: Custom chat links MUST resolve top-tier entitlement through the canonical `PlanCapabilities.CapabilityKey = 'CustomLink'` row for the currentplan; `Gold` plan-code shortcuts must be removed, new seed/test fixtures must not introduce `CustomLinks` or `CustomChatLinks` ascanonical keys, and any retained support for those legacy plural capability keys must be explicitly tested anddocumented as capability-key compatibility only, not as a plan-code alias.

### Authorization and security

- **AUTH-001**: `/Billing/Plans`, usage/limits and chat-link settings access remain protected by existing Identity authorization rules; this feature does not add new public billing endpoints.
- **AUTH-002**: Existing subscription-changing POST actions keep antiforgery and server-side target plan validation.
- **AUTH-003: Regular users cannot edit tariff names, codes, limits, capabilities or price mappings through UI.
- **AUTH-004**: Logs and diagnostics for rename/missing-plan conditions must not include Stripe secrets, connection strings, payment secrets, authorization headers or unnecessary PII.

### Data and models

- **Substances**: existing `Plan`, `PlanLimit`, `PlanCapability`, `PlanBillingPrice`, `UserPlanAssignment`, `BillingCheckoutIntent`, `BillingSubscription`, usage/quota records and related billing audit records.
- **Changes to ApplicationDbContext/EF Core models**: new EF entity properties are not expected; code paths and tests that compare `Plan.Code` must use the renamed canonical values `Free`, `Pro`, `Business`; `Basic`/`Gold` after rename are treated as data drift except in historical/audit text that is not used for current runtime decisions.
- **Source of business data**: MS SQL through EF Core runtime access in `Portal`; project `Database` remains the source of truth for seeded tariff data.
- **Business settings/tariffs/limits**: tariff codes/names, limits, capabilities, billing price mappings and provider settings remain DB-backed and are not moved into JSON/YAML/appsettings/static config.
- **Custom-link capability key**: canonical Database seed and current runtime tests use singular `CustomLink`. Legacy plural keys `CustomLinks` and `CustomChatLinks`, if encountered in existing code or data, are not canonical FB-042 seed values and must not be confused with unsupported `Basic`/`Gold` plan aliases.
- **File configuration**: no `.env.example` additions are expected because no new integration, secret or connection setting is introduced.

### Database and Database Project

- **Affected Database Project Objects**: `Database/dbo/PostDeployment/SeedSettings.sql` for plan rename seed/backfill, plan limits and capabilities source rows; Database project table definitions are not expected to change unless planning discovers a required data-safety helper object.
- **Expected schema diff**: No planned schema diff; expected change is DB data/post-deploy seed behavior for `dbo.Plans`, `dbo.PlanLimits` and `dbo.PlanCapabilities`.
- **Transfer/backfill/cleanup of data**: requires safe rename/backfill from `Basic` to `Pro` and from `Gold` to `Business`, maintaining row identity where possible and leaving current/historical foreign-key relationships intact.
- **Risks of deleting/changing existing data**: destructive cleanup is forbidden; main risks are duplicate paid plan rows, broken plan-code lookup, hidden current plan, missing capability fallback or UI showing mixed old/new names. If active/visible `Pro` or `Business` rows already exist before rename, this is a blocking data conflict that requires manual owner/operator resolution before seed/backfill continues.
- **Remote target database for sync**: standard remote target DB used by Portal Database schema compare/sync; operator chooses the actual connection and must have backup/snapshot or rollback plan before applying data changes.
- **Checking plan after schema sync**: verify visible active plans are exactly `Free`, `Pro`, `Business` with expected SortOrder; no active `Basic`/`Gold` plan rows remain visible; `PlanLimits`, `PlanCapabilities`, `PlanBillingPrices`, active assignments, billing subscriptions and checkout intents still reference valid `PlanId` values.

## Observations and errors

- **Logated events**: new mandatory business events are not required. Existing checkout/billing/entitlement diagnostics may include sanitized `planCode`; after rename they should report `Pro`/`Business` for active renamed plans. Any active/current `Basic` or `Gold` plan code after rename should be logged or diagnosed as data drift/configuration error, not as an accepted alias.
- **Runtime service debug panel**: no new debug panel feature is required; existing Subscription debug messages must use renamed plan codes/names when emitting plan-related details.
- **User errors**: user-facing errors and help text must use the new tariff names; no new error flow is introduced.
- **Developer/operational errors**: duplicate plan rows, missing renamed plan, missing price mapping for paid plan and seed drift should be diagnosed by backend tests, Database checks and sanitized logs without secrets.

## Criteria for success

### Measurable results

- **SC-001**: 100% visible MVP plan cards on `Subscription` show `Free`, `Pro`, `Business` in the existing tier order.
- **SC-002**: 0 user-facing Portal UI/copy occurrences of tariff names `Basic` or `Gold` remain outside explicit legacy/migration/historical contexts.
- **SC-003**: 100% existing active assignments and billing/price mappings in verification data remain attached to valid plan rows after `Basic -> Pro` and `Gold -> Business` rename.
- **SC-004**: `Pro` and `Business` retain 100% of the limits and capabilities previously assigned to `Basic` and `Gold` in the MVP seed matrix.
- **SC-005**: Custom links remain available for the top tier through canonical `CustomLink` capability and unavailable for lower tiers in backend/UI tests after the top tier is named `Business`.
- **SC-006**: Checkout/action states, downgrade/upgrade confirmation text and usage current-plan display use the new names without horizontal overflow or overlapping text on desktop and mobile viewports.
- **SC-007**: Static search review documents every remaining `Basic`/`Gold` match and classifies it as historical/audit documentation, pre-rename test fixture being intentionally updated, or unrelated terminology; no active runtime alias path remains.

## Verification plan

- **Minimum local inspection**: `dotnet build Portal.sln`.
- **Backend checks**: add/update focused `Portal.Tests` coverage for plan rename seed expectations, `BillingPlanCatalogService` plan card names/actions/price labels, checkout/change-kind behavior by renamed plan, quota/effective-plan resolution, custom-link top-tier entitlement, event notification fallback and dialog export fallback.
- **UI checks**: add/update Playwright tests in `Portal.UiTests` for `/Billing/Plans`, usage/limits current-plan display and custom-link entitlement/help text. Tests must verify desktop/mobile no-overflow and use only `Portal.UiTests/UiBrowserLauncher.cs`.
- **Launching UI tests**: check `GET http://localhost:64921/Chats`; if Portal is not running, start `docker compose -f Util/docker-compose.yml up --build -d`, wait for `/Chats`, run `dotnet test Portal.UiTests/Portal.UiTests.csproj --settings Portal.UiTests/portal-ui.local.runsettings --filter FullyQualifiedName~FB_042_rename_plan_tiers`, then stop compose if it was started only for the test.
- **Testing `.env.example`**: not applicable; no new connections, integrations or secrets are added.
- **Database checks**: verify Database post-deploy seed is idempotent; verify exactly one active visible row for each canonical plan code `Free`, `Pro`, `Business`; verify no active visible `Basic`/`Gold`; verify limits/capabilities/price mappings/assignments still join successfully by `PlanId`; verify pre-existing active/visible `Pro` or `Business` conflicts fail fast instead of auto-merging; verify no EF migrations were added.
- **Documentation/static search**: update active BRD/backlog references that describe the current tariff matrix; run static search for `Free|Basic|Gold|Pro|Business` in production UI/code, tests and active docs, documenting allowed historical/unrelated matches and confirming no runtime alias support for `Basic`/`Gold` remains.
- **Feature Backlog closeout**: after successful implementation and verification, update only `FB-042` in `docs/Feature-Backlog.md` from `[ ]` to `[x]` before final commit; if blocked, leave `[ ]` and document the blocker.

## Assumptions

- `Free` remains the canonical free-tier code and display name.
- `Pro` is the renamed middle paid tier and inherits the current `Basic` limits, capabilities and commercial position.
- `Business` is the renamed top paid tier and inherits the current `Gold` limits, capabilities and commercial position.
- Existing Stripe price ids are tied to plan mappings and do not need to be recreated only because the display/code names changed.
- Historical specs and audit records may continue to mention `Basic`/`Gold` when they describe pre-FB-042 behavior; active runtime UI and current BRD/backlog copy should use `Pro`/`Business`.
