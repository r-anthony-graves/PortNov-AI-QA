# Contract: Checkout flow and MVC routes

## Authentication and authorization

All routes require an authenticated Portal user. User identity is taken from ASP.NET Core Identity, not from route/query/form user id fields.

All POST routes require antiforgery validation.

## Routes

### `GET /Billing/Plans`

Renders the self-service plan selection page.

Server behavior:
- load current user plan assignment from `UserPlanAssignments`
- load current normalized billing state from `IBillingStatusReader`
- load active Free/Basic/Gold plans from `Plans`
- load active paid plan price metadata from `PlanBillingPrices`
- load current pending checkout/change intent if one exists
- do not call Stripe

UI behavior:
- show current plan and billing status block
- show Free/Basic/Gold plan cards
- mark current plan as current
- disable actions that cannot be performed because of missing config/price/current data
- show TempData/shared notifications for return/error states

### `POST /Billing/Plans/Start`

Starts a plan change request for `TargetPlanId`.

Form fields:
- `TargetPlanId`: integer plan id

Fields not accepted:
- user id
- provider price id
- provider mode
- checkout session id
- assignment id
- billing customer/subscription id

Server behavior:
- validate target plan is active
- classify change kind:
  - current Free to paid: Stripe Checkout Session
  - paid to higher paid: Stripe subscription change/upgrade
  - paid to lower paid or Free: Stripe scheduled downgrade/cancel at period end
  - current target: no-op with safe notification
- create `BillingCheckoutIntent` before calling Stripe
- for Stripe Checkout, redirect to provider-hosted Session URL
- for provider subscription change, redirect back to `GET /Billing/Plans` with pending/confirmed notification depending on provider response
- do not mutate `UserPlanAssignments` in this route

Success responses:
- `303` or MVC redirect to Stripe-hosted URL for checkout
- MVC redirect to `GET /Billing/Plans` for no-op or non-checkout accepted change

Failure responses:
- MVC redirect to `GET /Billing/Plans` with safe TempData notification
- no assignment mutation

### `GET /Billing/Plans/CheckoutReturn`

Browser return URL after Stripe-hosted checkout success.

Query fields:
- `session_id`: provider checkout session id, optional but expected
- `intentId`: local checkout intent id if included in return URL

Server behavior:
- record `ReturnedAtUtc` when the intent can be safely found
- show "payment is being confirmed" or "plan is already active" based on current trusted local state
- never set `Confirmed`
- never set `Applied`
- never mutate `UserPlanAssignments`

### `GET /Billing/Plans/CheckoutCancel`

Browser return URL after user cancels Stripe-hosted checkout.

Query fields:
- `intentId`: local checkout intent id if included in cancel URL
- `session_id`: provider checkout session id, optional

Server behavior:
- mark intent `Canceled` only if it has not already been confirmed/applied
- show safe cancellation notification
- do not mutate `UserPlanAssignments`

## Provider callback integration

FB-030 extends the FB-029 webhook/service path rather than adding a separate public endpoint.

Trusted provider events:
- correlate provider session/subscription metadata to `BillingCheckoutIntent`
- update `BillingCheckoutIntent` status
- persist normalized billing state first
- call assignment/entitlement services only from normalized billing state
- apply non-payment downgrade immediately when internal billing records show paid entitlement is no longer sufficient

Return routes are only user messaging routes; normalized Portal billing state is the authority.

## User-visible messages

Messages must use existing Portal notification conventions.

Examples:
- "Checkout opened in Stripe. Your plan will update after payment is confirmed."
- "Payment is being confirmed. Refresh this page in a moment if the plan is not updated yet."
- "Downgrade scheduled for the end of your current paid period."
- "Your paid plan could not be renewed, so your account was moved to the available lower plan."
- "Billing is temporarily unavailable. Please try again later or contact support."

Messages must not include raw Stripe errors, secret references or internal stack traces.
