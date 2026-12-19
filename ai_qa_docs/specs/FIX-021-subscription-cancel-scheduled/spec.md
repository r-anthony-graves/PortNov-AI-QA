# Scheduled subscription cancellation blocks plan selection

**Feature Branch**: `FIX-021-subscription-cancel-scheduled`  
**Created.**: 2026-05-24  
**Status**: Draft  
**Input description**: "When switching from a paid plan to Free Stripe, correctly assigns cancellation of the subscription at the end of the subscription.paid period, but Portal shows `Billing change is pending provider confirmation`, Debug Panel writes `Another billing change is pending` with `pendingIntentId`, does not show scheduledcancel and block further selection of Gold. After local changes to FIX-021, the owner additionally reproduced,that an orange signature with a date does not appear after Basic -> Free and Gold -> Basic, although Stripe `customer.subscription.updated` is processed.

## Purpose and boundaries

- **Purpose of the user script**: A user with an active paid plan planning to switch to a Free or Lower paid planat the end of the period, should see the understandable state of `Cancels on <Date>` on the current paid plan and, for paid -> Free, be able toSelect Gold to complete a new paid plan through the standard Stripe flow.
- **Outside the region**: Customer portal Stripe, manual recovery UI, price/tariff change, Stripe dashboard configuration change, full billing lifecycle reconciliation, automatic depot on `platform-test.chatby.link`.
- **User roles affected**: Authorized Portal user on `Subscription`; owner/developer with Runtime Debug Panel.
- **BRD compliance**: `docs/Product.Name-BRD.md`, subscription/self-service billing MVP; Stripe details in `docs/StripeDoc.md`.
- **backlog correspondence**: `docs/Feature-Backlog.md`, `FB-030` and `FB-029`; UI visibility overlaps with the future `FB-031`, a lifecycle residual scope with the future `FB-033`.
- **Backlog closeout**: Not applicable to bugfix.
- **Bug Backlog Compliance**: `docs/Bug-Backlog.md`, item `FIX-021`, open to pre/post UI trace, backend tests, build/no-schema/security checks and final commit.
- **Git workflow**: dedicated branch `FIX-021-subscription-cancel-scheduled` is created prior to changing Bug Backlog/spec/tests/production- code; final commit is mandatory with `fix(FIX-021): subscription-cancel-scheduled` message.
- **MVP/US market/out-of-scope check**: downgrade/cancel paid subscription is part of the MVP self-service plan management; the user should not get stuck without clear status and without the ability to return to the paid plan.

## Current defect

- **Observable behavior**: After selecting Free with an active paid plan, the user receives `Billing change is pending provider confirmation`; Debug Panelrepeatedly shows `Another billing change is pending` with `reason=pendingBillingChange`, `providerMode=Test`, `pendingIntentId=15`; Stripe dashboard already shows the correctscheduled cancellation at the end of the period. After local FIX-021, defect continuation: Debug Panel showsprocessed by `customer.subscription.updated`, but Basic -> Free and Gold -> Basic do not show an orange date under `Current plan`.
- **Expected behaviour**: scheduled period-end paid downgrade is considered a confirmed provider state for current paidplan, the current paid card shows the orange `Cancels on <Date>` signature in the center under the `Current plan` button; for Basic -> FreeStripe is the standard Stripe paid selection flow.
- **Reproducibility**: reproduced by the owner at `https://platform-test.chatby.link` 2026-05-23 UTC for `artem.oganesyan+p9@gmail.com`; continuation reproduced 2026-05-24 UTC by Debug Panel events `customer.subscription.created`, `invoice.paid`, `checkout.session.completed`, `customer.subscription.updated`Z for `sub_1Tag1FIEP1DtEovQEiAIvrfz`.
- **Influence on the user/business**: the user does not understand that cancellation/downgrade is already planned, and in paid -> Free scenarios can be used.see false pending state again; this blocks paid reactivation/upgrade and undermines trust in self-service subscription UI.
- **Probable area of failure**: `Portal/Services/Billing/BillingCheckoutIntentService.cs`, `BillingPlanCatalogService.cs`, `StripeSubscriptionChangeService.cs`, `StripeWebhookProcessor.cs`, `/Billing/Plans` view/view model. Continuation root cause: Stripe metadata stores target `planId`, so webhook can set `BillingSubscription.PlanId` to Free/Basic while active `UserPlanAssignment` remains Basic/Gold until period end.
- **Pre-fix UI evidence**: add/update `Portal.UiTests/FIX-021-subscription-cancel-scheduled.cs`, filter `FullyQualifiedName~FIX_021_subscription_cancel_scheduled`; locally seed Basic -> Free and Gold -> Basicpost-webhook state where subscription plan already points to the target plan but active assignment remains on thecurrent paid plan.

## UI, navigation and coordination

- **Pages affected**: existing `/Billing/Plans` (`Subscription`).
- **Shapes affected**: existing POST `Billing/Plans/Start` with antiforgery to select a plan.
- **Affected tables/lists**: plan card grid.
- **Changes to sidebar/topbar/breadcrumbs/profile/search**: Nope.
- **UI alternatives that require harmonization**: No; the owner explicitly indicated the signature, color and position.
- **Selected and agreed decision**: in the current tariff card under the `Current plan` button show orange centered label `Cancels on <Date>`; Gold remains selectable.
- **UILib reference examples**: `UILib/ecommerce_payments.html` for subscription/payment cards, `UILib/buttons.html` for action states, `UILib/badges_labels.html` for compact colored signature, `UILib/notifications.html` for operation-result notifications.
- **Component style**: save existing INSPINIA/Bootstrap `ibox`, `btn`, Font Awesome icons, shared layout and current card grid; do not add frontend dependencies.
- **Portal UI Conventions**: existing confirmation dialog and notification stack remain; no native browser confirm/alert.

## User scenarios and verification

### User History 1 - Scheduled cancellation is visible (Priority: P1)

A user with an active Basic/Gold who has selected a Free or Lower paid plan remains on the current paid plan until the end of the payment period.the period and sees the scheduled end date of the current plan directly on the current card.

**Why is this a priority?**: Without it, the UI state looks like a provider error, although Stripe has already planned a cancellation.

**Independent verification**: UI/backend test seed-it active paid assignment plus scheduled period-end intent, including post-webhook target-plan subscription state, and checks `Cancels on <Date>` under `Current plan`.

**Acceptance scenarios**:

1. **Dano.** active Basic plan and provider subscription with cancel at period end after Basic -> Free, **when**The user opens `/Billing/Plans`, **then** the current Basic card shows `Current plan` and centered orange `Cancels on <Date>`.
2. **Dano.** active Gold plan and scheduled Gold -> Basic downgrade at period end, ** when** the user opens `/Billing/Plans`, **then** the current Gold card shows `Current plan` and centered orange `Cancels on <Date>`.
3. **Dano.** no scheduled cancellation/downgrade, ** when** the user opens `/Billing/Plans`, **then** the signature of `Cancels on` is not displayed.

### User history 2 - Gold remains selectable after Free cancellation (Priority: P1)

After the planned cancellation of paid -> Free, the user can choose Gold and go through the standard Stripe flow.

**Why is this a priority?**: Current pending state blocks recovery/upgrade paid subscription.

**Independent verification**: UI/backend regression shows that scheduled cancellation is not considered to be blocking pending billing change for the paid target plan.

**Acceptance scenarios**:

1. **Dano.** active Basic with scheduled cancellation to Free, ** when** the user watches the Gold card, **then** Gold `Select plan` enabled and not replaced by pending/blocking state.
2. **Dano.** The user selects Gold, ** when POST `Billing/Plans/Start` passes server-side validation, **then** system starts standard Stripe paid change flow instead of returning `pendingBillingChange`.

### Border cases

- Scheduled cancellation to Free must not allow duplicate Free downgrade intents that conflict with provider state.
- Scheduled paid downgrade Gold -> Basic must show the current Gold plan end date even if webhook metadata has already moved `BillingSubscription.PlanId`/price toward the target Basic plan.
- Pending free-to-paid checkout without terminal result must still be handled by existing retry/supersede rules.
- Pending paid upgrade provider confirmation must remain protected from parallel conflicting changes.
- Display date must come from trusted subscription period/cancel date and use current Portal date formatting.
- Logs and Debug Panel must not include Stripe secrets, raw payloads, card data or excessive PII.

## Requirements

### Functional requirements

- **FR-001**: Portal MUST expose scheduled provider period-end cancellation/downgrade date on the current paid plan card as `Cancels on <Date>`.
- **FR-002**: A confirmed/scheduled paid-to-Free cancellation MUST NOT be treated as a blocking pending provider confirmation for selecting Gold.
- **FR-003**: Selecting Gold while the current paid subscription is scheduled to cancel MUST use the existing standard Stripe paid selection/update flow.
- **FR-004**: Existing protections against unrelated parallel pending billing changes MUST remain for true pending provider confirmations.
- **FR-005**: Debug Panel diagnostics MUST remain sanitized and distinguish scheduled cancellation/downgrade from unresolved pending changes.
- **FR-006**: The orange date label MUST be resolved from the active scheduled intent for the current assignment when provider webhook metadata points the subscription row at the target plan.

### Authorization and security

- **AUTH-001**: `/Billing/Plans` remains authenticated-only.
- **AUTH-002**: `Billing/Plans/Start` remains POST + antiforgery with server-side target plan validation.
- **AUTH-003**: Stripe webhook signature validation and event idempotency remain mandatory.

### Data and models

- **Substances**: existing `BillingCheckoutIntent`, `BillingSubscription`, `BillingCustomer`, `BillingProviderEvent`, `UserPlanAssignment`, `Plan`, `PlanBillingPrice`.
- **Changes to ApplicationDbContext/EF Core models**: Nope.
- **Source of business data**: MS SQL via EF Core existing billing tables.
- **Business settings/tariffs/limits**: existing DB-backed provider settings and plan prices.
- **File configuration**: No new env/config variables; UI test may use optional `PORTAL_UI_FIX021_BASE_URL` for platform-test diagnostic.

### Database and Database Project

- **Affected Database Project Objects**: Nope.
- **Expected schema diff**: Nope.
- **Transfer/backfill/cleanup of data**: No forward fix; already-stuck platform-test intentions may require owner deployment and retest.
- **Risks of deleting/changing existing data**: no deletes; status/date interpretation only.
- **Remote target database for sync**: Not applicable.
- **Checking plan after schema sync**: Not applicable.

## Observations and errors

- **Logated events**: reuse existing billing intent/provider event logs; add safe reason/status fields only if needed.
- **Runtime service debug panel**: existing footer Debug Panel is used; scheduled cancellation/downgrade should not be logged as `Another billing change is pending` for allowed paid selection paths.
- **User errors**: existing TempData notification stack remains; no inline technical reason under cards.
- **Developer/operational errors**: unresolved provider mismatch remains visible via sanitized provider event/debug details.

## Criteria for success

- **SC-001**: backend regression proves scheduled paid-to-Free cancellation does not block Gold selection.
- **SC-002**: UI regression proves Basic -> Free and Gold -> Basic post-webhook states render `Cancels on <Date>` centered under the current paid `Current plan` button.
- **SC-003**: post-fix UI/diagnostic trace for `FIX_021_subscription_cancel_scheduled` passes locally or against `platform-test.chatby.link` after owner-approved deployment.
- **SC-004**: `Portal.Tests` billing regression and `dotnet build Portal/Portal.csproj` pass; schema changes absent.

## Verification plan

- **Minimum local inspection**: `dotnet build Portal/Portal.csproj`.
- **Backend checks**: add/update billing tests under `Portal.Tests/Billing`; run `dotnet test Portal.Tests/Portal.Tests.csproj --filter "FIX021"|FB030|FIX020|FIX017"`.
- **UI checks**: update `Portal.UiTests/FIX-021-subscription-cancel-scheduled.cs`; use `UiBrowserLauncher`; local seeded Basic -> Free and Gold -> Basic trace plus optional `platform-test.chatby.link` diagnostic via `PORTAL_UI_FIX021_BASE_URL`.
- **Pre-fix UI Verification for Bugfix**: run the FIX-021 UI filter before production-code fix or capture nearest diagnostic; record fail/diagnostics in `quickstart.md`.
- **Post-fix UI Verification for Bugfix**: rerun same filter after fix; if external stand still has old deployment, request owner deployment before external E2E.
- **Git branch/commit for bugfix**: branch `FIX-021-subscription-cancel-scheduled`; commit `fix(FIX-021): subscription-cancel-scheduled`.
- **Launching UI tests**: default local readiness `GET http://localhost:64921/Chats`; external diagnostic allowed with `$env:PORTAL_UI_FIX021_BASE_URL="https://platform-test.chatby.link"`.
- **Testing `.env.example`**: Not applicable.
- **Database checks**: confirm no changes under `Database/` or `Portal/Data/ApplicationDbContext.cs`.
- **Feature Backlog Closeout**: Not applicable.

## Assumptions

- Stripe scheduled cancellation is represented locally by existing subscription fields/status or provider update metadata after paid-to-Free selection.
- A paid plan with scheduled cancellation remains the current plan until period end.
- Deploy to `platform-test.chatby.link` is owner-controlled; post-fix external E2E may be blocked until owner deploys this branch.
