# Basic to Gold upgrade remains pending

**Feature Branch**: `FIX-020-basic-to-gold-upgrade-pending`  
**Created.**: 2026-05-24  
**Status**: Draft  
**Input description**: "On `platform-test.chatby.link`, a new client can issue Basic, but transition Basic -> Gold after confirmationshows `Billing change is pending provider confirmation`, plan unchanged, Debug Panel shows `Another billing change is pending` with `pendingIntentId`, and further fare selectionis blocked.

## Purpose and boundaries

- **Purpose of the user script**: The user with active Basic must switch to Gold via the existing `Subscription` flow without the pending billing state.
- **Outside the region**: New Stripe customer portal, manual recovery UI, price/tariff changes, Stripe dashboard configuration changes, replay raw Stripe events, new billing page or frontend pipeline.
- **User roles affected**: Authorized Portal user selecting paid upgrade; owner/developer with access to Runtime Debug Panel
- **BRD compliance**: `docs/Product.Name-BRD.md`, subscription/self-service billing MVP; Stripe details remain in `docs/StripeDoc.md`.
- **backlog correspondence**: `docs/Feature-Backlog.md`, `FB-030` and `FB-029`; lifecycle residual scope associated with future `FB-033`.
- **Backlog closeout**: Not applicable to bugfix.
- **Bug Backlog Compliance**: `docs/Bug-Backlog.md`, item `FIX-020`, open to pre/post UI trace, backend tests, build/no-schema/security checks and final commit.
- **Git workflow**: dedicated branch `FIX-020-basic-to-gold-upgrade-pending` is created prior to changing Bug Backlog/spec/tests/production- code; final commit is mandatory with `fix(FIX-020): basic-to-gold-upgrade-pending` message.
- **MVP/US market/out-of-scope check**: The paid upgrade is part of the MVP self-service checkout; the user must not get stuck on Basic after a confirmed tariff change.

## Current defect

- **Observable behavior**: After active Basic, the user presses Gold `Select plan`, confirms dialog, receives `Billing change is pending provider confirmation`, but Gold does not become the current plan; Debug Panel shows blocking pending intent.
- **Expected behaviour**: Provider confirmation for paid upgrade translates intent to confirmed/applied, active assignment becomes Gold, and `/Billing/Plans` no longer blocks actions with this intent.
- **Reproducibility**: reproduced by the owner at `https://platform-test.chatby.link` 2026-05-23 UTC after successful Basic checkout.
- **Influence on the user/business**: Revenue-impacting blocker for upgrade Basic -> Gold; the user cannot select Gold or other rates after hovering.
- **Probable area of failure**: `Portal/Services/Billing/BillingCheckoutIntentService.cs`, `StripeSubscriptionChangeService.cs`, `StripeWebhookProcessor.cs`, `BillingPlanCatalogService.cs`.
- **Pre-fix UI evidence**: add `Portal.UiTests/FIX-020-basic-to-gold-upgrade-pending.cs`, filter `FullyQualifiedName~FIX_020_basic_to_gold_upgrade_pending`; locally see Basic active subscription + pending paid upgrade and/or send diagnostic test to `platform-test.chatby.link`.

## UI, navigation and coordination

- **Pages affected**: existing `/Billing/Plans` (`Subscription`).
- **Shapes affected**: existing POST `Billing/Plans/Start` with antiforgery.
- **Affected tables/lists**: plan card grid.
- **Changes to sidebar/topbar/breadcrumbs/profile/search**: Nope.
- **UI alternatives that require harmonization**: No; fix must save existing cards, confirmation dialog, and notification stack.
- **Selected and agreed decision**: fix billing state transition; UI remains on existing plan cards/buttons and Debug Panel diagnostics.
- **UILib reference examples**: `UILib/ecommerce_payments.html` for payment/subscription flow, `UILib/buttons.html` for action enabled/disabled states, `UILib/modal_window.html` for existing confirmation dialog, `UILib/notifications.html` for operation-result notifications.
- **Component style**: Keep existing INSPINIA/Bootstrap `ibox`, `btn`, Font Awesome icons and shared layout.
- **Portal UI Conventions**: existing confirmation dialog via `data-confirm-*` and notification stack via TempData are saved; native browser confirm/alert is not added.

## User scenarios and verification

### Basic user upgrades to Gold (Priority: P1)

A user with active Basic clicks `Select plan` on Gold, confirms the action, provider change succeeds, and Portal shows Gold as the current rate.

**Why is this a priority?**: This is a paid upgrade blocker.

**Independent verification**: Backend test seed-it Basic assignment/subscription, pending `PaidUpgrade` intent and provider confirmation event; after processing checks active Gold assignment and non-blocking intent.

**Acceptance scenarios**:

1. **Dano.** active Basic assignment and active Stripe subscription, ** when** paid upgrade provider confirmation arrivesby `invoice.paid` or active subscription update with metadata intent/plan, **then** intent becomes applied and Gold is active.
2. **Dano.** Basic -> Gold upgrade intent already applied, ** when** neighboring webhook arrives again or later, **then** processing remains idempotent.

### User Story 2 - Pending upgrade doesn't block forever (Priority: P1)

If the provider confirmation cannot apply upgrade, diagnostics must show a safe cause, and the blocking state must not mask the already confirmed provider change.

**Why is this a priority?**: The current intention blocks any further action.

**Independent verification**: UI/backend regression shows that after successful provider event Gold selectable/current state is correct; Debug Panel details remain sanitized.

**Acceptance scenarios**:

1. *Dano.** pending `PaidUpgrade` intention, ** when** provider event references subscription but lacks direct checkout sessionsystem still resolves the latest matching pending upgrade for that subscription/user.
2. **Dano.** Non-payment or failed event, when it is processed, then the system does not incorrectly grant Gold.

### Border cases

- `customer.subscription.created` from initial Basic checkout must not accidentally apply later Gold if it belongs to the old intent.
- `customer.subscription.updated(active)` for paid upgrade may be the only provider signal after Stripe subscription item update; it needs safe matching by metadata/subscription/user/latest pending intent.
- `invoice.payment_failed` must continue to mark payment failure and run non-payment downgrade logic.
- Logs and Debug Panel must not include Stripe secrets, raw payloads, card data or excessive PII.

## Requirements

### Functional requirements

- **FR-001**: `PaidUpgrade` intent with `AfterProviderConfirmation` MUST be applied when a trusted Stripe provider confirmation references the same subscription/user and target plan.
- **FR-002**: Provider confirmation resolution MUST support metadata `checkoutIntentId`/`planId`, subscription id fallback and latest matching pending intent fallback without applying terminal intents.
- **FR-003**: Successful Basic -> Gold upgrade MUST clear the blocking pending state by moving the intent to `Applied`.
- **FR-004**: Free-to-paid checkout, scheduled downgrade and payment failure behavior MUST not regress.
- **FR-005**: Runtime Debug Panel diagnostics MUST remain sanitized and include enough safe fields to distinguish pending, applied and failed provider processing.

### Authorization and security

- **AUTH-001**: `/Billing/Plans` remains authenticated-only.
- **AUTH-002**: `Billing/Plans/Start` remains POST + antiforgery; all target-plan validation remains server-side.
- **AUTH-003**: Stripe webhook signature validation and event idempotency remain mandatory.

### Data and models

- **Substances**: existing `BillingCheckoutIntent`, `BillingSubscription`, `BillingCustomer`, `BillingProviderEvent`, `UserPlanAssignment`, `PlanBillingPrice`.
- **Changes to ApplicationDbContext/EF Core models**: Nope.
- **Source of business data**: MS SQL via EF Core existing billing tables.
- **Business settings/tariffs/limits**: existing DB-backed Stripe provider settings and plan prices.
- **File configuration**: No new env/config variables; UI test may use optional `PORTAL_UI_FIX020_BASE_URL` to target platform-test.

### Database and Database Project

- **Affected Database Project Objects**: Nope.
- **Expected schema diff**: Nope.
- **Transfer/backfill/cleanup of data**: Not required for forward fix; already-stuck platform-test intentions may require owner-triggered ZZXPH0Z after deployment.
- **Risks of deleting/changing existing data**: runtime state transition only; no deletes.
- **Remote target database for sync**: Not applicable.
- **Checking plan after schema sync**: Not applicable.

## Observations and errors

- **Logated events**: existing checkout intent/provider event logs; add safe diagnostics only if needed for paid upgrade apply/failure.
- **Runtime service debug panel**: the existing footer Debug Panel is used; details limited to provider mode, intent id/status/change kind, event type, processing status and safe reason.
- **User errors**: existing TempData notification remains; success path should show plan updated/current state rather than indefinite pending.
- **Developer/operational errors**: failed provider matching should remain visible through provider event processing status and Debug Panel without secrets.

## Criteria for success

- **SC-001**: backend regression proves Basic -> Gold `PaidUpgrade` applies on provider confirmation and leaves active Gold assignment.
- **SC-002**: regression proves active subscription event without matching paid upgrade/free checkout metadata does not grant the wrong plan.
- **SC-003**: post-fix UI/diagnostic trace for `FIX_020_basic_to_gold_upgrade_pending` passes locally or against `platform-test.chatby.link` after owner-approved deployment.
- **SC-004**: `Portal.Tests` billing regression and `dotnet build Portal/Portal.csproj` pass; schema changes absent.

## Verification plan

- **Minimum local inspection**: `dotnet build Portal/Portal.csproj`.
- **Backend checks**: add `Portal.Tests/Billing/FIX020_BasicToGoldUpgradePendingTests.cs`; run `dotnet test Portal.Tests/Portal.Tests.csproj --filter "FIX020"|FB030|FIX017"`.
- **UI checks**: add `Portal.UiTests/FIX-020-basic-to-gold-upgrade-pending.cs`; use `UiBrowserLauncher`; local seeded UI trace and optional `platform-test.chatby.link` diagnostic via `PORTAL_UI_FIX020_BASE_URL`.
- **Pre-fix UI Verification for Bugfix**: run the FIX-020 UI filter before production-code fix or capture nearest diagnostic; record fail/diagnostics in `quickstart.md`.
- **Post-fix UI Verification for Bugfix**: rerun same filter after fix; if external stand still has old deployment, record deployment blocker and request owner deployment.
- **Git branch/commit for bugfix**: branch `FIX-020-basic-to-gold-upgrade-pending`; commit `fix(FIX-020): basic-to-gold-upgrade-pending`.
- **Launching UI tests**: default local readiness `GET http://localhost:64921/Chats`; external diagnostic allowed with `$env:PORTAL_UI_FIX020_BASE_URL="https://platform-test.chatby.link"` and payment test credentials.
- **Testing `.env.example`**: Not applicable.
- **Database checks**: confirm no changes under `Database/` or `Portal/Data/ApplicationDbContext.cs`.
- **Feature Backlog Closeout**: Not applicable.

## Assumptions

- Stripe subscription update for Basic -> Gold can emit `customer.subscription.updated(active)` and/or `invoice.paid`; code must safely apply the paid upgrade when the event matches the pending intent.
- Existing initial Basic checkout path is already fixed by FIX-012 and must remain unchanged.
- Deploy to `platform-test.chatby.link` is owner-controlled; post-fix external E2E may be blocked until owner deploys this branch.
