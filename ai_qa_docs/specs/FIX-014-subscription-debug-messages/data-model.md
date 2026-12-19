# Data Model: Subscription debug messages cleanup

## BillingPlansPageViewModel

Existing view model for `/Billing/Plans`.

- `PageTitle`: remains `Subscription`.
- `CurrentPlanId` / `CurrentPlanName`: existing current/effective plan state.
- `CheckoutEnabled`, `CheckoutDisabledMessage`, `PendingIntentId`, `PendingStatusLabel`: may remain internal model state, but technical text must not render in customer-facing plan cards outside Debug Panel.
- `Plans`: list of `BillingPlanCardViewModel`.

Validation and behavior:
- Page-level customer UI must not render the forbidden technical strings outside the Debug Panel.
- Existing route and authorization remain unchanged.

## BillingPlanCardViewModel

Existing card model for each visible plan.

- `PlanId`, `Code`, `Name`, `SortOrder`: unchanged.
- `IsCurrent`: drives current card green border and `Active` header badge/button state.
- `IsPaid`, `CanStartCheckout`: unchanged action behavior.
- `PriceLabel`, `ActionLabel`: unchanged customer-facing card text, except `ActionLabel=Current plan` remains allowed only inside the disabled action/button context.
- `ChangeLabel`: must not produce card header labels such as `Checkout required`, `Upgrade`, `Downgrade at period end` or `Move to free at period end`.
- `DisabledReason`: may remain as internal diagnostic source or be replaced by an internal reason field, but must not render as a separate under-button help/status line.
- `Limits`, `Capabilities`: unchanged.

State rules:
- Current card: green border, readable header/content, no extra under-button status text.
- Pending intent: action may be disabled, diagnostic goes to Debug Panel.
- Missing Stripe price mapping: paid action disabled, diagnostic goes to Debug Panel.
- Checkout unavailable: paid action disabled, diagnostic goes to Debug Panel.

## ServiceDebugMessage

Existing runtime-only diagnostic entity from `Portal.Models.Diagnostics`.

- `Id`: generated runtime id.
- `CreatedAtUtc`: runtime timestamp.
- `Level`: `Info`, `Warning` or `Error`.
- `Source`: planned values include `Subscription` and `Stripe Webhook`.
- `Message`: short sanitized summary.
- `Details`: safe key/value details only.
- `RequestPath`: `/Billing/Plans` for request-scoped Subscription diagnostics; null or webhook endpoint path for server-side webhook diagnostics.

Validation and privacy:
- No raw Stripe payload, signature header, secret refs, card/payment method data or unrelated PII.
- Messages are emitted only when `ServiceDebugPanel__LoginPattern` allows the target login/email.
- Messages are in-memory only and disappear after process restart.

## BillingProviderEvent / StripeEventEnvelope

Existing persisted audit/idempotency and parsed Stripe event models.

Relevant fields:
- `ProviderEventId`, `EventType`, `ProviderMode`, `ProcessingStatus`.
- `UserId`, `BillingCustomerId`, `BillingSubscriptionId`.
- `FailureCategory`, `FailureMessageSafe`.
- `RelatedCustomerId`, `RelatedSubscriptionId`, `RelatedInvoiceId`.
- `SanitizedMetadataJson`.

State transitions:
- Received -> Processed, Failed, Unsupported or Duplicate as currently implemented.
- Debug Panel message is emitted after the event has a safe processing result and an account mapping.
- Unmapped, invalid signature and malformed payload events are not routed to any account Debug Panel.

## Database Impact

No new tables, columns, indexes, constraints, EF Core models or Database project objects are planned. If implementation discovers a required schema change, planning must return to Database-project workflow before production code changes continue.
