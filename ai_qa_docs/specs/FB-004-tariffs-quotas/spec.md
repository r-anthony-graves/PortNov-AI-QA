# Fetch specification: Tariffs and quotas

**Feature Branch**: `005-tariffs-quotas` (legacy; canonical new branch name: `FB-004-tariffs-quotas`)  
**Created.**: 2026-04-29  
**Status**: Draft  
**Input description**: “FB-004: Tariffs and quotas. Free/Basic/Gold, limits of messages, active chats, attachments, campaigns and parallel streams, application of restrictions in runtime. It is necessary to preserve the flexibility of parameters and tariffs: the tariff grid is not limited to the three mentioned tariffs, tariffs can be activated / deactivated, if necessary, urgent reset of limits for the client is necessary.

## Purpose and boundaries

- **Purpose of the user script**: ensure runtime application of Product.Name tariff quotas for platform users, so that the creation/use of chats, attachments, campaigns and messages is controlled by current limits from the database, and the system owner can manage tariff activity, use documented SQL templates of basic operations and urgently unlock the client without deploying the code.
- **Outside the region**: Direct billing/payment, Stripe checkout, invoices, tax calculation, public pricing site, user self-service upgrade/downgrade UI, creation of a new admin UI for tariff editing, change of client chat UI, SMS/email/AI provider delivery implementation, full-fledged usage analytics and team accounts.
- **User roles affected**: the user of the platform as the account owner and the consumer of quotas; the owner / operator of the system as the administrator of tariffs, appointments and emergency unlocks; the end client does not receive a new separate UI script in this feature.
- **BRD compliance**: implements [docs/Product.Name-BRD.md](../../docs/Product.Name-BRD.md), Sections 5.0 General Architectural Requirements: Configuration in a Database, 5.2.2 Link and Access Settings, 5.7 Notifications and Linking, 5.8.3 Additional Requirements, 5.9.1 User and Activity Metrics, 5.9.4 System and Operational Metrics, 8 Tariff Plans (MVP), 9 Customizable System Limitations, and 11 Ass and Dependencies.
- **backlog correspondence**: implements [FB-004: Tariffs and quotas] (../../docs/Feature-Backlog.md) from the "Fundament" section; uses the foundation of FB-002 "Settings, tariffs and limits in the database".
- **MVP/US market/out-of-scope check**: The feature is included in the MVP for the U.S. market because without applying Free/Basic/Gold quotas, the product cannot limit the cost of messages, investments and campaigns. Direct billing remains an out-of-scope MVP over BRD, but the tariff model should leave room for future commercial parameters.

## Clarifications

### Session 2026-04-29

- Q: What to do with already designated users if their tariff is later deactivated? -> A: Already-designated users remain on a deactivated tariff until explicitly reassigned; new appointments to this tariff are prohibited.
- Q: How to interpret urgent client unlocking: reset usage, temporary override or both? -> A: Both mechanisms are supported as separate audited operations: reset resets the usage of the selected quota key/period, override temporarily changes the effective limit without deleting the usage history.
- Q: How to determine the accounting period for monthly quotas? -> A: Monthly quotas are calculated according to the calendar month of UTC: from 00:00 the first day of the month to 00:00 the first day of the next month.

## UI, navigation and coordination * (required for UI changes) *

- **Pages affected**: existing pages and future runtime scenarios where quota resources are created or used; no new pages are added under FB-004.
- **Shapes affected**: No new forms are added; future chat/campaign/investment forms should use quota-check contract FB-004 before saving or launching.
- **Affected tables/lists**: User tables/lists are not added to the UI; system rates, destinations, and usage ledger are stored in the database.
- **Changes to sidebar/topbar/breadcrumbs/profile/search**: Nope.
- **UI alternatives that require harmonization**: No FB-004, because the admin UI of tariff and reset operations management is clearly out of scope; if required, a separate UI/navigation specification is needed.
- **Selected and agreed decision**: Save current `Portal` navigation; implement runtime policy/service contract and database-backed operations for rates, quotas, appointments and emergency reset without adding new screens.
- **Component style**: The existing `_Layout`, `_Navigation`, `_TopNavbar`, `ibox`, Bootstrap and Font Awesome are retained; the new UI framework/icon pack/build pipeline is not added.

## User scripts and check *(required)*

### User Story 1 - Application of active user tariff (Priority: P1)

As a platform user, I want the system to apply the limits of my active tariff when creating and using resources, so that the product behavior is predictable and appropriate to the selected volume.

**Why is this a priority?**: Without an active tariff and unified quota checks, any future messaging, chat, attachment and campaign scenarios will bypass business restrictions.

**Independent verification**: assign an active plan to the user, check for effective limits and make sure that the operation within the limit is allowed, and the operation beyond the limit is blocked by an understandable result.

**Acceptance scenarios**:

1. **Dano.** The user has an active tariff and has not exhausted the limit, ** when ** runtime script requests permission for the quota action, ** then ** the system returns the permission and fixes the cost upon successful execution of the action.
2. **Dano.** The user has reached the limit of active chats, messages, attachments, campaigns or parallel streams, ** when ** he tries to perform the corresponding action ** then ** the system blocks the action and returns the reason for blocking without a technical error.
3. **Dano.** the user does not have an explicit tariff assignment, ** when ** the quota is checked, ** then ** the system applies the agreed default active plan for new accounts or returns a diagnosable configuration error if there is no default plan.

---

### User Story 2 - Flexible tariff grid without a hard three plans (Priority: P1)

As a system owner, I want to manage tariffs as data so that you can add, hide, activate or deactivate a tariff without changing the code if the existing scheme already covers the necessary limits and capabilities.

**Why is this a priority?**: Free/Basic/Gold in BRD is the baseline for MVP, but the commercial grid can change; a hard three tariffs in the code will quickly block pricing experiments and operational changes.

**Independent verification**: add an additional active plan with the same types of limits to the database, assign it to the test user, and make sure that runtime gets the limits according to the plan data rather than the three-value hardcoded enum.

**Acceptance scenarios**:

1. **Dano.** The database has more than three rates, ** when** runtime reads the available active plans, ** then** it processes all active rates with valid limit/capability keys.
2. **Dano.** The tariff is deactivated, ** when ** the system selects a tariff for a new destination or a public list of active plans, ** then ** the deactivated tariff is not offered for new appointments.
3. **Dano.** The user has already been assigned to the tariff, which is later deactivated, ** when** he performs the quota actions, ** then** the system continues to apply this tariff until the user is explicitly reassigned and logs the use of legacy/deactivated assignment.

---

### User Story 3 - Urgent Customer Unlocking via reset/override (Priority: P1)

As a system owner/operator, I want to be able to urgently reset or temporarily redefine the limits of a particular client to unlock legitimate work without deleting usage history and without manually editing business logic.

**Why is this a priority?**: In early MVP, operational exceptions, accounting errors or urgent client cases are possible; a controlled unlocking method is needed that leaves an audit trail.

**Independent verification**: bring the test user to the limit, perform reset/override, repeat the action and check that it is allowed, and the history of reset/override is recorded separately from the usual use ledger.

**Acceptance scenarios**:

1. **Dano.** the user is locked at the quota exhausted, ** when** the operator performs reset usage for a specific quota key and period, **then** the usage of that period becomes zero for the calculation of the quota, and the original usage events remain available for audit.
2. **Dano.** The operator applies temporary override, ** when ** override expires or deactivates, **then ** the system returns to the active tariff limits without deleting the usage history.
3. **Dano.** reset/override is executed, ** when** audited, **then** a user record, quota key, cause, time, operator and type of transaction is available without disclosing secrets or unnecessary personal data.

---

### User Story 4 - Accounting for Quotas in Runtime (Priority: P2)

As a Product.Name system, I want to record the consumption of quotas by user and period, so that the limits of messages, active chats, attachments and campaigns are applied consistently in all future scenarios.

**Why is this a priority?**: The application of the limit requires not only a tariff directory, but also a sustainable usage accounting, suitable for diagnosis and future analytics.

**Independent verification**: perform a series of quota actions, check the user's ledger/counter and make sure that the repeated or unsuccessful operation does not overstate the cost.

**Acceptance scenarios**:

1. **Dano.** The quota action is successfully executed, ** when ** the system fixes the result, ** then ** the usage increases exactly by the agreed value for the corresponding quota key.
2. **Dano.** The action is rejected prior to execution or ended with an error without actual expense, ** when ** checks usage, ** then ** the quota is not debited.
3. **Dano.** The new UTC calendar month begins, ** when** the system calculates the effective use of the monthly quota, **then** the events apply and reset/override only the period from 00:00 the first day of the month to 00:00 the first day of the next month.

---

### User Story 5 - Documented SQL Charge Transaction Templates (Priority: P2)

As a system owner/operator, I want to have proven SQL templates for basic fare and quota operations so that before a separate admin UI comes along, data management is safe, repeatable and with less risk of manual error.

**Why is this a priority?**: FB-004 does not explicitly add an admin UI, but the tariff grid and emergency operations must be manageable; without documented SQL templates, the operator will be forced to write ad hoc queries to business-critical tables.

**Independent verification**: open a document with SQL templates, execute them on a test basis to create / deactivate a tariff, assign a plan to the user, view usage and reset/override, then check the expected changes and audit data.

**Acceptance scenarios**:

1. **Dano.** The operator needs to add a new tariff with limits and capabilities, ** when** he uses the SQL template from the documentation on the test base, ** then** the tariff appears as a valid active plan without violating the uniqueness/foreign key constraints.
2. **Dano.** The operator needs to deactivate the tariff, ** when** he uses the SQL deactivation template, ** then** new tariff assignments are blocked, and existing assignments and usage history are stored.
3. **Dano.** The operator needs to unblock the user immediately, ** when ** he uses the SQL template reset use or temporary override, ** then ** the operation leaves the audit record and does not delete the original usage events.

### Border cases

- If the active tariff does not have a mandatory limit or capability for the action being checked, the system must return the configuration error and pledge it, rather than silently permit the action without limit.
- If multiple active tariff assignments exist for a single user at a single point in time, runtime should return a diagnosable configuration error.
- If a tariff is deactivated, it should not be assigned to new users; existing assignments continue to be valid until explicitly reassigned and must be logged.
- If the reset/override quota is set with a invalid key, a negative value, an empty reason or no operator, the operation must be rejected by the server-side validation.
- If a SQL tariff transaction template is executed against a production-like base, it must require explicit parameters, pre-SELECT checks, transactions, and rollback/commit instructions; templates must not contain real user ids, email, secrets, or environment-specific values.
- If parallel requests attempt to spend the last available quota, only the allowable number of actions must pass; the rest are blocked at the limit.
- If schema sync suggests deleting existing tariff/reference/usage data, the sync must be stopped until manually agreed.

## Requirements * (required)*

### Functional requirements

- **FR-001: The system MUST assign the user of the platform exactly one effective tariff at a particular time.
- **FR-002**: The system MUST use tariffs, limits and capabilities from MS SQL via runtime data access; Free/Basic/Gold are baseline seed data, but the code MUST NOT limit the tariff grid to these three plans only.
- **FR-003**: The system MUST maintain active and deactivated rates; the deactivated tariff is not available for new appointments and public selection, but already designated users remain on it until explicitly reassigned, and historical appointments and usage records are not deleted.
- **FR-004**: The system MUST apply quotas for monthly posts, active chats, attachments, campaigns, maximum campaign contacts and parallel campaign streams based on active tariff and system limits.
- **FR-005**: The system MUST provide a single quota-check contract that returns permission/prohibition, quota key, effective limit, current use and a human-understandable reason for blocking.
- **FR-006**: The system MUST record successful quota expenditure in the use ledger/counter so that unsuccessful or rejected actions do not debit the limit.
- **FR-007**: The system MUST maintain an accounting period for periodic limits, including monthly message quotas; monthly quotas are counted from 00:00 on the first day of the month to 00:00 on the first day of the following month.
- **FR-008**: The system MUST support reset usage and temporary override as two separate user-specific operations, quota key and period without deleting historical usage events.
- **FR-009**: Reset/override MUST store transaction type, cause, operator, timestamp, affected quota key, affected user, affected period and activity/expire status.
- **FR-009a**: Reset usage MUST reset the estimated use of the selected quota key/period while retaining the original usage events for the audit.
- **FR-009b**: Temporary override MUST change the effective limit of the selected quota key/period before expiration or manual deactivation without changing the usage history.
- **FR-010**: The system must log quota blocked, quota consumed, plan assigned, plan deactivated, reset applied and override applied events through Serilog without secrets and redundant personal data.
- **FR-011: The system MUST NOT store tariff business rules, limits, tariff activity, reset/override rules or default plan in JSON/YAML/static config files.
- **FR-012**: The system MUST leave direct billing, pricing checkout and payment statuses out of scope; only business-friendly tariff fields that do not require integration with the payment provider are allowed.
- **FR-013**: The system MUST be compatible with future `ChatWebApp` runtime checks: client chat runtime should be able to use the same quota-check contract for messages and attachments.
- **FR-014**: The system MUST provide user-facing blocking results for future UI scenarios without disclosing internal table names, exception stack traces or sensitive details.
- **FR-015**: Implementing MUST check competitive quota consumption so that parallel requests cannot exceed the limit due to race condition.
- **FR-016**: Implementation MUST include documented SQL basic operations templates with tariffs and quotas for controlled database workflow before a separate admin UI is available.
- **FR-017**: SQL templates MUST cover the minimum: viewing active/deactivated tariffs, creating a tariff, changing limits/capabilities, deactivating the tariff, assigning a tariff to the user, viewing user/period usage, reset usage, temporary override and audit trail.
- **FR-018**: SQL templates MUST be parameterizable and safe to adapt: use placeholders instead of real identifiers/secrets, pre-SELECT checks, transaction blocks, expected outcome and rollback guidance.

### Authorization and security

- **AUTH-001**: Ordinary platform users can only consume their account quotas; they cannot change rates, assign plans, reset usage, or create overrides.
- **AUTH-002**: The management of tariff assignments, plan activation/deactivation and reset/override operations should only be available through the system administrator/operator Identity role/policy level.
- **AUTH-003**: Any state-changing tariff, destination and reset/override management operations must have server-side validation, anti-forgery protection for UI/form flows and not rely on client-side validation.
- **AUTH-004**: Operations with users and roles, if required for operator access, must go through standard ASP.NET Core Identity APIs.
- **AUTH-005**: Logs and audit trails should not contain API keys, tokens, secrets, complete end-customer messages or unnecessary personal data; internal identifiers and minimum business fields are acceptable.

### Data and models

- **Substances**: existing `Plan`, `PlanLimit`, `PlanCapability`, `SystemLimit` of FB-002; new or extended entities `UserPlanAssignment`, `QuotaUsage`, `QuotaUsageEvent`, ZZZXPH12Z, ZZXPH9Z, ZZXPH10Z or equivalent models.
- **Changes to ApplicationDbContext/EF Core models**: Models/queries are required for fare assignments, usage ledger/counters and reset/override; EF Core is used only as runtime access to the `Database` scheme, without EF migrations.
- **Source of business data**: common MS SQL database via EF Core runtime data access in `Portal`; `ChatWebApp` must be compatible with the same contract when connecting to messages/attachments.
- **Business settings/tariffs/limits**: tariffs, tariff activity, limits, capabilities, user assignment, usage and reset/override are stored in the database. The number of rates is not fixed; Free/Basic/Gold are the initial MVP data.
- **File configuration**: Only bootstrap/secrets/environment are allowed; business rules of tariffs, limits, reset/override and default plan are not stored in files. SQL templates are documentation of operations, not a source of runtime business rules.

### Database and Database Project

- **Affected Database Project Objects**: existing `dbo.Plans`, `dbo.PlanLimits`, `dbo.PlanCapabilities`, `dbo.SystemLimits`; new/extended tables for user plan assignments, quota usage/events, quota resets/overrides and constraints/indexesZ for efficient runtime-check. Separate documentation artifact with SQL templates should refer to these objects and not replace the schema source of truth.
- **Expected schema diff**: Adding accounting and assignment tables, foreign keys to `AspNetUsers` and `Plans`, unique constraints for one active user destination, indexes for `(UserId, QuotaKey, PeriodStartUtc, PeriodEndUtc)`, check constraints for non-negative usage/limit/override values and audit timestamps.
- **Transfer/backfill/cleanup of data**: An initial assignment of existing users to a default active plan or documented manual backfill is required before enforcement is enabled; historical FB-002 data is not deleted.
- **Risks of deleting/changing existing data**: risk of erroneous deletion of tariff/reference data and Identity users in schema sync; any drop/alter data loss operations must be stopped before manual approval.
- **Remote target database for sync**: the same remote target database that the owner updates through the schema compare/update for the `Database` project; before the sync you need a backup/snapshot or a confirmed rollback plan.
- **Checking plan after schema sync**: check the availability of new tables / constraints/indexes, baseline Free/Basic/Gold, the ability to add a fourth active tariff, assigning a user to a default plan, blocking over the limit, reset/override without deleting usage history, performing SQL templates on the test base and no EF migrations.

## Observations and errors

- **Logated events**: quota check allowed/blocked, quota consumed, quota reset applied, quota override applied/expired, plan assigned, plan deactivated, missing limit/capability, duplicate active assignment, concurrency conflict, database read/write failure.
- **User errors**: Future UI scenarios should receive an understandable reason: the limit is reached, the tariff is not available, the action requires another capability, the operation is temporarily unavailable due to configuration; no stack traces and table names.
- **Developer/operational errors**: Absent default plan, active assignment duplicates, invalid quota key, missing active tariff limit, parallel write-off conflict and unsuccessful schema/data sync should be diagnosed through Serilog and audit data.

## Success criteria * (required)*

### Measurable results

- **SC-001**: 100% of the quotas from the scope of FB-004 are checked through a single quota-check contract and read the limits from the database, not from hardcoded tariff names.
- **SC-002**: In the test base, you can have at least four active tariff plans with the same types of limits, and runtime correctly applies the tariff assigned to the user.
- **SC-003**: A user who reaches the limit in the current calendar month of UTC receives a lock before performing the action in 100% verified scenarios, and the user within the limit receives permission.
- **SC-004**: Urgent reset/override unlocks the selected user and quota key without deleting historical usage records and with an audit record of the reason/operator.
- **SC-005**: With 20 parallel attempts to spend the last available quota, the final use does not exceed the effective limit.
- **SC-006**: A deactivated tariff is not offered for new appointments, but historical user and usage data remains available for verification.
- **SC-007**: Documented SQL templates cover 100% of the basic operations of FR-017 and pass dry-run/manual verification on a test base without manually writing ad hoc SQL.

## Verification plan

- **Minimum local inspection**: perform `dotnet build Portal.sln`; separately fix if `Database.sqlproj` requires inaccessible SSDT/MSBuild tooling.
- **Backend checks**: Add focused tests for quota-check allowed/blocked decisions, default plan assignment, fourth tariff reading, plan deactivation, reset/override, period boundaries, idempotent/failed consume and concurrent consume.
- **UI checks**: check that FB-004 has not added new sidebar/topbar/breadcrumb/profile/search elements; for future UI scenarios, check the display of user-facing locks without technical details.
- **Database checks**: Check Database project/schema compare diff, new tables/constraints/indexes, seed/default data, backfill assignments, no EF migrations, no drop operations with loss of data, successful post-sync queries and SQL templates of the main tariff/quota operations on the test base.
- **Observability checks**: Check Serilog events quota blocked/consumed/reset/override/config error/concurrency conflict; make sure that logs do not contain secrets, tokens, full end-customer messages or unnecessary PII.

## Assumptions

- FB-002 has already created `Plan`, `PlanLimit`, `PlanCapability`, `SystemLimit` and baseline Free/Basic/Gold; FB-004 builds on top of them user assignment, expense accounting and enforcement.
- New users by default receive an active default plan, expected to be Free, unless the owner sets another active default in the database.
- “Customer” in the context of reset/override means the registered user of the platform and not the end customer who opens the chat link without registration.
- Monthly quotas are counted according to UTC calendar months; timezone/business-period rules can only be added by a separate future specification.
- Admin UI for tariff management and reset/override is not part of FB-004; prior to a separate UI feature, operations are performed via a protected application/service path and controlled database workflow.
- FB-004 SQL templates are intended for system owner/operator and test/controlled database workflow; they do not replace future admin UI and should not be used as runtime configuration source.
- Direct billing and prices are out of scope, but the tariff structure should not block future price metadata and payment integration.
