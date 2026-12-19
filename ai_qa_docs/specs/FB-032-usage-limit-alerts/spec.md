# Feature specification: Usage visibility and limit notifications

**Feature Branch**: `FB-032-usage-limit-alerts`
**Created.**: 2026-05-27
**Status**: Draft
**Input description**: "ZFB-032: Usage visibility and limit notifications. To display current limits and quotasYou need to make an additional menu item on the left. The page displays the limit for the current tariff and the consumed quota.The list of limits to display must have the sign visible/hidden for the possibility of disabling the visibility of certain limits for the display.customers (default value visible). On the same page, you must make a form to subscribe to notifications atreaching the limit threshold.”

## Purpose and boundaries

- **Purpose of the user script**: give the owner of the Portal account a clear page of current usage by tariff limits:current tariff, visible limits, consumed quota, balance, percentage of the expense and settings of notifications to reach the threshold.
- **Outside the region**: change in quota enforcement rules, checkout/subscription lifecycle, change in tariff prices, separateday-by-day usage analytics, billing invoices, public pricing page, transfer of old usage events, creation of newa counter outside the FB-004 quota runtime, in-app UI to view limit notifications.
- **User roles affected**: Authorized user Portal as the account owner; operator/system administrator as the owner of the tariff matrix and visibility settings; runtime quota services as the source of usage.
- **BRD compliance**: implements [docs/Product.Name-BRD.md] (../../docs/Product.Name-BRD.md), US-020 "Selection of the tariff by number of messages", US-021 "View of use", US-022 "Notice of approaching the limit", sections 5.9.4, 8 and 9.
- **backlog correspondence**: implements [FB-032: Usage visibility and limit notifications] (../../docs/Feature-Backlog.md); uses runtime and quota data from FB-004, as well as the updated quota keys of FB-040.
- **Backlog closeout**: After successful implementation of item `FB-032` in `docs/Feature-Backlog.md` should be updated to `[x]` until final commit; if blocker is expected, item remains open and blocker is fixed.
- **Bug Backlog Compliance**: Not applicable.
- **Git workflow**: current branch `FB-032-usage-limit-alerts`.
- **MVP/US market/out-of-scope check**: The feature is included in the MVP because the user of a paid product needs transparent limits and warnings before blocking usage in the US market.

## Clarifications

### Session 2026-05-27

- Q: Where to place the new menu item on the left? A: Add top-level `Usage & Limits` after `Dialog Export`, icon `fa-pie-chart`, `UILib/metrics.html` and current `Portal/Views/Shared/_Navigation.cshtml`.
- Q: What is the subscription threshold? A: Threshold is set separately for each visible quota keyAllow you to select multiple limits per submit and create/update an independent subscription for each selected subscriptionlimit.
- Q: Which notification channel is included in FB-032? A: Email to confirmed account email via existing mechanismEmail confirmation in ASP.NET Core Identity plus backend audit/idempotency. In-app notification UI to make a separate futureFB and not implemented under FB-032.
- Q: For what limits is the threshold subscription available? A: Only for visible quantitative limits with positivenumeric limit and consumed quota; capabilities like ZZXPH0ZZ/unlimited/null, zero-limit and unlimited/null are displayed but notSelected for threshold.

## Current context and baseline

- FB-004 is a source of tariffs, limits and usage counters; FB-032 does not introduce parallel counters.
- FB-040 clarifies the meaning of quotas: `MonthlyMessages` = messages and attachments within open chat, `MonthlyChatLinkSends` = sending chat links, `MonthlySmsMessages` = monthly SMS quota, `Attachments` and `SmsSending`Z = capabilities.
- For the usage initial display page, it must include all active quota/capability definitions of the current tariff, for which customer visibility is not hidden.
- For quantitative limits, the page shows limit, consumed quota, remaining, percent used, and current period. ForThe page shows the state of enabled/disabled and should not simulate the consumed quota.
- Threshold subscriptions are available only for visible quantitative limits with positive numeric limit and consumedquota; capabilities, zero-limit and unlimited/null limits are not displayed as selectable options in subscription form.

## Current defect * (required for bugfix/FIX-XXX) *

Not applicable: this is a backlog feature of `FB-032`, not bugfix.

## UI, navigation and coordination * (required for UI changes) *

- **Pages affected**: A new secure Portal page for usage and account limits, operating name route: `/Usage`.
- **Shapes affected**: Subscription form for notifications upon reaching the limit threshold with the ability to select several visible limits; list/table of existing subscriptions with the ability to disable.
- **Affected tables/lists**: A table or list of visible limits of the current tariff; a list of active notification subscriptions.
- **Changes to sidebar/topbar/breadcrumbs/profile/search**: Add an item to the left Portal menu for a new usage page.
- **UI alternatives that require harmonization**: No, option A is chosen.
- **Selected and agreed decision**: add the top-level item `Usage & Limits` after `Dialog Export` in the left menu Portal, icon `fa-pie-chart`; page design as usage/metrics view with a table of limits and the form of email-threshold subscriptions.
- **UILib reference examples**: `UILib/metrics.html` for progress/usage widgets and sidebar pattern; `UILib/table_basic.html` for limit and subscription list; `UILib/form_basic.html` for threshold form; `UILib/notifications.html` and `UILib/toast_notifications.html` for success/error feedback.
- **Component style**: use the existing `_Layout`, `_Navigation`, `_TopNavbar`, `wrapper wrapper-content`, `ibox`, Bootstrap grid/forms/tables/progress bars and Font Awesome icons; new UI framework/build pipeline is not added.
- **Portal UI Conventions**: Preservation/deletion operations must use standard Portal notificationstack `TempData` or `window.Portal.notify`; page-level error/empty states should be INSPINIA/Bootstrap style without new decorative patterns.In-app UI for threshold notifications is not included in FB-032.

## User scripts and check *(required)*

### User history 1 - View current limits and usage (Priority: P1)

As a Portal account owner, I want to open a separate menu item and see the current tariff, tariff limits and consumed quota to understand how much resource has already been used.

**Why is this a priority?**: This is the core value of FB-032 and a prerequisite for conscious tariff management before blocking is achieved.

**Independent verification**: log in with the assigned tariff, open a new menu item, check the display of the current tariff and visible quota rows with the limit/consumed/remaining/percent/current period.

**Acceptance scenarios**:

1. **Dano.** The user has a current tariff and usage on several limits, ** when** he opens the usage page from theOn the left menu, **then** he sees the tariff name, the visible limits, the consumed quota, remaining and the percentage of the expense forcurrent period.
2. **Dano.** One of the quantitative limits is exceeded, ** when** the page displays usage, ** then** percent can be greater than 100%, consumed is not trimmed to limit, and remaining is displayed as 0 or "exhausted".
3. **Dano.** Capacity limit does not have a numerical use counter, **When** it marked visible, **then** the page showsenabled/disabled is a state without a false consumed quota and does not offer a threshold subscription for this capability.

---

### User History 2 - Managing the Visibility of Limits for Customers (Priority: P1)

As a tariff matrix operator, I want to have a visible/hidden sign at limits to hide technical or unsuitable limits from customers without disabling enforcement.

**Why is this a priority?**: The user directly requires a managed list of limits, and without it, the page can reveal internal or unprepared tariff parameters.

**Independent verification**: Mark one limit hidden in the tariff data, open the usage page by the account owner and make sure that the limit is not displayed, but runtime enforcement and counters continue to work.

**Acceptance scenarios**:

1. **Dano.** The new or existing tariff limit does not have an explicit visibility value, ** when** the data is read by the usage page, **then** the limit is considered visible by default.
2. **Dano.** The limit is marked hidden, ** when the user opens the usage page, ** then ** limit, consumed quota and notification controls are not displayed for it.
3. **Dano.** The hidden limit, ** when ** runtime checks enforcement, ** then ** hidden does not change the allow/block quota behavior.

---

### User history 3 - Subscription to threshold notifications (Priority: P2)

As an account owner, I want to sign up for a notification when I reach the limit threshold so that I know in advance that I am approaching the limit and avoid unexpected service blocking.

**Why is this a priority?**: Warnings implement BRD US-022 and reduce support over unexpectedly exhausted limits.

**Independent verification**: Create a threshold subscription for the visible limit, bring the consumed quota to the threshold, and verify that the user receives a notification once within the current period.

**Acceptance scenarios**:

1. **Dano.** The user opened the usage page ** when ** he selects one or more visible numerical limitspositive numeric limit and threshold, **then the system retains an independent subscription for eachthe selected limit and shows a standard notification of successful preservation.
2. **Dano.** The limit is marked hidden, ** when ** a user attempts to create a subscription to it through a UI or crafted request, ** then ** a subscription is not created.
3. **Dano.** usage crosses the active subscription threshold ** when ** quota consume is successfully saved ** then ** the system creates a notification event without duplication for the same user/quota/period/threshold.

### Border cases

- The user does not have a current tariff or the tariff is in an inactive/erroneous billing state.
- There is no expected limit row or limit value.
- Usage counter is missing for the current period: show consumed = 0 for the quantitative limit.
- Limit value is 0: show consumed, remain = 0 and status is unavailable/exhausted depending on the type of limit.
- Limit unlimited or null: show "no limit", consumed quota and no percent/remaining if such a model is supported by current data.
- Zero-limit and unlimited/null limits are not available for threshold subscription, even if they are visible.
- The user changes the tariff in the middle of the period: the page shows the current effective tariff limit and usage of the current period without transferring history.
- Multiple quota consume events simultaneously cross the threshold: notification must be idempotency-safe.
- Hidden limit already has an old subscription: the subscription stops working and is not shown to the client until the limit is hidden.

## Requirements * (required)*

### Functional requirements

- **FR-001**: Portal MUST add a secure usage page accessible from the left menu where the user sees the current tariff and usage at visible limits.
- **FR-002**: The Usage page MUST read limits and capabilities from the current FB-004 tariff source and consumedquota from existing ZZXPH0ZZ/ZZXPH1ZZ or an agreed runtime quota query without creating an independent counter.
- **FR-003**: For each visible quantitative limit, the page MUST show display name, quota key, limit, consumed, remaining, percent used, and the period to which usage relates.
- **FR-004**: For visible capability without numerical counter, the page MUST show display name and enabled/disabled state; the consumed/remaining/percent fields for such lines must be expressly not applicable.
- **FR-005**: The list of displayed limits MUST support customer visibility flag with visible/hidden values; default for existing and new limit definitions MUST be visible.
- **FR-006**: Hidden limit MUST NOT be displayed on the user page, in the subscription form, in the subscription list and in the customer servicenotification texts, but internal enforcement, audit and logs must remain available.
- **FR-007**: Initial visible quota set MUST cover a minimum of `MonthlyMessages`, `MonthlyChatLinkSends`, `MonthlySmsMessages`, `Attachments` and `SmsSending` if these keys are in the current tariff and not marked hidden.
- **FR-008**: The Usage page MUST have empty/error states for missing tariff, missing use counter and temporary read error.
- **FR-009**: A subscription form MUST allow you to create, update and disable a threshold subscription for one or moreseveral visible quantitative limits of the current user with a positive numeric limit.
- **FR-010**: Threshold MUST be validated by server-side and must not be accepted for hidden, unknown, capability, zero-limit or unlimited/null quota key.
- **FR-011**: Threshold MUST be specified separately for each eligible visible quota key;multiple limits in the form, the system MUST create or update a separate subscription row for each selected quotakey with the specified threshold.
- **FR-012**: Threshold notification within FB-032 MUST be sent to a confirmed user account emailvia the existing Portal email confirmation mechanism based on ASP.NET Core Identity and save backendaudit/idempotency record; if an account email is missing or not confirmed, an active email subscription should not be enabled.Runtime delivery must record safe skipped/audit status. In-app notification UI must be submitted to a separateFB is not implemented in FB-032.
- **FR-012a**: Email notification MUST be sent no more than once to user/quota key/period/threshold and may be sent again in the new usage period if the threshold is crossed again.
- **FR-013**: When crossing a threshold, the system MUST create a notification only after a successful quota consume, so that rejected/rolled back usage does not generate notifications.
- **FR-014**: Notification delivery MUST be idempotency-safe on user/quota key/period/threshold so that parallel consume events do not send duplicates.
- **FR-015**: Email notification content MUST include clear display name limit, current tariff, consumed/limit/percent and notIt should contain transcripts, attachment contents, SMS recipients, provider secrets or internal table names.
- **FR-016**: When you change visibility to hidden existing subscriptions on this key MUST stop displaying and activating for the client before returning visible.
- **FR-017**: A feature MUST NOT have a hardcode or Free/Basic/Gold tariff grid outside of seed/test data; runtime and UI must read existing limits from the database.

### Authorization and security

- **AUTH-001**: The Usage page is only available to authenticated Portal users and only shows the usage of the current account holder.
- **AUTH-002**: POST/PUT/DELETE Subscription forms require CSRF validation and server-side ownership validation.
- **AUTH-003: An ordinary user cannot change tariff limits, usage counters, visibility flags or other subscriptions.
- **AUTH-004**: Admin/ops change visibility remains a protected operation through the existing DB/admin workflow; the client usage page does not provide the visibility editor.
- **AUTH-005**: Logs, UIs and notifications should not disclose PII clients, SMS recipients, chat transcript, attachment contents, provider secrets and connection strings.

### Data and models

- **Substances**: `Plan`, `PlanLimit`, `PlanCapability`, `UserPlanAssignment`, `QuotaUsageCounter`, `QuotaUsageEvent`, customer visibility setting for quota/capability definitions, `UsageLimitNotificationSubscription`, email notification ZZXPH8Z record.
- **Changes to ApplicationDbContext/EF Core models**: add models/DbSet only for new subscription/delivery entities and visibility columns/settings if the current schema does not cover customer visibility.
- **Source of business data**: MS SQL via EF Core; Database project remains source of truth for ZZXPH0Z
- **Business settings/tariffs/limits**: Visibility default visible is stored in the database next to the tariff limit/capability definitions or in a separate reference table, but not in appsettings.
- **File configuration**: No new secrets/config is required if an existing email sender stack is used; if new sender settings are needed, `.env.example` should be updated with secure placeholders.

### Database and Database Project

- **Affected Database Project Objects**: `PlanLimits`, `PlanCapabilities` or new reference table for visibility; new tables for notification subscriptions and delivery/audit; indexes/constraints for idempotency.
- **Expected schema diff**: add customer visibility flag default visible for capabilities or equivalenttable-driven setting; add subscription table with user id, quota key, threshold, channel/status and period-aware delivery/audituniqueness.
- **Transfer/backfill/cleanup of data**: existing plan limits/capabilities is visible by default; old usage counters/events is not portable or rewritten.
- **Risks of deleting/changing existing data**: Hidden visibility does not remove limits, capabilities, usage counters, events or subscriptions; enforcement behavior does not change.
- **Remote target database for sync**: A standard remote target DB used by the Portal Database project schema compare/sync; a backup/snapshot or confirmed rollback plan is required before sync.
- **Checking plan after schema sync**: Check default visible for existing rows, hidden filtering, subscription constraints, idempotency delivery uniqueness and `QuotaUsageEvents` safety.

## Observations and errors

- **Logated events**: usage page loaded/failed, missing active plan, hidden quota filtered, subscription created/updated/disabled, threshold crossed, notification sent/skipped/failed, duplicate delivery skipped.
- Runtime service debug panel**: not required; sanitized Serilog events and persistent notification audit without ZZXPH0Z are sufficient
- **User errors**: Errors in reading usage and saving subscriptions are shown through standard Portal notifications and inline validation summary without stack trace.
- **Developer/operational errors**: missing quota metadata, inconsistent visibility config, invalid threshold config and delivery failures are logged with user id/account id, quota key and correlation id unclassified.

## Success criteria * (required)*

### Measurable results

- **SC-001**: An authorized user with a current tariff can go to the usage page from the left menu and see the current tariff, visible limits and consumed quota without reference to billing support.
- **SC-002**: 100% hidden limits are not displayed in the usage table, subscription form and customer notification texts, with backend enforcement for these limits remaining operational.
- **SC-003**: For quantitative limits, page view shows limit, consumed, remaining, percent and current period, and for capacity limits does not show false consumed/remaining values.
- **SC-004**: Threshold email notification is sent no more than once for one combination of user/quota key/period/threshold in parallel consume events and may be repeated in a new usage period.
- **SC-005**: All changes to the subscription state are protected by CSRF and ownership validation; the user cannot create a subscription to someone else's or hidden quota key.
- **SC-006**: Threshold form shows selectable options only for visible quantitative limits with positivenumeric limit; capabilities, zero-limit and unlimited/null limits are not available in selectable options and are rejectedserver-side.

## Verification plan

- **Minimum local inspection**: perform `dotnet build Portal.sln`; separately fix if Database.sqlproj requires inaccessible SSDT/MSBuild tooling.
- **Backend checks**: add tests for visibility default visible, hidden filtering, usage aggregation/query, capabilitydisplay, threshold validation, subscription ownership, idempotent notification delivery andno-notification-on-rolled-back usage.
- **UI checks**: add/update Playwright UI tests in `Portal.UiTests` for sidebar entry, usage page table/cards, formvalidation, subscription create/update/disable, hidden limit absence, empty/error states, desktop/mobile layout and no overlap. TestsYou should use `Portal.UiTests/UiBrowserLauncher.cs`.
- **Launching UI tests**: check the `GET http://localhost:64921/Chats`; if the Portal is not running, raise the `docker compose -f Util/docker-compose.yml up --build -d`, wait for the `/Chats`, run the `dotnet test Portal.UiTests/Portal.UiTests.csproj --settings Portal.UiTests/portal-ui.local.runsettings --filter <filter>`, then stop the compose stack if it was raised only for the test.
- **Testing `.env.example`**: not applicable if an existing email sender stack is used; if new sender settings are added, add only secure placeholder variables.
- **Database checks**: schema compare/sync plan, check default visible for existing rows, check hidden rows, check uniqueness for notification deliveries, save usage ledger.
- **Feature Backlog closeout**: After successful checks, update `docs/Feature-Backlog.md` item `FB-032` to `[x]` and enable itchange to final commit; if item remains `[ ]`, specify blocker and do not call feature completed.

## Assumptions

- Usage period for monthly limits remains UTC calendar month, as in ZZXPH0ZZ/ZZXPH1ZZ.
- The page shows the use of the owner of the Portal account, not the use of the end client of ChatWebApp.
- Visibility flag manages only client visibility on the usage page and in client notifications; enforcement, audit and admin/ops diagnostics remain internal.
- Prior to admin, UI visibility can be managed via Database seed/admin data workflow.
- Notification subscriptions refer to the current Portal user/account and are not sent to chat end customers; email channelUses only a confirmed account email because the email confirmation is already implemented in the existing Identity Flow.Portal.
- In-app UI for viewing threshold notifications will be decorated with a separate future FB; FB-032 is limited to email delivery, backend audit/idempotency and standard UI notifications about the actions of the form.
