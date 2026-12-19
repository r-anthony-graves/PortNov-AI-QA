# Feature specification: Subscription debug messages cleanup

**Feature Branch**: `FIX-014-subscription-debug-messages`  
**Created.**: 2026-05-22  
**Status**: Draft  
**Input description**: “On the Subscription page, delete Checkout required in headings in the fare cards. Card.The current tariff should have a green border. In the fare cards under the buttons should not be messages. CommunicationsAnother billing change is pending, Plan is not connected to Stripe, Checkout is currently unavailableDebug Panel only. You need to add to Debug information about messages received from Stripe regarding your current account.(webhooks)."

## Purpose and boundaries

- **Purpose of the user script**: clear the `Subscription` user page of internal billing/debug messages, visuallyallocate the current tariff with the green border and transfer the technical reasons for the unavailability of the checkout to the Runtime Debug Panel, whereThe owner/developer will be able to diagnose Stripe checkout/webhook with the current account status.
- **Outside the region**: tariff/price/limit changes, new Stripe checkout flow, customer portal from `FB-031`replay/recovery Stripe events from `FB-037`, storage of raw Stripe payload, new admin/debug page, modification of spec/plan FB-038.
- **User roles affected**: Authorized Portal user on `Subscription`; owner/developer with access to Runtime Debug Panel on `ServiceDebugPanel__LoginPattern`.
- **BRD compliance**: `docs/Product.Name-BRD.md`, 4.3/5.8 sections on subscriptions and self-service billing, 5.9/7 sections on observability and diagnostics; Stripe-specific details remain in `docs/StripeDoc.md`.
- **backlog correspondence**: `docs/Feature-Backlog.md`, associated with `FB-030`, `FB-029` and uses a ready-made mechanism `FB-038`; does not close `FB-031`.
- **Backlog closeout**: Not applicable to bugfix.
- **Bug Backlog Compliance**: `docs/Bug-Backlog.md`, item `FIX-014`, status open to pre/post UI evidence, backend/build checks and final commit.
- **Git workflow**: dedicated branch `FIX-014-subscription-debug-messages` is created prior to changing Bug Backlog/spec/tests/production- code; final commit is mandatory in this branch with `fix(FIX-014): subscription-debug-messages` message.
- **MVP/US market/out-of-scope check**: the fix is included in the MVP because the self-service subscription UI should be understandable to the MVP.U.S. user and Stripe diagnostics must be accessed securely without disclosing technical messages inCustomer-facing UI.

## Clarifications

### Session 2026-05-22

- Q: What exactly to do with the text `Current plan` in the tariff card? -> A: Remove only individual messages under buttons;`Current plan` may remain as a disabled action/button label. Header badge of the current tariff after follow-up is called `Active`.
- Follow-up: header badge of the current tariff should be called `Active`; change labels `Upgrade`, `Downgrade at period end` and `Move to free at period end` should not appear in the headers of the cards.

## Current defect

- **Observable behavior**: fare cards on `Subscription` show technical header label `Checkout required`, under disabled/activeThe buttons display messages like `Current plan`, as well as possible `Another billing change is pending`, `Plan is not connected to Stripe` and `Checkout is currently unavailable` in the user UI.
- **Expected behaviour**: header cards do not show `Checkout required`, `Upgrade`, `Downgrade at period end` or `Move to free at period end`; current rate is noticeablegreen border and header badge `Active`; no separate help/status messages under action buttons; `Current plan` canremain only as a disabled action/button label; technical reasons for checkout unavailability are only available in RuntimeDebug Panel for authorized login/email.
- **Reproducibility**: Always for current plan states, pending billing intention, paid plan without Stripe price mapping or disabled/unprepared checkout.
- **Influence on the user/business**: User sees internal diagnostic reasons instead of pure subscriptioncatalog, which reduces trust in billing flow and mixes customer-facing UI with technical operational information.
- **Probable area of failure**: `Portal/Views/BillingPlans/Index.cshtml`, `Portal/Services/Billing/BillingPlanCatalogService.cs`, Stripe webhook processing path, integration with `Portal.Services.Diagnostics`.
- **Pre-fix UI evidence**: add `Portal.UiTests/FIX-014-subscription-debug-messages.cs`, filter `FullyQualifiedName~FIX_014_subscription_debug_messages`; expected pre-fix fail - `Checkout required` is visible in the header plan card,under the button is `.help-block` / text `Current plan` or technically disabled reason, the current card does not have a green border, StripeWebhook processing does not add a per-account Runtime Debug Panel message.

## UI, navigation and coordination

- **Pages affected**: existing `/Billing/Plans`, displayed as `Subscription`; existing Runtime Debug Panel in footer.
- **Shapes affected**: Existing action plan POST forms remain on tariff cards; confirmation dialog for plan changes is saved.
- **Affected tables/lists**: plan card grid on `Subscription`; list of Runtime Debug Panel messages.
- **Changes to sidebar/topbar/breadcrumbs/profile/search**: Nope.
- **UI alternatives that require harmonization**: No; the project owner has explicitly indicated that technical messages should only be displayed in the Debug Panel, and the current tariff should be allocated a green border within existing cards.
- **Selected and agreed decision**: Do not add new panels, tabs, modals or notifications; clear existing plan cards and use the existing footer Runtime Debug Panel for sanitized diagnostic messages.
- **UILib reference examples**: `UILib/ecommerce_payments.html` for payment/card density, `UILib/buttons.html` for action button states, `UILib/widgets.html` for compactDiagnostic widgets; `UILib/notifications.html` is tested as an unused option because these messages should only be in DebugPanel, not notification stack.
- **Component style**: keep existing INSPINIA/Bootstrap `ibox`, `row`, `col-*`, Font Awesome icons and shared layout; current card border must be green and not break equal-height layout.
- **Portal UI Conventions: confirmation dialog for plan-changing POST remains on `docs/Portal-UI-Conventions.md`; notifications are not used for internal debug messages; tabs are not applicable.

## User scenarios and verification

### User history 1 - Clean fare cards (Priority: P1)

The user opens `Subscription` and sees tariff cards without technical header/status messages, while the current tariff is visually highlighted by the green border.

**Why is this a priority?**: This is a direct customer-facing defect on the main tariff selection page.

**Independent verification**: UI test opens `Subscription`, checks the absence of `Checkout required` text in the header, the absence of messages under action buttons and the presence of a green border on the current plan card.

**Acceptance scenarios**:

1. **Dano.** user with the current `Free` tariff, ** when** the `Subscription` page is opened, **then** the `Free` card has a green border and remains readable on desktop/mobile.
2. **Dano.** A paid plan that requires a checkout, **when** the card is drawn, **then** the header card does not contain label/text `Checkout required`.
3. **Dano.** Any tariff card with an enabled or disabled action button, **when** the card is drawn, **then**underno separate status/help messages; `Current plan` is allowed only as the label of the most disabled action/button, and header badgeThe current rate is displayed as `Active`.

---

### User history 2 - Internal billing reasons only in Debug Panel (Priority: P1)

The owner/developer with access to the Runtime Debug Panel sees the technical reason for the inaccessibility of checkout, and the average user on `Subscription` does not see the internal reason text.

**Why is this a priority?**: The causes of `pending`, `missing Stripe mapping` and `checkout unavailable` are necessary for diagnosis, but should not be included in the customer-facing copy.

**Independent verification**: backend/UI tests create pending intent, missing Stripe price mapping and disabledcheckout state; `Subscription` does not show these phrases, and Debug Panel for authorized login receives sanitized messages.

**Acceptance scenarios**:

1. **Dano.** The account has pending billing change, ** when** the user opens `Subscription`, **then** text `Another billing change is pending`The Runtime Debug Panel contains a sanitized diagnostic message about this condition.
2. **Dano.** paid plan without Stripe price mapping, **when** the card is drawn, **then** the text of `Plan is not connected to Stripe` is not available onRuntime Debug Panel contains sanitized diagnostic message with plan code/name without secrets.
3. **Dano.** checkout disabled or unavailable due to secure provider configuration reason, ** when** useropens `Subscription`, **then** the text of `Checkout is currently unavailable` is not in plan cards and page-level customer UI, and Runtime Debug PanelIt contains a sanitized diagnostic message.

---

### User History 3 - Stripe webhook diagnostics of your current account (Priority: P2)

The owner/developer opens the Runtime Debug Panel and sees sanitized messages about Stripe webhook events that relate to the current account.

**Why is this a priority?**: After checkout problems are often associated with async webhook lifecycle, and Debug Panel should show a per-account trail without raw Stripe payload and without a separate admin.

**Independent verification**: backend test/near-UI diagnostic processes Stripe webhook for account-linked customer/subscription, then checks that debug sink has received a message for login/email of that account.

**Acceptance scenarios**:

1. **Dano.** Stripe webhook event is associated with the current account via existing billing customer/subscription/user mapping, **when** eventRuntime Debug Panel of this login/email receives message from event type, safe provider eventreference, provider mode, processing status and safe outcome.
2. **Dano.** Stripe webhook event cannot be matched to Portal account, **when** event is received, **then** eventremains in the existing provider event/Serilog diagnostics, but is not shown to an arbitrary user in the Debug Panel.
3. **Dano.** Runtime Debug Panel is already open to the authorized user, ** when Stripe arrives for their accountThe new debug message appears live without reload via the existing debug stream.

### Border cases

- The current action plan may remain disabled, but separate text under the button does not render.
- If the Debug Panel is turned off for login/email over `ServiceDebugPanel__LoginPattern`, technical messages do not appear in the customer UI and do not create a fallback available to the user.
- Stripe webhook messages should not contain raw payload, signature header, secret references, card data, client email in excess of an already authenticated account context or other redundant PII.
- Duplicate, unsupported, failed and processed Stripe events should give different safe statuses in the Debug Panel if the event is matched to an account.
- Existing `BillingProviderEvents` audit/idempotency is saved; Debug Panel does not become historical source of truth and is cleared when the process is restarted.

## Requirements

### Functional requirements

- **FR-001**: Plan card header on `Subscription` MUST NOT display `Checkout required`.
- **FR-002**: The current fare card must have a visible green border compatible with the existing equal-height card layout.
- **FR-003**: Plan cards MUST NOT render individual messages under action buttons; `Current plan` is allowed only as labelThe most disabled action/button, header badge of the current tariff MUST be displayed as `Active` and not as `Current`.
- **FR-003a**: Plan card headers MUST NOT display change labels `Upgrade`, `Downgrade at period end` or `Move to free at period end`.
- **FR-004**: The text of `Another billing change is pending` MUST NOT appear on the `Subscription` page outside the Runtime Debug Panel.
- **FR-005**: The text of `Plan is not connected to Stripe` MUST NOT appear on the `Subscription` page outside the Runtime Debug Panel.
- **FR-006**: `Checkout is currently unavailable` text MUST NOT be displayed in plan cards/page-level customer UI outside the Runtime Debug Panel.
- **FR-007**: For pending billing change, missing Stripe price mapping and unavailable checkout states, the system MUSTadd sanitized Runtime Debug Panel messages for the current login/email if the Debug Panel is available to that user.
- **FR-008**: Existing enabled/disabled action behavior, antiforgery forms and confirmation dialog for plan changes MUST persist.
- **FR-009**: Stripe webhook processing MUST add sanitized Runtime Debug Panel message to account login/email,When the webhook event can be compared to the current Portal account through existing billing data.
- **FR-010**: Stripe webhook debug message MUST include only safe fields: event type, safe provider event reference,provider mode, processing status/result, failure category if available and related billing object references in secure form.
- **FR-011**: Stripe webhook debug message MUST NOT include raw payload, webhook signature, secrets, full payment method/card data or unrelated PII.
- **FR-012**: Unmapped Stripe webhook events MUST NOT be sent to the Debug Panel of an arbitrary user; they remain in the existing Serilog/provider event diagnostics.
- **FR-013**: New Debug Panel messages MUST use the existing runtime-only `Portal.Services.Diagnostics` mechanism and live updates without creating a new UI framework, separate page or persistent debug storage.

### Authorization and security

- **AUTH-001**: `/Billing/Plans` remains available only to authorized users.
- **AUTH-002**: Existing checkout/change POST actions retain antiforgery validation and server-side validation.
- **AUTH-003**: Runtime Debug Panel messages are available only to an authenticated Identity user whose login/email corresponds to `ServiceDebugPanel__LoginPattern`.
- **AUTH-004**: Stripe webhook endpoint remains protected by existing signature validation/provider settings; debug output does not weaken webhook security.

### Data and models

- **Substances**: existing `Plan`, `PlanBillingPrice`, billing checkout intent/account state view models; existing `BillingProviderEvent`, billing customer/subscription/user mapping; runtime-only `ServiceDebugMessage`.
- **Changes to ApplicationDbContext/EF Core models**: Not expected.
- **Source of business data**: MS SQL via EF Core for billing state/provider events; Runtime Debug Panel messages remain in-memory.
- **Business settings/tariffs/limits**: No new business settings.
- **File configuration**: No new env/config variables; existing `ServiceDebugPanel__LoginPattern` is used.

### Database and Database Project

- **Affected Database Project Objects**: Not expected.
- **Expected schema diff**: Nope.
- **Transfer/backfill/cleanup of data**: Nope.
- **Risks of deleting/changing existing data**: Nope.
- **Remote target database for sync**: It does not apply if schema changes do not appear on the plan phase.
- **Checking plan after schema sync**: Not applicable; if implementation finds a need for schema change, the plan must return to Database-project workflow and schema compare/sync.

## Observations and errors

- **Logated events**: existing billing/Stripe Serilog events are saved; new debug messages do not replace structured logs and should not create noise in Serilog.
- **Runtime service debug panel**: using existing footer Runtime Debug Panel from `FB-038`; messages sourceexamples: `Subscription`, `Stripe Webhook`; severity info/warning/error selected by state; messages sanitized, login-scoped, boundedin-memory, live via existing SignalR debug stream, without Database persistence.
- **User errors**: User UI does not show internal reasons; action buttons remain intelligible and disabled/enabled by existing rules.
- **Developer/operational errors**: Debug Panel shows safe reason/status for the current account; unmapped/invalid Stripe events remain in the existing logs/provider event diagnostics without leaking to another account.

## Criteria for success

### Measurable results

- **SC-001**: In 100% of the verified card states, the `Subscription` page does not contain `Checkout required`, `Another billing change is pending`, `Plan is not connected to Stripe` or `Checkout is currently unavailable` outside the Runtime Debug Panel.
- **SC-002**: Current plan card has a green border on desktop and mobile viewport without horizontal overflow and without violating equal-height card layout.
- **SC-003**: In 100% of the tested plan cards under the action button there is no separate help/status text.
- **SC-004**: For three internal checkout states, the Debug Panel authorized by login/email receives a sanitized diagnostic message without raw secrets/Stripe payload.
- **SC-005**: For account-linked Stripe webhook event, the current account Debug Panel receives a live diagnostic message.2 seconds in a local environment or backend notifier path is covered with a documented UI residual risk test.

## Verification plan

- **Minimum local inspection**: `dotnet build Portal/Portal.csproj`.
- **Backend checks**: add/update `Portal.Tests` coverage for ZZXPH1ZZ/view model states without exposed disabled reasons,Debug Panel sink calls for pending/missing-price/checkout-unavailable states, Stripe webhook per-account debug message mapping and no raw secret/payloadassertions; run relevant filter `FB030|FIX014|StripeWebhook|BillingLoggingSafety`.
- **UI checks**: add `Portal.UiTests/FIX-014-subscription-debug-messages.cs`; check `Subscription` desktop/mobile, current green border, no header `Checkout required`,No messages under buttons and no forbidden technical texts outside debug panel`UiBrowserLauncher`.
- **Pre-fix UI Verification for Bugfix**: before changing the production code run `dotnet test Portal.UiTests/Portal.UiTests.csproj --settings Portal.UiTests/portal-ui.local.runsettings --filter FullyQualifiedName~FIX_014_subscription_debug_messages`; expected fail/diagnostic result fix in future `quickstart.md`.
- **Post-fix UI Verification for Bugfix**: Repeat the same or extended filter after correction; expect pass and diagnostics fix in `quickstart.md`.
- **Git branch/commit for bugfix**: check branch `FIX-014-subscription-debug-messages`; after successful checks, create commit `fix(FIX-014): subscription-debug-messages` only with the files of this bugfix.
- **Launching UI tests**: check the `GET http://localhost:64921/Chats`; if the Portal is not running, raise the `docker compose -f Util/docker-compose.yml up --build -d`, wait for the `/Chats`, run the UI test command, then stop the compose stack if it was raised only for the test.
- **Testing `.env.example`**: No new variables, existing `ServiceDebugPanel__LoginPattern` is used.
- **Database checks**: confirm no changes to `Database` and `ApplicationDbContext`; if the plan phase requires schema change, add the Database-project diff and sync plan before implementation.
- **Feature Backlog Closeout**: Not applicable to bugfix.

## Assumptions

- Existing `Subscription` page route remains `/Billing/Plans`.
- `Current plan` can remain the text of the disabled action button, but should not be duplicated by a separate message under the button; the current tariff header badge is called `Active`.
- Debug Panel access and storage behavior are taken from the implemented `FB-038`; this task only adds new sources/messages and clears customer-facing Subscription UI.
- Stripe webhook refers to a current account if it can be safely matched to existing billing customer/subscription/user data.
