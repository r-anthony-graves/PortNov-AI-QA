# Research: FB-030 Fee selection and self-service checkout

## 1. Billing page and navigation

**Decision**: create a standalone authorized page `Billing/Plans` and a left menu item `Billing` or `Plans`.

**Rationale**: Owner selects `1-A`; page important enough not to hide selection flow in profile/settings.corresponds to the backlog item FB-030 and separates the FB-031 account/customer portal from the selection plan.

**Alternatives considered**:
- Insert tariffs in account/settings page: rejected because FB-031 is not yet implemented and would mix selection checkout with subscription management.
- Public pricing page: Rejected as out of scope for FB-030.

## 2. UI composition and UILib references

**Decision**: use `ibox` page structure, Bootstrap grid, plan cards and status widgets in existing INSPINIA style.

**References**:
- `UILib/ecommerce_products_grid.html`: product cards, price, action buttons.
- `UILib/ecommerce_product_list.html`: list/table pattern for comparable plan details, without copying FooTable dependency.
- `UILib/widgets.html`: compact current status / billing status blocks.
- `UILib/buttons.html`: Bootstrap action buttons.
- `UILib/notifications.html`: user-visible success/error notifications.
- `UILib/sweetalert.html`: confirmation dialog reference; implementation must use Portal shared confirmation helper from `docs/Portal-UI-Conventions.md`.
- `UILib/ecommerce_payments.html`: anti-reference, because local credit-card form is forbidden.

**Rationale**: Portal already uses `_Layout`, `_Navigation`, `_TopNavbar`, `ibox`, Bootstrap and Font Awesome. FB-030 should look native to Portal, not like a new billing application.

## 3. Stripe-hosted checkout

**Decision**: use server-side Stripe Checkout Session creation and redirect the browser to Stripe-hosted `Session.Url`.

**Rationale**: `docs/StripeDoc.md#stripe-hosted-page` recommends a server endpoint that creates a Checkout Session, populates `success_url`, and redirects to the returned URL. This avoids local card fields and keeps PCI-sensitive payment UI hosted by Stripe.

**Implementation implications**:
- `GET /Billing/Plans` never calls Stripe.
- `POST` action creates a local `BillingCheckoutIntent` first, then creates a Stripe Checkout Session.
- The Stripe Checkout Session uses DB-backed `PlanBillingPrices.ProviderPriceId`.
- Metadata/client reference includes `portalUserId`, `targetPlanId`, and `checkoutIntentId`.
- `success_url` and `cancel_url` return only user-facing status; they never grant a plan.

## 4. Normalized billing state boundary

**Decision**: `UserPlanAssignments` update only from Portal's internal normalized billing state, not from raw browser redirects or raw provider payloads.

**Rationale**: Stripe return URLs can be reached before payment/subscription state is final, and raw webhook payloads should not be the business decision surface. FB-029 already introduced safe provider event processing and normalized billing records; FB-030 should make entitlement decisions from `BillingSubscriptions`, `BillingPayments`, `BillingProviderEvents`, `BillingCheckoutIntents` and `UserPlanAssignments`.

**Accepted internal signals**:
- active/paid normalized `BillingSubscription` state in the matching `ProviderMode`
- successful normalized `BillingPayment`/invoice state when payment is required for the current entitlement
- `BillingCheckoutIntent` correlated to the user/plan/provider mode and confirmed by trusted provider processing
- current paid period coverage via `BillingSubscriptions.CurrentPeriodEndUtc`
- duplicate provider events are idempotent and must not create duplicate active `UserPlanAssignments`

Stripe webhook processing may update these records and may call the internal entitlement evaluator as a shortcut after persistence, but webhook receipt itself is not the rule.

## 5. Upgrade and downgrade timing

**Decision**: owner choice `2-A`.

- Upgrade: apply the target plan immediately after trusted provider confirmation.
- Downgrade: schedule the target plan for the current paid period end after trusted provider confirmation; current paid access remains active until that date.
- Non-payment downgrade: if internal normalized billing state shows the paid period has ended and no sufficient paid entitlement remains, downgrade immediately to the selected downgrade target or Free.

**Rationale**: this is simple for users, matches common subscription expectations, and protects paid entitlement already purchased for the current period.

**Implementation implications**:
- `BillingCheckoutIntent.ApplyTiming` distinguishes `AfterProviderConfirmation` from `PeriodEnd`.
- For downgrade, store `ScheduledForUtc` from `BillingSubscriptions.CurrentPeriodEndUtc`.
- Do not deactivate current active assignment until the scheduled end date is reached or the provider confirms the effective change.
- If current period end is missing, block downgrade with a safe configuration/data error and do not mutate assignments.
- Classify upgrade/downgrade/no-op using DB-backed `Plans.SortOrder` for active Free/Basic/Gold plans.
- Add an internal entitlement evaluator that reads normalized billing state and applies immediate downgrade when non-payment/no paid entitlement is recorded.

## 6. Database and schema workflow

**Decision**: add `dbo.BillingCheckoutIntents` to the Database project and map it in EF Core; do not add EF migrations.

**Rationale**: project constitution and FB-029 require Database project as schema source of truth. The checkout intent is needed for audit, idempotency, support diagnostics and safe correlation between user click, provider session and plan assignment.

**Required checks**:
- `Database/dbo/Tables/BillingCheckoutIntents.sql`
- `Database.sqlproj` includes the table
- `ApplicationDbContext` maps the entity and relationships
- schema compare/sync to target DB before production use

## 7. Billing settings and prices

**Decision**: use existing FB-029 DB-backed provider settings and `PlanBillingPrices`; no new env var is required for FB-030.

**Rationale**: `Billing__Stripe__SecretKey` and `Billing__Stripe__WebhookSecret` already exist from FB-029. Stripe price IDs must stay business data, not code constants.

**Failure handling**:
- Missing active plan price mapping: show safe notification and log a safe category.
- Stripe checkout disabled/misconfigured: show safe notification and do not create provider session.
- Multiple active subscription states: block action and surface support-friendly message.

## 8. Logging and security

**Decision**: log structured billing events with safe identifiers and categories only.

**Rationale**: billing logs are operationally important, but must not expose card data, raw Stripe payload, secret values, billing address, or excessive PII.

**Allowed examples**:
- user id hash or internal user id where already used by Portal logs
- target plan id/code
- checkout intent id
- provider event id
- safe failure category

**Forbidden examples**:
- card fields
- raw Stripe payload
- secret keys/webhook secrets
- full customer billing address

## 9. Test strategy

**Decision**: add focused backend tests for orchestration/idempotency and a Playwright UI test for the page/redirect-trigger behavior.

**Backend coverage**:
- plan catalog loads Free/Basic/Gold from DB and active prices from `PlanBillingPrices`
- plan-change rank is determined by `Plans.SortOrder`
- checkout intent is created before provider session
- missing price/config produces safe failure
- return routes do not update assignments
- trusted confirmation applies upgrade once
- downgrade schedules period-end assignment without immediate entitlement loss
- non-payment/no paid entitlement after period end immediately downgrades through internal normalized state evaluation
- failed payment state from provider processing is persisted to normalized billing records and shown safely in UI

**UI coverage**:
- authorized user can open `Billing/Plans`
- current status and three plan cards render
- current plan action is disabled or marked current
- paid plan action uses confirmation/POST and handles safe error notification when Stripe config is disabled in test setup
- pending/cancelled/failed/non-payment downgrade messages render without overlap
- test uses `UiBrowserLauncher` and class/test names contain `FB030`
