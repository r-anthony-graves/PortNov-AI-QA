# Contract: Usage visibility and threshold email notifications

## MVC Routes

### GET `/Usage`

Builds and renders the authenticated user's usage overview.

Authorization:

- Requires authenticated Portal user.
- Reads only the current user's plan, usage counters and subscriptions.

View model:

```text
UsageOverviewViewModel
  PlanCode
  PlanName
  PeriodStartUtc
  PeriodEndUtc
  Limits[]
  Subscriptions[]
  SubscriptionForm
  HasConfirmedAccountEmail
  AccountEmailMasked
```

Behavior:

- Shows visible quantitative limits with `limit`, `consumed`, `remaining`, `percent`, `period`.
- Shows visible capabilities with enabled/disabled state and no fake consumed quota.
- Hides customer-hidden rows.
- Shows threshold form options only for eligible visible positive finite quantitative limits.
- If no active plan exists, renders an empty/error state with safe text and no subscription form.

### POST `/Usage/Subscriptions`

Creates or updates threshold subscriptions for selected quota keys.

Form fields:

```text
SelectedQuotaKeys: string[]
ThresholdPercent: int
```

Validation:

- Antiforgery token required.
- Authenticated user required.
- `ThresholdPercent` must be 1..100.
- `SelectedQuotaKeys` must contain at least one key.
- Every selected key must be eligible for current user: visible, positive finite quantitative limit, `SupportsThresholdNotifications = true`.
- Current user must have confirmed account email before enabling active email subscriptions.

Success:

- For each selected key, create active subscription or update existing active/disabled subscription to active with the new threshold.
- Redirect to `/Usage`.
- Set `TempData["InfoMessage"]`.

Failure:

- Return `Index` with validation errors or redirect with `TempData["ErrorMessage"]`.
- Never create subscriptions for invalid, hidden, capability, zero-limit, unlimited/null or unknown keys.

### POST `/Usage/Subscriptions/{id}/Disable`

Disables a subscription.

Validation:

- Antiforgery token required.
- Authenticated user required.
- `id` must belong to current user.

Success:

- Set subscription status to Disabled.
- Set `DisabledAtUtc` and `UpdatedAtUtc`.
- Redirect to `/Usage`.
- Set `TempData["InfoMessage"]`.

Failure:

- Unknown or foreign `id` returns safe not found/forbidden behavior without revealing another user's data.

## Service Contracts

### `IUsageLimitOverviewService`

```csharp
Task<UsageOverviewViewModel> BuildOverviewAsync(
    string ownerUserId,
    DateTime? nowUtc = null,
    CancellationToken cancellationToken = default);
```

Responsibilities:

- Resolve current active plan assignment.
- Load active plan limits/capabilities.
- Apply `UsageLimitDisplaySettings` with default-visible fallback.
- Load current-period counters.
- Load active subscriptions.
- Compute percent/remaining/status labels.
- Mask account email and expose confirmation state.

### `IUsageLimitSubscriptionService`

```csharp
Task<UsageLimitSubscriptionResult> SaveAsync(
    string ownerUserId,
    UsageLimitSubscriptionFormViewModel form,
    CancellationToken cancellationToken = default);

Task<UsageLimitSubscriptionResult> DisableAsync(
    string ownerUserId,
    Guid subscriptionId,
    CancellationToken cancellationToken = default);
```

Responsibilities:

- Validate owner, confirmed email, threshold and selected quota keys.
- Create/update one subscription per selected key.
- Disable only current user's subscriptions.
- Return safe user-facing result messages.

### `IUsageLimitThresholdEvaluator`

```csharp
Task EvaluateAsync(
    QuotaConsumeResult consumeResult,
    CancellationToken cancellationToken = default);
```

Invocation:

- Called by quota runtime after successful `ConsumeAsync` or `ConsumeAcceptedOverageAsync`.
- Only invoked when `ConsumedQuantity > 0`, `UsageEventId` is present and `Decision.IsAllowed` is true.

Responsibilities:

- Ignore hidden/ineligible quota keys.
- Find active subscriptions for `consumeResult.Decision.UserId` and `QuotaKey`.
- Compare `UsedQuantity` after consume to subscription threshold.
- Insert idempotent `UsageLimitNotificationDelivery` row before sending email.
- Send one email per user/quota/threshold/period at most.
- Catch/log delivery failures and update audit status without rolling back quota usage.

Threshold rule:

```text
PercentUsed = UsedQuantityAfterConsume * 100.0 / EffectiveLimit
If PercentUsed >= ThresholdPercent and no delivery row exists for the same user/quota/threshold/period, send email.
```

## Email Contract

Recipient:

- Current `AspNetUsers.Email` only.
- Email must be non-empty and confirmed.

Subject:

```text
Product.Name usage limit reached: {DisplayName}
```

Body content:

- Plan name/code.
- Limit display name.
- Threshold percent.
- Consumed quantity.
- Limit value.
- Percent used.
- Current period start/end UTC.
- Link to `/Usage`.

Content restrictions:

- No chat transcripts.
- No attachment contents or file names.
- No SMS recipient/phone data.
- No provider secrets.
- No internal table names or stack traces.

Failure modes:

- No confirmed account email: delivery audit status `SkippedNoConfirmedEmail`.
- SMTP/email sender not configured: delivery audit status `SkippedEmailNotConfigured`.
- Email sender throws: delivery audit status `EmailFailed`.
- Duplicate delivery unique key conflict: log duplicate suppressed, do not send email.

## UI Contract

Navigation:

- Add top-level sidebar item after `Dialog Export`.
- Label: `Usage & Limits`.
- Icon: `fa fa-pie-chart`.
- Active state uses `Html.IsSelected(controller: "Usage")`.

Page layout:

- Use `_Layout`, `_Navigation`, `_TopNavbar`.
- Use `wrapper wrapper-content`, `animated fadeInRight`, `ibox`, Bootstrap grid.
- Use compact progress widgets inspired by `UILib/metrics.html`.
- Use `table table-striped` and `table-responsive` for limits/subscriptions.
- Use `form-group`, `form-control`, checkbox/multi-select pattern from `UILib/form_basic.html`.
- Use Portal notification stack for operation results.

Accessibility/UX:

- All form controls have labels.
- Submit and disable actions are keyboard reachable.
- Disabled/ineligible threshold options are absent rather than selectable.
- Mobile layout stacks without overlapping text/buttons.
