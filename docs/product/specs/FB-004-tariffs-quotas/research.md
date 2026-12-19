# Research: Tariffs and quotas

## Effective plan assignment

**Decision**: Add `UserPlanAssignment` with an expiration period and one active/effective user assignment at a time. For new users, a default active plan is assigned at bootstrap/registration flow; for existing users, a backfill is required before enforcement is enabled.

**Rationale**: This separates the flexible tariff grid from the hardcoded Free/Basic/Gold names and allows you to change the user tariff in the future without rewriting the usage history.

**Alternatives considered**:

- Store `PlanCode` directly in `AspNetUsers`: easier, but mixes Identity and billing/business state and worse supports the story.
- Always use Free in the absence of assignment: the risk of hidden fallback and unexpected locks / unlocks.

## Deactivated plans

**Decision: A deactivated plan is not available for new appointments and public selection, but already designated users remain on it until explicitly reassigned.

**Rationale**: This prevents the sudden blocking of existing customers and maintains auditability. The operator may migrate customers in a separate, explicit transaction.

**Alternatives considered**:

- Automatic Transfer to Default Active Plan: This can change your limits.
- Blocking all customers on a deactivated plan: operationally dangerous for MVPs

## Quota period

**Decision**: Monthly quotas are calculated according to the calendar month of UTC: "[the first day of the month at 00:00, the first day of the next month at 00:00]".

**Rationale**: UTC is easier to test, does not require an account timezone and does not depend on the future billing provider.

**Alternatives considered**:

- Rolling 30-day window from the destination date: more difficult to explain to the user and test.
- Account timezone: useful later, but requires profile/business timezone decision outside the scope of FB-004.

## Usage accounting

**Decision**: Use append-only `QuotaUsageEvent` for audit and `QuotaUsageCounter` for quick calculation of current usage. Write-off is transactional; counter is protected by concurrency token/rowversion or equivalent SQL Server verification.

**Rationale**: Only ledger is reliable for audit, but every runtime check does not have to scan all events. Counter gives a quick decision, events keep explainable.

**Alternatives considered**:

- Events only: Simpler than schema, more expensive than runtime and more difficult concurrency.
- Only counters: quick but lost expense audit and reset diagnostics.

## Reset usage and temporary override

**Decision**: Add `QuotaAdjustment` with `ResetUsage` and `TemporaryOverride` types. Reset nullifies the estimated usage of the selected quota key/period while retaining usage events. Override changes the effective limit before expiration or manual deactivation.

**Rationale**: Operational scenarios such as “accounting error” and “give time margin” are different and should have a different audit trail.

**Alternatives considered**:

- Reset only: does not cover the time extension without losing the actual history.
- Override only: does not cover an explicit correction of erroneously accrued usage.

## SQL templates

**Decision**: Document SQL templates in `specs/FB-004-tariffs-quotas/sql-templates.md` with placeholders, pre-check SELECT, transaction wrapper, expected result and rollback guidance.

**Rationale: Admin UI is out of scope, but the operator needs safe, repeatable operations. Documentation does not become the source of truth for schema or runtime rules.

**Alternatives considered**:

- Store scripts in `Database` post-deployment: It is dangerous because operating actions do not have to be performed automatically at schema sync.
- Do not document SQL: will result in ad hoc changes to business-critical tables.
