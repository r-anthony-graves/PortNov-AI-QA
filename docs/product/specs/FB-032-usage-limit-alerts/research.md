# Research: Usage visibility and limit notifications

## Decision: Usage overview reads existing quota counters

**Decision**: The usage page reads limits from the current assignment plan, display metadata from `UsageLimitDisplaySettings`, consumed quota from `QuotaUsageCounters` for the current UTC period, and does not create a separate use counter.

**Rationale: ZZXPH2ZZ/ZZXPH3ZZ has already made ZZXPH0ZZ/ZZXPH1ZZ source of truth for enforcement. If the UI counts usage separately, the client may see numbers that do not match the runtime block/allow decisions.

**Alternatives considered**:
- Recompute usage from `QuotaUsageEvents` on every page load: more accurately as an audit, but more expensive and duplicates counter semantics.
- New billing UI counter table: rejected because it violates the requirement not to duplicate the quota rules/counters.

## Decision: Display visibility uses a separate settings table

**Decision**: Add `UsageLimitDisplaySettings` with `ItemType`, `ItemKey`, `DisplayName`, `Description`, `IsCustomerVisible`, `SortOrder`, `SupportsThresholdNotifications`Z, ZZXPH8Z.

**Rationale**: Visibility and customer display metadata refer to the use showcase, not enforcement. One table.It covers both quantitative limits (`PlanLimits`) and capabilities (`PlanCapabilities`) without adding a UI meaning to both businesses.enforcement tables.

**Alternatives considered**:
- Add `IsCustomerVisible` to `PlanLimits` and `PlanCapabilities`: simpler, but duplicates display concerns and makes it difficult to configure the same keys in different plans.
- Hardcode visible keys in C#: Rejected because the user explicitly requires a visible/hidden-managed feature.

## Decision: Threshold eligibility is explicit and narrow

**Decision**: Threshold subscriptions are only available for visible positive finite quantitative limits with tracked usage and `SupportsThresholdNotifications = true`. Initial seed sets this for `MonthlyMessages`, `MonthlyChatLinkSends`, `MonthlySmsMessages`.

**Rationale**: Capabilities (`Attachments`, `SmsSending`), zero-limit and unlimited/null rows do not have the correct percentage scale.Active/campaign-like limits may be visible, but must not automatically become email thresholds without verified tracked.usage path.

**Alternatives considered**:
- Allow Every Visible Quantitative Limit: Can create subscriptions that will never work or inexplicably count.
- Allow capabilities: requires a separate "enabled changed" semantics derived from FB-032.

## Decision: Subscriptions are one active row per user/quota key

**Decision: `UsageLimitNotificationSubscriptions` stores one active record on `OwnerUserId + QuotaKey`. Multi-select form creates/updates one independent row per selected quota key.

**Rationale**: The user selects multiple limits with one submit, but each limit has an independent lifecycle.threshold and delivery history. Unique Active Index prevents duplicates and makes updates easier.

**Alternatives considered**:
- Store selected quota keys as JSON in one row: more difficult to validate server-side ownership/visibility, more difficult to disable a separate limit.
- Allow many active subscriptions per same quota with different thresholds: flexible, but FB-032 does not require multi-threshold escalation.

## Decision: Delivery idempotency is DB-enforced

**Decision**: `UsageLimitNotificationDeliveries` has a unique active key for `OwnerUserId`, `QuotaKey`, `ThresholdPercent`, `PeriodStartUtc`, `PeriodEndUtc`. Evaluator inserts delivery/audit row before email send; duplicate insert means skip.

**Rationale**: Parallel quota consume events can cross threshold together. Application locks reduce local races, but DB uniqueness is the reliable cross-process guard.

**Alternatives considered**:
- Check then send without unique constraint: race-prone.
- Queue/background worker: unnecessary distribution for current scope and conflicts with "no new distributed components" principle.

## Decision: Email uses existing account email and sender stack

**Decision**: Send threshold email to the current Identity account email only when the user has a non-empty confirmed email. Use existing `IEmailSender`/SMTP configuration; no new `.env.example` settings are introduced.

**Rationale**: User requested account email. Using confirmed Identity email prevents accidental delivery to unverified addresses and reuses already configured SMTP behavior.

**Alternatives considered**:
- Use event notification recipients: those are chat-template recipients and may not represent account owner.
- Add separate notification email field: useful later, but not requested and adds profile/account management scope.

## Decision: Evaluate after successful quota consume

**Decision**: `QuotaService` calls `IUsageLimitThresholdEvaluator` after successful consume/accepted-overage with a persisted usage event and updated counter. Notification failures are caught/logged and do not rollback usage.

**Rationale**: Centralizing evaluation inside quota runtime covers all producers (`ChatWebApp`, Portal operator messages, link sends, SMS) without requiring every feature-specific service to remember notification logic.

**Alternatives considered**:
- Evaluate only when user opens usage page: misses proactive email.
- Evaluate in each consumer service: fragile and likely to miss future quota consumption paths.

## Decision: UI follows metrics/table/form references

**Decision**: Use `UILib/metrics.html` for sidebar `fa-pie-chart` and compact progress/usage blocks, `UILib/table_basic.html` for responsive limits/subscriptions tables, `UILib/form_basic.html` for multi-select/threshold form, and Portal notification stack per `docs/Portal-UI-Conventions.md`.

**Rationale**: This matches the agreed top-level navigation and existing INSPINIA/Bootstrap visual language.

**Alternatives considered**:
- Billing tab under profile/subscription: rejected during clarify; owner selected top-level sidebar.
- New JS chart library: unnecessary; progress bars and tables are enough for current quotas.
