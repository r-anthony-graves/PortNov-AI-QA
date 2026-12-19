# Feature specification: Rate selection and self-service checkout

**Feature Branch**: `FB-030-self-service-checkout`  
**Created.**: 2026-05-19  
**Status**: Draft - ready for planning  
**Input description**: “ZFB-030: Fare selection and self-service checkout. The user can select Free/Basic/Gold, go toFree for a paid tariff through checkout, as well as initiate upgrade/downgrade. Tariff appointment in the system is updated onlyafter a confirmed billing status from the payment provider; for an MVP checkout flow must use concreteStripe Checkout module, gated by billing feature flags ([Stripe Checkout reference](../../docs/StripeDoc.md#stripe-hosted-page)). Payment errorsare shown by an understandable user message.

## Purpose and boundaries

- **Purpose of the user script**: give an authorized Portal user an easy-to-understand self-service route to choose a tariffFree/Basic/Gold, launch a Stripe-hosted checkout for a paid tariff and secure change of tariff destination only afterConfirmed Billing Status by Stripe.
- **Outside the region**: billing account/customer portal page from FB-031, usage visibility and limit notifications from FB-032,extended payment lifecycle enforcement/grace behavior from FB-033, invoices/receipts/tax/commercial details from FB-034, recovery/reconciliation failed billingevents from FB-037, public marketing pricing page, direct card form within Portal, generic payment gateway abstractionNew rates outside Free/Basic/Gold. Minimum immediate downgrade logic for internal non-paymentFB-030 so that the paid assignment does not remain active without a sufficient normalized billing state.
- **User roles affected**: authorized platform user as account holder and future subscription holder; Stripe asexternal checkout/provider; system owner/operator as responsible for Stripe feature flags, price mappings and schema sync.The end client of the chat link does not receive a new script.
- **BRD compliance**: implements [docs/Product.Name-BRD.md](../../docs/Product.Name-BRD.md), Sections 5.0 General architectural requirements: configuration in the database6.6 Tariffs and Billing, 8 Tariff Plans (MVP) and 11 Assumptions and Dependencies, primarily US-020tariff”.
- **backlog correspondence**: implements [FB-030: Fare Selection and Self-Service Checkout] (../../docs/Feature-Backlog.md) from the Billing and Payment section; relies on the completed foundation model [FB-029] (Z../FB-029-billing-foundation/spec.md).
- **Backlog closeout**: After successful implementation and validation, item `FB-030` in `docs/Feature-Backlog.md` should be updated from `[ ]` on`[x]` until final commit. If the blocker remains, the item remains open, and the blocker is recorded in the final report.
- **Bug Backlog Compliance**: It doesn't apply.
- **Git workflow**: feature branch `FB-030-self-service-checkout`; spec directory: `specs/FB-030-self-service-checkout`.
- **MVP/US market/out-of-scope check**: The feature is included in the MVP for the U.S. market as a minimum subscription checkout between Free/Basic/Gold. Direct Billing, invoices/receipts, tax details and post-MVP commercial scenarios remain outside the field.

## UI, navigation and coordination * (required for UI changes) *

- **Pages affected**: A separate authorized `Billing/Plans` page for self-service tariff selection and Stripe-hosted checkout.
- **Shapes affected**: POST-actions of choice / change of tariff on plan cards; field of card input, CVC, billing address and payment method are not created in Portal, as the user is redirected to Stripe-hosted checkout.
- **Affected tables/lists**: Tables are not required; a compact comparison of Free/Basic/Gold with the current tariff, price/interval, limits and available action is planned.
- **Changes to sidebar/topbar/breadcrumbs/profile/search**: add ZZXPH0ZZ/ZZXPH1ZZ to the left Portal menu to go to `Billing/Plans`; topbar, profile and searchThey don't change. Breadcrumbs pages should lead to Home -> Billing -> Plans or equivalent current Portal pattern.
- **UI alternatives that require harmonization**: There are no open alternatives; the owner has chosen option A. The options considered are:
  - Option A: A separate `Billing/Plans` page on the left menu, which can later become an entry point for the FB-031 account page.Reference: ZZXPH1ZZ/ZZXPH2ZZ for plan cards, `UILib/widgets.html` for compact current-status blocks, `UILib/buttons.html` for action buttons. Picked.
  - Option B: `Billing` tab inside the existing `User Settings`, next to Profile, with plan cards inside tabs pattern. Reference: `UILib/tabs.html`, `UILib/tabs_panels.html`, `UILib/widgets.html`. Rejected in favor of a separate billing entry point.
  - Option C: temporary billing block on dashboard/account overview without new navigation entry. Reference: `UILib/widgets.html`, `UILib/metrics.html`; UX is easier for MVP, but worse as the basis for FB-031. Overruled.
- **Selected and agreed decision**: a separate `Billing/Plans` page on the left Portal menu with plan cards for Free/Basic/Gold, compactThe current tariff/status and action buttons. UI relies on `UILib/ecommerce_product_list.html`, `UILib/ecommerce_products_grid.html`, `UILib/widgets.html` and `UILib/buttons.html`; card paymentForm from `UILib/ecommerce_payments.html` is not portable.
- **UILib reference examples**: verified by `UILib/ecommerce_product_list.html`, `UILib/ecommerce_products_grid.html`, `UILib/ecommerce_product_detail.html`, `UILib/widgets.html`, `UILib/buttons.html`, `UILib/notifications.html`, `UILib/sweetalert.html`, `UILib/tabs.html`,`UILib/tabs_panels.html`, `UILib/ecommerce_payments.html`. `UILib/ecommerce_payments.html` is used as an anti-reference for FB-030: the card form must not be transferred to Portal.Because checkout hosted by Stripe.
- **Component style**: use existing `_Layout`, `_Navigation`, `_TopNavbar`, `wrapper wrapper-content`, `ibox`, Bootstrap ZZXPH5ZZ/ZZXPH6ZZ,`btn`, ZZXPH8ZZ/status badges and Font Awesome icons. New UI framework, icon package or frontend build pipelineadd.
- **Portal UI Conventions**: operation results to show via general notification stack (Z`TempData["InfoMessage"]`, `WarningMessage`, `ErrorMessage`)or `window.Portal.notify`. Downgrade/cancel-like actions must use common confirmation dialog from `docs/Portal-UI-Conventions.md`; native ZZXPH5ZZ/ZZXPH6ZZ does notuse it. Tabs in FB-030 do not apply, as a separate page placement is selected.

## User scripts and check *(required)*

### User Story 1 - Compare tariffs and select action (Priority: P1)

As an authorized user, I want to see the current tariff and options available to Free/Basic/Gold with clear limits and price to choose the right plan without contacting the administrator.

**Why is this a priority?**: The user will not be able to start checkout or deliberately change the tariff if he does not see the current status, differences in plans and available action.

**Independent verification**: open the agreed tariff selection screen with Free, Basic and GoldCheck the display of the current plan, the disabled state for the current plan, the CTA for available transitions and the friendly messageWhen missing price mapping or disabled checkout.

**Acceptance scenarios**:

1. **Dano.** The user is authorized and has a Free plan, ** when** he opens the tariff selection screen, **then** he seesFree as a current plan, Basic/Gold as available paid options and does not see the form of entering card details in Portal.
2. **Dano.** The user is authorized and has a Basic plan, ** when** he opens the tariff selection screen, **then** BasicGold is available as upgrade and Free/Other downgrade action is displayed only according toagreed downgrade policy.
3. **Dano.** Stripe checkout disabled feature flag or no active Stripe price mapping for paid plan, **when**the user tries to select a paid plan, **then ** checkout does not start, and the user sees an understandable message abouttemporary inaccessibility of payment.

---

### User Story 2 - Switch from Free to paid fare via Stripe Checkout (Priority: P1)

As a Free plan user, I want to choose Basic or Gold and go to Stripe-hosted checkout to pay subscription and get a paid rate once the payment is confirmed.

**Why is this a priority?**: This is the basic income flow FB-030 and the minimum paid conversion path MVP.

**Independent verification**: under Free user select Basic/Gold, check to create a local checkout intent, redirect to Stripe-hosted Checkout Session and no change to `UserPlanAssignments` prior to the confirmed provider event.

**Acceptance scenarios**:

1. **Dano.** Stripe module enabled, `CheckoutEnabled = true`, test/live mode is defined, and for Basic there is active `PlanBillingPrice`, **when** FreeThe user selects Basic, **then** Portal creates a checkout intent, creates a Stripe Checkout Session in the subscription flow, andRedirects the user to the provider-hosted page.
2. **Dano.** The user returned to the success URL after Stripe Checkout, ** when** webhook confirmation is not yet processed,**Then** Portal shows a pending confirmation state and does not charge a paid rate only upon redirect.
3. **Dano.** Stripe webhook confirmed checkout/subscription/payment status for local checkout intent, ** when** event successfully processed,**Then ** Portal updates the user's tariff destination exactly once and shows the new current plan on the screen.tariff choice.

---

### User Story 3 - Initiate upgrade/downgrade without incorrect access (Priority: P1)

As a paid user, I want to initiate an upgrade or downgrade to change the plan, and the system doesn’t have to.issue or withdraw paid access prior to confirmed billing status and agreed timing.

**Why is this a priority?**: Backlog explicitly requires upgrade/downgrade, and an erroneous immediate plan change may result in loss of access, incorrect quota, or unpaid paid capabilities.

**Independent verification**: Under the Basic/Gold user, initiate an agreed plan change, verify confirmation UX fordowngrade/cancel-like actions, local pending state, absence of premature mutation `UserPlanAssignments`, idempotent application afternormalized billing confirmation and immediate downgrade at internal non-payment/no-paid-entitlement state.

**Acceptance scenarios**:

1. **Dano.** The user is on the paid plan, ** when** he initiates upgrade, ** then** the new tariff applies immediately after trusted provider confirmation, and pending state is displayed before confirmation.
2. **Dano.** The user initiates a downgrade/cancel-like transition, ** when** the action potentially reduces paid capabilities,**Then** Portal shows a confirmation dialog with clear consequences text and after provider confirmation plansdowngrade at the end of the current paid period.
3. **Dano.** The internal normalized billing state shows that the paid period is over and sufficient.No payment/active paid subscription, ** when** Portal rates paid entitlement, **then** current paid assignmentReduce immediately to the selected downgrade target or Free plan without waiting for the raw Stripe webhook as a business trigger.
4. **Dano.** Provider event on plan change is re-delivered, ** when** the system re-processes the event, **then** the tariff assignment is not duplicated and does not create a conflicting active assignment history.

---

### User Story 4 - Understandable Errors and Pending States (Priority: P2)

As a user, I want to see clear messages when cancelled checkout, failed payment, pending confirmation or configuration issue to understand what to do next.

**Why is this a priority?**: Payment scenarios often have external redirects and temporary uncertainty; silent failure looks like loss of money or access.

**Independent verification**: Simulate cancel URL, failed payment event, disabled provider, missing mapping and pending confirmation; check notification/error copy and no technical Stripe internals in UI.

**Acceptance scenarios**:

1. **Dano.** User cancels checkout on Stripe-hosted page, ** when** he returns to Portal, **then** currentThe tariff does not change, the checkout intent is marked as cancelled/abandoned or equivalent safe status, and the user sees the warning with theThe opportunity to repeat the choice.
2. **Dano.** Stripe reports failed payment, ** when** Portal saves it to an internal normalized billing state andassociates the condition with checkout/plan-change intent, **then** the rate is not increased; if the paid entitlement is no longer confirmed afterAt the end of the paid period, Portal immediately downgrades to selected target/Free.error and operator receives secure diagnostic log without data/secrets. card
3. **Dano.** checkout confirmation pending, ** when** the user updates the tariff selection screen, **then** he seespending state and cannot create a conflicting checkout for the same target plan without explicitly re-acting.

### Border cases

- The user opens the checkout in two tabs or clicks the CTA several times: the system must preventconflicting active checkout intentions or safely mark the previous intention as ZZXPH0Z
- Stripe Checkout Session expired on provider default timeout: Portal must show a retry-friendly message and not change the tariff.
- The user is back on the success URL, but the webhook has not yet arrived: redirect is not the source of truth for the tariff destination.
- Stripe webhook came before the return URL: the UI should read the current billing/assignment state and show the new plan without requiring a recheckout.
- Provider event cannot be associated with local checkout intent: assignment does not change, event remains failed/unmatched for FB-037-style diagnostics/reconciliation.
- Missing `PlanBillingPrices` for Basic/Gold in the current `ProviderMode`: checkout does not start or use hardcoded Stripe price id.
- Stripe module enabled, but `CheckoutEnabled = false`: checkout actions disabled or return friendly disabled message without provider call.
- Test/live mode mismatch between checkout intent, provider event and price mapping: the event should not apply to the assignment of another mode.
- User not authorized: plan selection/checkout actions require login and do not disclose billing state.
- Downgrade can reduce quotas or paid features: the consequences must be visible before the action is confirmed.Fee reduction applies at the end of the current paid period after provider confirmation scheduled change. Ifinternal normalized billing state shows non-payment or absence of active paid entitlement after terminationFor the paid period, downgrade is applied immediately at such a state assessment.

## Requirements * (required)*

### Functional requirements

- **FR-001**: The system MUST show the authorized user the current tariff, normalized billing status and options available to Free/Basic/Gold on the agreed UI screen.
- **FR-002**: System MUST read plan names, limits/quotas, paid/free features and Stripe price mappings from MS SQLBusiness data; Basic/Gold prices and Stripe price ids should not be hardcoded in production code.
- **FR-003: The system MUST block the selection of the current plan as a no-op and show why the action is not available.
- **FR-004**: The system MUST allow paid checkout only if Stripe provider `Enabled = true`, `CheckoutEnabled = true`, requiredsecret reference resolved, `ProviderMode` is defined and for target paid plan is active `PlanBillingPrice`.
- **FR-005**: The system MUST create a local checkout intent or equivalent audit/correlation record before the providerredirect including user id, current plan, target plan, provider key, provider mode, provider checkout session id,status, timestamps and safe failure category.
- **FR-006**: The system MUST create a Stripe Checkout Session for paid subscription with a provider-hosted redirect URL using the Stripe concrete module from FB-029 and `PlanBillingPrices`.
- **FR-007: The system MUST NOT accept or display card number, CVC, raw payment method details or Stripe card form inside the Portal.
- **FR-008: The system MUST use success/cancel return routes only for user messaging and local intent status hints; they cannot assign paid plan themselves.
- **FR-009**: The system MUST update the `UserPlanAssignments` only on the basis of an internal normalized billing state built fromTrusted provider confirmation and local billing records; raw success/cancel URL or raw webhook payload are notBusiness source of the right to paid assignment.
- **FR-010**: The system MUST apply the plan assignment idempotently: reprocessing one provider event orCheckout intent should not create a duplicate active assignment or conflicting history.
- **FR-011**: The system MUST show the user understandable messages for disabled checkout, missing price mapping,cancelled checkout, pending confirmation, failed payment and unexpected provider/configuration errors.
- **FR-012**: The system MUST apply paid plan change policy: upgrade to higher paid rate applies immediatelyafter trusted provider confirmation; downgrade to a lower rate or free plan is scheduled for the end of the currentpaid period after provider confirmation scheduled change; downgrade for non-payment applies immediately whenThe internal normalized billing state indicates that the paid entitlement is no longer confirmed.
- **FR-013**: The system MUST use a common Portal confirmation dialog for downgrade/cancel-like actions that reduce the rate or paid capabilities.
- **FR-014**: The system MUST NOT introduce generic multi-provider payment gateway abstraction; FB-030 uses the concrete Stripe Checkout module and normalized billing records from FB-029.
- **FR-015**: The system MUST NOT delete chats, sessions, usage history, attachments, quota events or historical `UserPlanAssignments` when changing rates.
- **FR-016: The system MUST maintain a secure audit trail checkout flow without raw Stripe payload, card data, authorization headers, secret values, full billing address or excess PII.
- **FR-017**: The system MUST remain compatible with FB-032 and FB-033: usage visibility will continue to read usage/quota.existing quota runtime and lifecycle enforcement will apply billing/payment statuses separately from checkout UI.
- **FR-018**: The system MUST classify upgrade/downgrade/no-op by DB-backed tariff rank using `Plans.SortOrder` for active Free/Basic/GoldPlans; production code should not specify the order of tariffs on hardcoded price amount or Stripe price id.

### Authorization and security

- **AUTH-001**: The tariff selection screen and checkout actions are only available to an authorized user for their own account through the existing ASP.NET Core Identity flow.
- **AUTH-002**: POST/state-changing actions `select plan`, `start checkout`, `confirm downgrade/change request` and retry/cancel local checkout intent must have antiforgery token, server-sidement and owner-scope validation.
- **AUTH-003: The user cannot transfer an arbitrary `UserId`, `PlanBillingPriceId`, provider customer id or price id from the owner-scope and DB-backed mapping form.
- **AUTH-004**: Operations with users/roles do not change; password/auth handling remains the standard ASP.NET Core Identity.
- **AUTH-005**: Stripe webhook endpoint remains an external boundary from FB-029: anonymous/no-antiforgery, but only signature-validatedevents can update the normalized billing state; further plan assignment logic must read the internal billing staterecords, not making a decision on raw webhook payload.
- **AUTH-006**: UI and logs do not disclose Stripe secret key, webhook secret, authorization headers, raw payload, carddetails, full billing address or excess PII; secure provider/session/event identifiers and failure categories are allowed.

### Data and models

- **Substances**: existing `Plans`, `UserPlanAssignments`, `ProviderSettings`, `PlanBillingPrices`, `BillingCustomers`, `BillingSubscriptions`, `BillingPayments`, `BillingProviderEvents`; new or`BillingCheckoutIntent` for local checkout correlation, status and assignment application audit.
- **Changes to ApplicationDbContext/EF Core models**: runtime model/query is required for `BillingCheckoutIntent` or equivalent, plus reading servicesA new assignment/downgrade is created after normalized billing state evaluation. Changes in changesmust conform to the `Database` project facilities; EF migrations are prohibited.
- **Source of business data**: MS SQL via EF Core runtime access in `Portal`; `ChatWebApp` does not receive payment provider integration in FB-030.
- **Business settings/tariffs/limits**: `Plans`, quotas, paid capabilities, Stripe flags/settings and `PlanBillingPrices` remain DB-backed. Checkoutavailability depends on `ProviderSettings` rows `Enabled`, `CheckoutEnabled`, `TestMode` and secret references from FB-029. Upgrade/downgrade/no-opZZZclassification uses `Plans.SortOrder` for active Free/Basic/Gold plans.
- **File configuration**: Stripe server-side secret already covered by FB-029 placeholders `Billing__Stripe__SecretKey`; publishable key notStripe-hosted redirect flow is required. If the implementation requires an external return base URL, sample env shouldGet a safe non-secret placeholder with no real domain/secret. Business settings are not transferred to JSON/YAML/static config.

### Database and Database Project

- **Affected Database Project Objects**: existing `dbo.Plans`, `dbo.UserPlanAssignments`, `dbo.ProviderSettings`, `dbo.PlanBillingPrices`, `dbo.BillingCustomers`, `dbo.BillingSubscriptions`, `dbo.BillingPayments`, `dbo.BillingProviderEvents`; new `dbo.BillingCheckoutIntents` table or equivalent object for checkout ZZXPH9Z
- **Expected schema diff**: add checkout intention table with FK to `AspNetUsers`, current/target `Plans`, optional current/new`UserPlanAssignments`, optional ZZXPH3ZZ/ZZXPH4ZZ, `ProviderKey`, `ProviderMode`, `ProviderCheckoutSessionId`, status, safe failure category/message, created/updated/expires/completed timestamps andindexes for `UserId`, `Status`, `TargetPlanId`, `(ProviderKey, ProviderMode, ProviderCheckoutSessionId)`.
- **Transfer/backfill/cleanup of data**: backfill not required; existing users start without checkout intents. Existing `UserPlanAssignments`, quotatables, chats/sessions/attachments and attachment metadata must remain unchanged except for intentional new plan-assignment rows/deactivationneeded by FB-030.
- **Risks of deleting/changing existing data**: schema sync must not delete or overwrite tariff/quota/Identity/billing foundation data. Any destructive changes must be stopped before manual approval.
- **Remote target database for sync**: the same remote target database that the owner updates through the schema compare/update for the `Database` project; before the sync you need a backup/snapshot or a confirmed rollback plan.
- **Checking plan after schema sync**: checkout intent table, constraints/indexes, `Plans`, historical/currentZ`UserPlanAssignments`, quota tables, chat sessions, chat messages, attachments and FB-029 billing tables, the ability to create test tablescheckout intent for Free->Basic, unique behavior by provider session id and no plaintext secrets in providersettings.

## Observations and errors

- **Logated events**: checkout screen viewed, checkout unavailable, checkout intent created, Stripe checkout session created, checkout return success/cancel received, checkout confirmation pending, checkout confirmed, plan assignment applied, duplicate confirmation ignored, payment failed, non-payment downgrade applied, checkout intent expired/superseded, missing price mapping, Stripe checkout configuration invalid.
- **User errors**: show short friendly messages via notification stack or agreed page-level state:"Checkout is temporarily unavailable", "Payment is still being confirmed", "Payment was canceled", "Payment failed".Please try again or contact support. Stripe internals, event ids and stack traces in UI do not show.
- **Developer/operational errors**: missing price mapping, disabled flag, missing secret reference, provider mode mismatch, checkoutsession creation failure, unmatched provider event, duplicate active checkout intent, DB concurrency conflictassignment application failure logged via Serilog with correlation ids and safe failure category without secrets/raw payload/carddata.

## Success criteria * (required)*

### Measurable results

- **SC-001**: 100% Free/Basic/Gold plan cards on the tariff selection screen are built from DB-backed plan/quota/price data; production code does not contain hardcoded Stripe price ids or paid plan prices.
- **SC-002**: In 100% Free->paid checkout scenarios, `UserPlanAssignments` does not change to trusted provider confirmation.
- **SC-003**: In 100% of tests, duplicate provider confirmation for one checkout intent does not create a duplicate active assignment plan.
- **SC-004**: The user sees a message understood by pending/cancelled/failed/unavailable no later than the first render after return or failed action.
- **SC-005**: When `CheckoutEnabled` is disabled or missing price mapping checkout does not start in 100% verified scenarios.
- **SC-006**: UI regression covers main screen, disabled/current plan states, checkout action, pending/failed/cancelled messages,non-payment downgrade message and downgrade confirmation without direct `playwright.Chromium.LaunchAsync(...)` in feature-specific testscontain `FB030` to enable `--filter FB030` to run these scenarios.
- **SC-007**: logs/audit records for checkout flow do not include Stripe secrets, raw payload, card details, authorization headers and full billing address.
- **SC-008**: Schema verification confirms checkout correlation/audit storage and no destructive changes for existing plans, assignments, quota, Identity and FB-029 billing data.

## Verification plan

- **Minimum local inspection**: perform `dotnet build Portal.sln`; separately fix if `Database.sqlproj` requires inaccessible SSDT/MSBuild tooling.
- **Backend checks**: add focused tests to `Portal.Tests` for checkout availability, Stripe flag/config gating, plan pricemapping lookup, plan rank via `Plans.SortOrder`, local checkout intent lifecycle, no assignment on success/cancel redirect, assignmentonly after trusted normalized billing state, immediate downgrade on internal non-payment/no paid entitlement stateidempotent duplicate event handling, missing mapping/disabled checkout/user ownership and provider mode mismatch.
- **UI checks**: add/update Playwright UI tests to `Portal.UiTests` for the agreed tariff selection screen: current plan,Free/Basic/Gold cards, disabled/current plan state, checkout unavailable message, pending state after return, failed/cancelled/non-payment downgradestate, downgrade confirmation dialog, retry-safe action state, no overlapping text on desktop/mobile. Tests must use `Portal.UiTests/UiBrowserLauncher.cs`,and class/test names must contain `FB030`.
- **Launching UI tests**: check the `GET http://localhost:64921/Chats`; if the Portal is not running, raise the `docker compose -f Util/docker-compose.yml up --build -d` stack, wait for the `/Chats`, run the `dotnet test Portal.UiTests/Portal.UiTests.csproj --settings Portal.UiTests/portal-ui.local.runsettings --filter <FB030 filter>`, then stop the compose stack if it was raised only for the test.
- **Testing `.env.example`**: If implementation does not add new integration variables beyond FB-029, confirm "Do not"applies". If you add a return/base URL placeholder, update the ZZXPH0ZZ/ZZXPH1ZZ secure non-secret placeholder and check.Lack of real secrets.
- **Database checks**: check Database project/schema compare diff for checkout intent object, indexes/constraints, no EF migrations,no destructive changes, post-sync insert/read test for checkout intent and preservation of existing plans/assignments/quota/chat/session/attachment/billing foundation data.
- **Feature Backlog closeout**: After successful checks, update `docs/Feature-Backlog.md` item `FB-030` to `[x]` and enable itchange to final commit; if item remains `[ ]`, specify blocker and do not call feature completed.

## Assumptions

- FB-029 already provides Stripe concrete module, billing foundation tables, webhook endpoint/processing, `PlanBillingPrices`, `ProviderSettings` flags and normalized billing status reader.
- Free plan does not require Stripe Checkout Session and does not have Stripe price mapping.
- Basic and Gold are subscription plans; checkout uses Stripe-hosted page from [docs/StripeDoc.md#stripe-hosted-page] (../../docs/StripeDoc.md#stripe-hosted-page).
- Success/cancel redirect improves UX but internal normalized billing state remains source of truth. Stripe webhook may update that state, but assignment/downgrade decisions read Portal billing records, not raw webhook payload.
- FB-030 may add checkout correlation storage and minimal immediate downgrade on non-payment/no paid entitlement; it doesnot implement invoices/receipts, tax collection UI, provider-hosted customer portal or broader FB-033 grace/lifecycle enforcement.
- Usage numbers and quota enforcement remain owned by FB-004/FB-032/FB-033; FB-030 only changes plan assignment after confirmed internal billing state or internal non-payment/no-paid-entitlement state.
