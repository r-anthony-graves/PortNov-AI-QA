# Data Model: Billing Foundation and Payment Provider

## General rules

- All tables are placed in the `dbo` scheme.
- All provider-bound records contain `ProviderKey` and `ProviderMode`.
- For FB-029, the only `ProviderKey` is `StripeBilling`.
- `ProviderMode` values: `Test`, `Live`.
- Raw Stripe payload, card data, authorization headers, secret key and webhook secret are not saved.
- `UserPlanAssignments` does not change in FB-029.

## BillingCustomer

**Appointment**: The connection of the Portal user with the customer record of the payment provider.

**Field**:

- `Id`: `INT IDENTITY`.
- `UserId`: `NVARCHAR(450)`, FK -> `AspNetUsers.Id`.
- `ProviderKey`: `NVARCHAR(100)`, for example `StripeBilling`.
- `ProviderMode`: `NVARCHAR(20)`, `Test` or `Live`.
- `ProviderCustomerId`: `NVARCHAR(200)`, Stripe customer id.
- `Status`: `NVARCHAR(40)`, `Active`, `Archived`, `Error`.
- `CreatedAtUtc`, `UpdatedAtUtc`.

**Rules**:

- Unique active identity: `(ProviderKey, ProviderMode, ProviderCustomerId)`.
- Index by `(UserId, ProviderKey, ProviderMode)`.
- One user can have test and live customer records simultaneously.

## BillingSubscription

**Appointment**: Normalized subscription state for the user and plan.

**Field**:

- `Id`: `INT IDENTITY`.
- `BillingCustomerId`: FK -> `BillingCustomers.Id`.
- `UserId`: `NVARCHAR(450)`, FK -> `AspNetUsers.Id` for direct lookup.
- `PlanId`: `INT NULL`, FK -> `Plans.Id`.
- `ProviderKey`: `NVARCHAR(100)`.
- `ProviderMode`: `NVARCHAR(20)`.
- `ProviderSubscriptionId`: `NVARCHAR(200)`.
- `ProviderPriceId`: `NVARCHAR(200) NULL`.
- `Status`: `NVARCHAR(40)`.
- `CurrentPeriodStartUtc`, `CurrentPeriodEndUtc`: nullable `DATETIME2(7)`.
- `CancelAtPeriodEnd`: `BIT`.
- `CanceledAtUtc`: nullable `DATETIME2(7)`.
- `LastProviderEventId`: `NVARCHAR(200) NULL`.
- `CreatedAtUtc`, `UpdatedAtUtc`.
- `RowVersion`: rowversion for concurrency.

**Normalized statuses**:

- `Pending`
- `Active`
- `PastDue`
- `Canceled`
- `Unpaid`
- `PaymentFailed`
- `Incomplete`
- `Unknown`

**Rules**:

- Unique provider subscription: `(ProviderKey, ProviderMode, ProviderSubscriptionId)`.
- Index by `(UserId, Status)`.
- Index by `(CurrentPeriodEndUtc, Status)` for future lifecycle enforcement.
- `PlanId` may be null for unmatched events, but processing status must record the mismatch.
- Updating subscription status must not create/update `UserPlanAssignments`.

## BillingPayment

**Appointment**: normalized payment/invoice status from Stripe invoice events.

**Field**:

- `Id`: `INT IDENTITY`.
- `BillingSubscriptionId`: nullable FK -> `BillingSubscriptions.Id`.
- `BillingCustomerId`: nullable FK -> `BillingCustomers.Id`.
- `UserId`: `NVARCHAR(450) NULL`.
- `ProviderKey`: `NVARCHAR(100)`.
- `ProviderMode`: `NVARCHAR(20)`.
- `ProviderInvoiceId`: `NVARCHAR(200) NULL`.
- `ProviderPaymentIntentId`: `NVARCHAR(200) NULL`.
- `Status`: `NVARCHAR(40)`.
- `AmountDueMinor`: `BIGINT NULL`.
- `AmountPaidMinor`: `BIGINT NULL`.
- `Currency`: `NVARCHAR(10) NULL`.
- `PaidAtUtc`: nullable `DATETIME2(7)`.
- `FailureCategory`: `NVARCHAR(80) NULL`.
- `LastProviderEventId`: `NVARCHAR(200) NULL`.
- `CreatedAtUtc`, `UpdatedAtUtc`.

**Normalized statuses**:

- `Pending`
- `Succeeded`
- `Failed`
- `RequiresAction`
- `Unknown`

**Rules**:

- Unique invoice id where present: `(ProviderKey, ProviderMode, ProviderInvoiceId)`.
- Amounts are minor units and must be non-negative when present.
- Currency must be lower-case ISO-like code when present.

## BillingProviderEvent

**Appointment**: idempotency, processing status and audit for inbound provider events.

**Field**:

- `Id`: `INT IDENTITY`.
- `ProviderKey`: `NVARCHAR(100)`.
- `ProviderMode`: `NVARCHAR(20)`.
- `ProviderEventId`: `NVARCHAR(200)`.
- `EventType`: `NVARCHAR(160)`.
- `ProcessingStatus`: `NVARCHAR(40)`.
- `ReceivedAtUtc`: `DATETIME2(7)`.
- `ProcessedAtUtc`: nullable `DATETIME2(7)`.
- `RelatedCustomerId`: `NVARCHAR(200) NULL`.
- `RelatedSubscriptionId`: `NVARCHAR(200) NULL`.
- `RelatedInvoiceId`: `NVARCHAR(200) NULL`.
- `UserId`: `NVARCHAR(450) NULL`.
- `BillingCustomerId`: `INT NULL`.
- `BillingSubscriptionId`: `INT NULL`.
- `BillingPaymentId`: `INT NULL`.
- `FailureCategory`: `NVARCHAR(80) NULL`.
- `FailureMessageSafe`: `NVARCHAR(500) NULL`.
- `SanitizedMetadataJson`: `NVARCHAR(1000) NULL`.
- `CreatedAtUtc`, `UpdatedAtUtc`.

**Processing statuses**:

- `Received`
- `Processed`
- `Duplicate`
- `Unsupported`
- `Ignored`
- `Failed`

**Rules**:

- Unique idempotency: `(ProviderKey, ProviderMode, ProviderEventId)`.
- Valid unsupported events are persisted with `Unsupported` or `Ignored`.
- Invalid signature payloads are not persisted as trusted provider events; they are logged safely.
- No raw payload persistence.

## PlanBillingPrice

**Appointment**: DB-backed mapping between Portal plans and Stripe price ids.

**Field**:

- `Id`: `INT IDENTITY`.
- `PlanId`: FK -> `Plans.Id`.
- `ProviderKey`: `NVARCHAR(100)`.
- `ProviderMode`: `NVARCHAR(20)`.
- `PriceLookupKey`: `NVARCHAR(100)`, e.g. `PrimarySubscription`.
- `ProviderPriceId`: `NVARCHAR(200)`.
- `Currency`: `NVARCHAR(10)`.
- `BillingInterval`: `NVARCHAR(40)`, e.g. `Month`, `Year`.
- `IsActive`: `BIT`.
- `CreatedAtUtc`, `UpdatedAtUtc`.

**Rules**:

- Unique active mapping: `(PlanId, ProviderKey, ProviderMode, PriceLookupKey)` where `IsActive = 1`.
- `ProviderPriceId` is not a secret, but it is business data and must not be hardcoded in code.
- Free plan does not require a Stripe price mapping.

## ProviderSettings rows

`ProviderSettings` is reused for `ProviderKey = StripeBilling`:

- `Enabled` = `Boolean`
- `WebhooksEnabled` = `Boolean`
- `CheckoutEnabled` = `Boolean`
- `CustomerPortalEnabled` = `Boolean`
- `TestMode` = `Boolean`
- `SecretKeySecret` = `SecretReference`, value `Billing__Stripe__SecretKey`
- `WebhookSecret` = `SecretReference`, value `Billing__Stripe__WebhookSecret`

## Relationships

- `AspNetUsers` 1:N `BillingCustomers`
- `BillingCustomer` 1:N `BillingSubscriptions`
- `BillingCustomer` 1:N `BillingPayments`
- `BillingSubscription` 1:N `BillingPayments`
- `Plans` 1:N `BillingSubscriptions`
- `Plans` 1:N `PlanBillingPrices`
- `BillingProviderEvent` optionally references `BillingCustomer`, `BillingSubscription`, `BillingPayment`

## State Transitions

### Subscription

```text
Unknown/Pending -> Active      (subscription created/updated active, invoice paid)
Active -> PastDue              (subscription updated past_due)
Active/PastDue -> Canceled     (subscription deleted/canceled)
PastDue -> Unpaid              (subscription updated unpaid)
Any -> PaymentFailed           (invoice.payment_failed when mapped to subscription)
Any -> Unknown                 (unrecognized provider status stored safely)
```

### Provider Event

```text
Received -> Processed
Received -> Unsupported/Ignored
Received -> Failed
Duplicate delivery -> Duplicate or existing Processed returned without state mutation
Invalid signature -> no trusted event record; safe log only
```

## Data Migration / Backfill

- Existing Free users do not need billing records.
- Existing paid/manual `UserPlanAssignments` do not get automatic billing records in FB-029.
- Optional backfill for existing manual paid accounts must be separately documented before production sync.
- Schema sync must preserve `Plans`, `UserPlanAssignments`, quota tables and Identity tables.
