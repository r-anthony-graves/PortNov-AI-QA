# Contract: Subscription UI and Debug Diagnostics

## Subscription Page UI Contract

Route: `GET /Billing/Plans`  
View: `Portal/Views/BillingPlans/Index.cshtml`  
Page identity: `data-testid="fb030-billing-plans-page"`

The page must:
- render visible plan cards with `data-testid="fb030-plan-card"` and `data-plan-code`;
- keep plan action forms/buttons and existing antiforgery/confirmation behavior;
- render current plan card with a visible green border;
- render the current plan header badge as `Active`;
- keep `Current plan` allowed only as the disabled action/button label;
- not render change labels `Upgrade`, `Downgrade at period end` or `Move to free at period end` in card headers;
- not render any separate help/status message under action buttons.

The page must not render these strings outside `data-testid="fb038-service-debug"`:
- `Checkout required`
- `Another billing change is pending`
- `Plan is not connected to Stripe`
- `Checkout is currently unavailable`

## Subscription Debug Message Contract

Source: `Subscription`

When Debug Panel access is enabled for the current login/email, the catalog flow should emit sanitized messages for:
- pending billing change;
- paid visible plan without active Stripe price mapping;
- checkout unavailable or disabled by provider configuration.

Allowed details:
- `reason`
- `providerMode`
- `planCode`
- `planId`
- `pendingIntentId`
- `failureCategory`
- `checkoutEnabled`

Forbidden details:
- Stripe secret key or webhook secret values/references;
- raw provider payloads;
- user email from provider payload;
- payment method/card details;
- connection strings or tokens.

## Stripe Webhook Debug Message Contract

Source: `Stripe Webhook`

Webhook processing should emit a Debug Panel message only when the event maps to a Portal account login/email through existing billing data.

Allowed details:
- `eventType`
- `providerEventId`
- `providerMode`
- `processingStatus`
- `failureCategory`
- `billingCustomerId`
- `billingSubscriptionId`
- `relatedCustomerId`
- `relatedSubscriptionId`
- `relatedInvoiceId`

Behavior:
- processed, failed, unsupported and duplicate mapped events may produce distinct safe statuses;
- unmapped events must not be routed to arbitrary Debug Panel users;
- invalid signature or malformed payload results must not produce account-scoped Debug Panel messages unless a safe account mapping already exists, which is not expected for those branches;
- live update uses existing `ServiceDebugPanel` SignalR behavior.

## Test Contract

Backend tests should assert:
- forbidden plan-card texts are not exposed through rendered view model or Razor output path where feasible;
- debug sink receives `Subscription` messages for pending/missing-price/unavailable-checkout states;
- Stripe webhook mapped event emits a safe `Stripe Webhook` message;
- unmapped webhook event does not emit a Debug Panel message;
- debug details do not contain raw payload, signature, webhook secret or secret key.

UI tests should assert:
- `Subscription` page has no forbidden strings outside the Debug Panel;
- current card has green border on desktop and mobile;
- no `.help-block` or equivalent under-button status text is rendered inside plan cards;
- browser launch uses `UiBrowserLauncher`.
