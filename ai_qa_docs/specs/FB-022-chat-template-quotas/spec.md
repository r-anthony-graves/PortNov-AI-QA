# Specification of the feature: Application of quotas to chat templates

**Feature Branch**: `FB-022-chat-template-quotas`
**Created.**: 2026-05-27
**Status**: Draft
**Input description**: "ZFB-022: Application of quotas to chat templates. Apply runtime quota enforcement from FB-004 tocreation and active state of chat templates: checking the limit of active chats, user blocked state,Logging quota block and boundary scenario tests.

## Purpose and boundaries

- **Purpose of the user script**: Portal account holder must see and receive the same `ActiveChats` limit.for their chat templates, so that Free/Basic/Gold really limit the number of active templates, and lock over the limitIt was clear before the template was saved or activated.
- **Outside the region**: changing the numerical tariff limits of Free/Basic/Gold, billing/checkout and price lifecycle, shipping limitsChat links (`MonthlyChatLinkSends`), changing the rules of message consumption within the dialogue (`MonthlyMessages`) beyond the agreement of effective Freefallback for a new user, dashboard metric of active client sessions, campaigns, new admin pagetariff management, new frontend pipeline, change of public ChatWebApp UI.
- **User roles affected**: Authorized user Portal as the owner of chat templates; administrator/operator only to diagnose and manage tariff data through the existing DB/admin workflow without a new admin UI.
- **BRD compliance**: implements [docs/Product.Name-BRD.md](../../docs/Product.Name-BRD.md), Section 8 Tariff Plans (MVP) with the Active Chat limit of 3/10/50and section 9 "Configurable system restrictions" with the maximum number of active chats per user at the rate.
- **backlog correspondence**: implements [FB-022]: Application of quotas to chat templates (../../docs/Feature-Backlog.md); uses foundation `ZFB-004: Tariffs and quotas`, `ZFB-005: Configure the chat template and use visibility `FB-032`.
- **Backlog closeout**: After successful implementation of item `FB-022` in `docs/Feature-Backlog.md` should be updated to `[x]` until final commit; if blocker is expected, item remains open and blocker is fixed.
- **Bug Backlog Compliance**: Not applicable.
- **Git workflow**: current branch `FB-022-chat-template-quotas`.
- **MVP/US market/out-of-scope check**: The feature is included in the MVP for the U.S. market because the Free tariff should limit the cost and volume of available chat templates, and paid rates should give a predictable expansion of active templates.

## Clarifications

### Session 2026-05-27

- Q: What is active chat for FB-022? -> A: Active = any non-archive chat template (`!IsArchived`); separate `Active/Inactive/Blocked` status is not added, active links do not increase `ActiveChats`.
- Q: What to do with existing downgrade or legacy state templates if the active count is already above the limit? -> A: Onlyblock the creation of new active templates; existing templates do not automatically turn off or require UI selectionExcess templates.
- Q: How to display a blocked state in UI? -> A: On `/Chats` show quota summary/alert and disabled `New template`; direct `/Chats/Create`Blocked state without editable create flow. Save-time validation is server-side protectioncrafted/stale requests.
- Q: How to store/calculate usage for state-based `ActiveChats`? A: `ActiveChats` is considered live query by non-archive `ChatTemplates`; `QuotaUsageCounters` and `QuotaUsageEvents` are not created or updated for it.
- Q: How to use `ActiveChats` if the user does not have an effective assignment plan? -> A: Use default activeFree fallback; if Free plan/fallback is not configured, return configuration error and block creation.
- Q: Should `ActiveChats` participate in threshold notifications from FB-032? -> A: `ActiveChats` is displayed on `/Usage`, but is not available for threshold notifications in FB-022.

## Current context and baseline

- `ActiveChats` already exists as a quota key in FB-004 and seed tariff limits: Free = 3, Basic = 10, Gold = 50.
- `FB-005` has explicitly issued quota enforcement for active chat templates in `FB-022`.
- The current `ChatTemplate` has `IsArchived`, but does not have a separate `Active/Inactive/Blocked` status.
- Now `/Chats/Create` creates `ChatTemplate` without quota-check, and `/Usage` builds the `ActiveChats` string from `QuotaUsageCounters`; this is incorrect forState-based limits. FB-022 must consider `ActiveChats` live query by `ChatTemplates` owner with `IsArchived = false`, without ZZXPH8ZZ/ZZXPH9ZZZ recording.for that key.
- For the owner case raised before the start of FB-022, a working business interpretation: one new active chat template on Freemust give usage `1 of 3' and remaining `2`; one active chat link for this template does not add another `ActiveChats`.
- Dashboard card "Active chats" from FB-019 refers to active client sessions/conversations and is not a tariff quota use `ActiveChats`.
- If the user does not have an explicit effective assignment plan, FB-022 must use the same default active Free.fallback as well as usage visibility; no configured Free fallback is configuration error and blockscreating a new template.
- `ActiveChats` should be displayed in `/Usage` as a visible limit row, if not hidden through FB-032 visibility settings, butThe threshold subscription controls are not shown and the backend threshold validation does not accept the key.
- **Owner-approved rationale for inclusion in ZZXPH0Z**: project owner confirmed that observed `QuotaExhausted` stateThe new registered user is treated as an in-scope acceptance condition of FB-022 and not as a separate`FIX-XXX`. Reason: FB-022 introduces consistent effective-plan behavior for `ActiveChats` and `/Usage`; after a successfulThe user must have the same free fallback in the runtime `MonthlyMessages` path.Onboarding cannot be considered complete. Scope is limited to Free fallback matching for `MonthlyMessages`; numerical limitsBilling Lifecycle and Business Message Consumption Rules do not change.

## UI, navigation and coordination * (required for UI changes) *

- **Pages affected**: existing protected pages `/Chats`, `/Chats/Create`, `/Chats/Edit/{id}`; existing `/Usage` must show correct `ActiveChats` usage after implementing FB-022.
- **Shapes affected**: the form of creating a chat template; the existing edit/delete form is affected only by the fact that archiving frees the active slot.
- **Affected tables/lists**: list of chat templates on `/Chats`; use table/cards on `/Usage` for `ActiveChats` string.
- **Changes to sidebar/topbar/breadcrumbs/profile/search**: No new menu items are added; existing breadcrumbs and sidebar are retained.
- **UI alternatives that require harmonization**: No, the owner chose option A for all three questions.
- **Selected and agreed decision**: active chat = non-archive chat template; over-limit state only blocks creationnew templates; `/Chats` shows quota summary/alert and disabled `New template`, and direct `/Chats/Create` shows blocked state withouteditable create flow. Crafted/stale POST requests are further blocked by the server-side without creating a record.
- **UILib reference examples**: verified by `UILib/metrics.html` for quota/remaining widgets, `UILib/table_basic.html` for template list and usage rows,`UILib/form_basic.html` for create/edit validation, `UILib/notifications.html` and `UILib/toast_notifications.html` for standard success/error/blocked feedback, `UILib/tabs_panels.html` and `docs/Portal-UI-Conventions.md` forMaintain the current chat template tab shell.
- **Component style**: use the existing `_Layout`, `_Navigation`, `_TopNavbar`, `wrapper wrapper-content`, `ibox`, Bootstrap grid/forms/tables, Font Awesome icons and current partials ZZXPH5ZZ/ZZXPH6ZZ; the new UI ZZXPH9Z pipeline is not added.
- **Portal UI Conventions**: blocked/success/error feedback must go through the standard Portal notification stack (`TempData` or`window.Portal.notify`), tab behavior does not break, confirmation dialog remains only for destructive archive/delete actions.

## User scripts and check *(required)*

### User Story 1 - Creating a template within the limit (Priority: P1)

The owner of the account with the remaining quota `ActiveChats` creates a new chat template and receives the correct usage so that the tariff limit reflects the actual number of active templates.

**Why is this a priority?**: This is the main path of FB-022 and the direct answer to the case Free: after one active template remaining should be 2, not 3.

**Independent verification**: assign a Free plan to the user, verify the zero active template count, create onechat template and check that the template is saved and `/Usage` shows `ActiveChats` consumed = 1, limit = 3, remaining = 2.

**Acceptance scenarios**:

1. **Dano.** Free user has 0 active chat templates, ** when** he creates a valid new template, **then** the template is saved and usage `ActiveChats` becomes '1 of 3'.
2. **Dano.** Free user has 1 active chat template and 1 active link for it, ** when** he opens usage, ** then** `ActiveChats` remains `1 of 3` because links are not considered separate active chats.
3. **Dano.** The user created and then archived the template, ** when** it opens usage, ** then** archived template is not included in active count.

---

### User history 2 - Blocking creation beyond the limit (Priority: P1)

The account owner who has reached the `ActiveChats` limit should get a clear lock before the excessive active template appears.

**Why is this a priority?**: Without blocking, the Free/Basic/Gold tariff does not protect product restrictions, and the UI misleads the user.

**Independent verification**: create an active template for the Free 3 user, try to create a fourth one and make sure that the save does not create a new template, shows an understandable reason and logs the quota block.

**Acceptance scenarios**:

1. **Dano.** Free user already has 3 active chat templates, **When** he tries to create a fourth, **then**The system blocks the action, does not create a new record and shows a user-facing message about the `ActiveChats` limit.
2. **Dano.** Basic user has 9 active templates, ** when** he creates another one, ** then** the system allows saving and usage becomes '10 out of 10'.
3. **Dano.** Basic user has 10 active templates, ** when** he tries to open `/Chats/Create` directly or sendcrafted/stale POST, then the system blocks the action without a technical error and does not create a new record.

---

### User history 3 - Clear blocked state over the limit (Priority: P1)

The account owner should understand why the creation or active state of the template is not available, especially after a tariff change or legacy data where the active count is already above the limit.

**Why is this a priority?**: The user needs an actionable state, and the operator needs a diagnosable block cause without manual base analysis.

**Independent verification**: Prepare a user with an active count above the current limit, open `/Chats`, `/Chats/Create`and `/Usage`, check the agreed blocked state, no creation of new active templates and availability of sanitized logevent.

**Acceptance scenarios**:

1. **Dano.** The active count of the user is greater than the current limit, ** when** he opens `/Chats`, ** then** UI showsA warning with current usage and disabled `New template` without automatically disabling existing templates.
2. **Dano.** active count is above the limit, ** when ** the user tries to create a new template, ** then ** the action is blocked before the record is created.
3. **Dano.** The user has reduced the active count below the limit by archiving the template, ** when** he returns to creating the template, **then** the lock disappears.

---

### User Story 4 - `ActiveChats` correct line on Usage & Limits (Priority: P2)

The account holder must see in `/Usage` the same active chat count that is used by enforcement logic.

**Why is this a priority?**: usage visibility from FB-032 should explain the FB-022 locks; otherwise, the user sees remaining 3 with virtually one active template.

**Independent verification**: Create/archive templates and compare the `ActiveChats` string on `/Usage` with the actual number of active templates of the owner.

**Acceptance scenarios**:

1. **Dano.** The user has 2 active and 1 archived template, ** when** he opens `/Usage`, ** then** `ActiveChats` shows consumed = 2 and does not take into account archived template.
2. **Dano.** A new UTC month has come, ** when** the user opens `/Usage`, **then** `ActiveChats` does not reset to 0 because it is a current-state quota, not a monthly quota.
3. **Dano.** `ActiveChats` hidden via FB-032 visibility settings, ** when** the user opens `/Usage`, **then** the string is not displayed, but enforcement continues to work.

### Border cases

- The user does not have an effective assignment plan: default active free fallback is applied; if the fallback free plan is not configured, creation is blocked as configuration error.
- A new registered user without active `UserPlanAssignment` creates the first template and runs the first runtime chat:`ActiveChats` enforcement and runtime `MonthlyMessages` quota must use the agreed Free fallback; quota exhausted stateIt appears only when the Free monthly message limit is actually exhausted, not because of a missing assignment.
- The current plan has an missing or negative `ActiveChats` limit.
- `ActiveChats` limit is 0: Active template creation is always blocked; existing non-archived templates are not automatically disabled.
- The user tries to create a template with parallel requests when exactly one remaining slot is available.
- The user archives the template and immediately creates a new one in another tab.
- The user attempts to create a link for the existing template: the link state must not enlarge `ActiveChats`.
- The user tries to open someone else's template or crafted POST of another owner: quota result should not disclose someone else's data.
- Plan downgrade, legacy seed or manual DB change results in an active count above the limit.
- Usage visibility hidden for `ActiveChats` should not disable enforcement.
- Dashboard "Active chats" by session should not be used for the tariff limit.

## Requirements * (required)*

### Functional requirements

- **FR-001: The system MUST apply the `ActiveChats` quota when creating the chat template before inserting a new active template record.
- **FR-002**: `ActiveChats` use MUST reflect the current number of active chat templates of the owner, not the number of active chat links, chat sessions, sent links or messages.
- **FR-003**: Active template definition MUST use the current `!IsArchived` model: any non-archive `ChatTemplate` is considered active for `ActiveChats`; archived templates are not considered active.
- **FR-004**: For the current owner-case on Free, one active link within one active template MUST NOT increase `ActiveChats`; expected usage after creating one template = `1 of 3`.
- **FR-005**: Enforcement MUST read effective `ActiveChats` limit from current plan source FB-004 and not hardcode Free/Basic/Gold outside seed/test data.
- **FR-005a**: If the user does not have an explicit effective assignment plan, enforcement MUST apply default active free.fallback; if the fallback free plan is missing or incorrect, the creation of a new chat template MUST be blocked asConfiguration error without recording.
- **FR-005b**: Runtime quota enforcement for `QuotaKeys.MonthlyMessages`, used immediately after creation of template for client/assistant/system messages,MUST use the same effective fallback plan: active assignment for the current date, otherwise active visible free plan.The absence of an explicit assignment from a new user MUST NOT result in a ZZXPH1ZZ/configuration block if the Free plan and the Free plan are required.limit set.
- **FR-005c**: If the runtime quota path applies Free fallback, consumed/remaining/limit for `MonthlyMessages` MUST be considered as existingmonthly ZZXPH1ZZ/ZZXPH2ZZ for the user and Free plan limit; this does not change the state-based rule for `ActiveChats`, which remainslive count `ChatTemplates` without counters/events.
- **FR-006**: If the current active count + requested create quantity exceeds the effective limit, the system MUST block the action, do not create template and return the user-facing block reason.
- **FR-007: Template Archive MUST reduce the current active count for subsequent quota checks.
- **FR-008**: `ActiveChats` MUST NOT be reset by UTC calendar month; this is the current-state limit, unlike `MonthlyMessages`, `MonthlyChatLinkSends` and `MonthlySmsMessages`.
- **FR-009**: `/Usage` MUST show `ActiveChats` consumed/remaining based on the same live current-state active template count used by enforcement if `ActiveChats` is visible to the client.
- **FR-010**: Hidden visibility setting from FB-032 MUST NOT affect `ActiveChats` enforcement, customer display and threshold eligibility only.
- **FR-011**: The system MUST log allowed/blocked decisions for `ActiveChats` with user id, quota key, limit, used count,Requested quantity, plan code, reason and template id, if available, without prompt text, transcripts, link identifiers andsecrets.
- **FR-012**: Creating chat links, activation/deactivation chat links and sending chat links MUST NOT be spent or checked by `ActiveChats`; they remain their own limits and checks.
- **FR-013**: In parallel create requests, the system must ensure that the total number of active templates does not exceed the effective limit.
- **FR-014**: If active count is already above the limit due to downgrade or legacy data, the system MUST block onlycreation of new active templates; existing non-archival templates should not be automatically archived, deactivatedTransfer to a separate blocked state.
- **FR-015**: `/Chats` MUST show quota summary/alert at reached or exceeded limit and disabled `New template`;Direct `/Chats/Create` MUST show blocked state without editable create flow; POST MUST run server-sidequota validation for crafted/stale requests.
- **FR-016**: `ActiveChats` MUST NOT create or update ZZXPH1ZZ/ZZXPH2ZZ; monthly quota ledger remains only for expended periodic limits.
- **FR-017**: `ActiveChats` MUST be displayed on `/Usage` as a visible limit row if not hidden via FB-032 visibilitysettings, but MUST NOT be eligible for threshold notification subscriptions; subscription form and server-sidevalidation must exclude `ActiveChats`.

### Authorization and security

- **AUTH-001**: All pages and POST actions for chat templates remain available only to authenticated Portal users via ASP.NET Core Identity.
- **AUTH-002**: Quota checks are executed in the owner scope of the current Identity user id; the user cannot know the active count or limit of another owner through a crafted request.
- **AUTH-003: All state-changing template creation and archiving actions require anti-forgery validation and server-side validation.
- **AUTH-004**: A regular user cannot change `PlanLimits`, visibility settings or effective plan assignment via FB-022 UI.
- **AUTH-005**: Logs, UIs and errors shall not disclose system prompt, extraction rules, transcripts, client PII, link password/token, provider secrets or connection strings.

### Data and models

- **Substances**: existing `ChatTemplate` (owner, title, prompt fields, `IsArchived`, timestamps), existing `Plan`, `PlanLimit`, `UserPlanAssignment`, `UsageLimitDisplaySetting`; new template lifecycle/statusZ entities and `ActiveChats` ZZ ZZXPH8Z records are not added.
- **Changes to ApplicationDbContext/EF Core models**: No new EF models are required; the `ActiveChats` is considered to be an existing `ChatTemplate.IsArchived`.
- **Source of business data**: common MS SQL base via EF Core runtime access in `Portal`; `Database` project remains source of truth for schema/seed.
- **Business settings/tariffs/limits**: `ActiveChats` limit stored in MS SQL `PlanLimits` and already seeded for Free/Basic/Gold; display metadata for`/Usage`, if added/updated, must be stored in `UsageLimitDisplaySettings` or an equivalent DB-backed setting with `IsCustomerVisible = true` and`SupportsThresholdNotifications = false`; FB-022 does not transfer business limits to JSON/YAML/static config.
- **File configuration**: No new secrets/config is required.

### Database and Database Project

- **Affected Database Project Objects**: schema changes not expected; check existing `ChatTemplates`, `PlanLimits`quota tables/visibility seed and, if necessary, add only non-schema seed/display metadata for `ActiveChats` with thresholdsupport disabled.
- **Expected schema diff**: Nope. FB-022 uses the existing `dbo.ChatTemplates.IsArchived` as an active boundary and the existing `dbo.PlanLimits.ActiveChats`.
- **Transfer/backfill/cleanup of data**: Existing non-archived templates are considered active, existing archived templates are not considered active.
- **Risks of deleting/changing existing data**: schema sync must not delete existing `ChatTemplates`, `ChatLinks`, quota usage events/counters, plan limits or visibility settings; downgrade/over-limit handling must not physically remove templates.
- **Remote target database for sync**: The standard remote target DB used by Portal Database project schema compare/sync; manual approval and rollback/backup plan are required before destructive diff.
- **Checking plan after schema sync**: check `ActiveChats` seed Free/Basic/Gold, owner-scoped active count for `IsArchived`,absence of new ZZXPH2ZZ/ZZXPH3ZZ for `ActiveChats`, visibility/display metadata with threshold disabled, preservation of existing templates/links,absence of EF migrations and correct line `/Usage`.

## Observations and errors

- **Logated events**: active chat quota check allowed/blocked, active count computed, default Free fallback applied, template create blocked, template created within limit, template archived, over-limit legacy/downgrade state detected, missing default Free plan, missing `ActiveChats` limit, concurrency conflict.
- **Runtime quota fallback observability**: fallback/no-fallback outcomes for `QuotaService` should be logged to distinguish betweenA successful free fallback for a new user from a real missing free configuration or actual quotaExhaustion; logs must not contain prompt text, transcripts, client PII, or link secrets.
- **Runtime service debug panel**: not required; sanitized serilog events are sufficient.
- **User errors**: The locks are shown as an understandable Portal notifications/validation summary without a stack trace; the message should explain the current limit, the current count and the action to release the slot or change the plan.
- **Developer/operational errors**: Missing default Free plan, missing limit, invalid negative limit, failed DB save and concurrency conflict are logged through Serilog with correlation/user/template identifiers without sensitive data.

## Success criteria * (required)*

### Measurable results

- **SC-001**: On Free, after creating one active chat template and one active link for it, `/Usage` shows `ActiveChats` consumed = 1, limit = 3, remaining = 2.
- **SC-002**: 100% of attempts to create an active chat template over the effective `ActiveChats` limit are blocked until an additional active template record appears.
- **SC-003**: `ActiveChats` usage does not change when creating, activating, deactivating or sending chat links for existing template.
- **SC-004**: `ActiveChats` usage is not reset when switching to a new UTC month, is independent of `QuotaUsageCounters` and continues to equal the current active template count.
- **SC-005**: With 10 parallel attempts to occupy one remaining active slot, the final active template count does not exceed the limit, and all rejected attempts receive a block reason.
- **SC-006**: The user sees an understandable blocked state in the agreed UI at 1 page interaction or less from the point where he tried to create template.
- **SC-007**: quota block Logs contain quota key, plan code, used/limit/requested and owner/template identifiers, but do not contain prompt text, transcripts, link secrets or PII of end clients.
- **SC-008**: `ActiveChats` is displayed on `/Usage` with visible setting, but is absent from selectable threshold notification options and is rejected by server-side when crafted subscription request.
- **SC-009**: A new user without an explicit active assignment can create the first chat template and send the firstclient message / get the first assistant message on Free `MonthlyMessages`; `QuotaExhausted` appears only after the actualFree monthly message limit.

## Verification plan

- **Minimum local inspection**: perform `dotnet build Portal.sln`; separately fix if `Database.sqlproj` requires inaccessible SSDT/MSBuild tooling.
- *Backend checks**: add focused tests for Free/Basic/Gold active template limit, default free fallback when assignment ismissing, missing Free fallback configuration block, owner-scoped live count, links not counted, archive decreasescount, month border does not reset ActiveChats, no ZZXPH0ZZ/ZZXPH1ZZ are written for ActiveChats, hidden visibility does notDisable enforcement, ActiveChats not threshold eligible and rejected by subscription validation, missing/invalid limit,downgrade/over-limit blocks only new creation, concurrency race at last slot. Update runtime quota tests so thatZZXPH2ZZ/ZZXPH3ZZ for `MonthlyMessages` used Free Fallback without active assignment and did not return ZZXPH5ZZ/ZZXPH6ZZ for a new user.before the actual limit is exhausted.
- **UI checks**: add/update Playwright UI tests to `Portal.UiTests` for `/Chats` blocked state, create within limit, create within limitover limit, direct `/Chats/Create` over limit behavior, `/Usage` ActiveChats row, archive unblock behavior, desktop/mobile layout.no overlap, standard notifications. Add end-to-end acceptance trace for new/seeded user without activeassignment: create template -> create/open chat link/session -> send first message/initial assistant flow does not show `The service usage limit has been exhausted`.Tests must run the browser via `Portal.UiTests/UiBrowserLauncher.cs`.
- **Launching UI tests**: check the `GET http://localhost:64921/Chats`; if the Portal is not running, raise the `docker compose -f Util/docker-compose.yml up --build -d`, wait for the `/Chats`, run the `dotnet test Portal.UiTests/Portal.UiTests.csproj --settings Portal.UiTests/portal-ui.local.runsettings --filter <filter>`, then stop the compose stack if it was raised only for the test.
- **Testing `.env.example`**: No new secrets/config is required.
- **Database checks**: schema compare/sync plan, check seed `ActiveChats`, check no destructive changes, checkdisplay metadata/visibility with threshold disabled, post-sync smoke queries for active count on `IsArchived` and plan limit.
- **Feature Backlog closeout**: After successful checks, update `docs/Feature-Backlog.md` item `FB-022` to `[x]` and enable itchange to final commit; if item remains `[ ]`, specify blocker and do not call feature completed.

## Assumptions

- Chat templates are owned by a single Identity user and are not shared/team resources in an MVP.
- Active chat quota refers to non-archive chat templates and not to chat links and not to runtime sessions.
- The existing `/Usage` remains the only customer-visible overview for limits; FB-022 does not add a new sidebar item.
- Template archiving is a safe way to release an active slot; no separate inactive status is added to FB-022.
- `ActiveChats` is a current-state quota and is considered live query by non-archive `ChatTemplates`; synchronized counter and monthly `QuotaUsageCounters` are not used for it.
- Pricing/billing lifecycle may change the effective plan, but FB-022 does not implement checkout and does not change tariff prices.
