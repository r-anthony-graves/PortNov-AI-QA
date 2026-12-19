# Subscription card downgrade UI labels and actions

**Feature Branch**: `FIX-022-subscription-card-downgrade-ui`  
**Created.**: 2026-05-24  
**Status**: Completed 2026-05-24  
**Input description**: The logic of switching from Gold to Basic in terms of Stripe integration is now workingRight. You only need to change what is displayed to the client on the Subscription page. After choosing a Basic plan, you need to:note the plan Basic as Active immediately; on the plan Gold in the same label as Active but warning style write Cancelson... and remove this signature from under the button; make the same implementation when you change your plan to Free/unsubscribe;Remove labels and buttons – no button is needed on the Free plan, only Subscribe or Cancel is required on paid plansSubscription ensures that the height of the cards remains equal.

## Purpose and boundaries

- **Purpose of the user script**: The `Subscription` page must show the selected target plan as being user active.immediately after the scheduled period-end downgrade/cancel and the outgoing paid plan must have a warning label `Cancels on <Date>` in the header label.style.
- **Outside the region**: Stripe API flow, webhook processing, billing DB schema, prices/limits, recovery UI, customer portal.
- **User roles affected**: Authorized Portal user on `Subscription`; owner/developer with Runtime Debug Panel.
- **BRD compliance**: `docs/Product.Name-BRD.md`, self-service subscription MVP; Stripe details remain on `docs/StripeDoc.md`.
- **backlog correspondence**: `docs/Feature-Backlog.md`, `FB-030` and `FB-029`; visual account management part overlaps with future `FB-031`.
- **Backlog closeout**: Not applicable to bugfix.
- **Bug Backlog Compliance**: `docs/Bug-Backlog.md`, item `FIX-022`, open to pre/post UI trace, backend tests, build/no-schema/security checks and final commit.
- **Git workflow**: dedicated branch `FIX-022-subscription-card-downgrade-ui` is created prior to changing Bug Backlog/spec/tests/production- code; final commit is mandatory with `fix(FIX-022): subscription-card-downgrade-ui` message.
- **MVP/US market/out-of-scope check**: understandable subscription state is included in the MVP self-service billing; change only the presentation/view model, without complicating the billing provider integration.

## Current defect

- **Observable behavior**: after scheduled downgrade/cancel UI still treats current source paid plan as the only active card and renders `Cancels on <Date>` under the disabled/current button; Free card may show a button; paid cards use old action labels like `Select plan`/`Current plan`.
- **Expected behaviour**: after Gold -> Basic scheduled downgrade Basic card is marked `Active` immediately; Gold header shows warning label `Cancels on <Date>` and no under-button cancellation text. After paid -> Free/cancel, Free is marked `Active`, outgoing paid card shows warning label `Cancels on <Date>`. Free has no action button. Paid cards only show `Subscribe` or `Cancel Subscription`.
- **Reproducibility**: deterministic from seeded scheduled downgrade/cancellation states in `Portal.UiTests`.
- **Influence on the user/business**: users cannot clearly understand which plan they selected and which subscription is ending; old button labels read like implementation state instead of subscription actions.
- **Probable area of failure**: `Portal/Services/Billing/BillingPlanCatalogService.cs`, `Portal/Models/Billing/BillingPlanViewModels.cs`, `Portal/Views/BillingPlans/Index.cshtml`, `Portal.UiTests`.
- **Pre-fix UI evidence**: add `Portal.UiTests/FIX-022-subscription-card-downgrade-ui.cs`, filter `FullyQualifiedName~FIX_022_subscription_card_downgrade_ui`; seed Gold -> Basic and Basic -> Free scheduled states and assert expected labels/actions fail before production change.

## UI, navigation and coordination

- **Pages affected**: existing `/Billing/Plans` (`Subscription`).
- **Shapes affected**: existing POST `Billing/Plans/Start` for paid plan subscribe/cancel actions.
- **Affected tables/lists**: plan card grid.
- **Changes to sidebar/topbar/breadcrumbs/profile/search**: Nope.
- **UI alternatives that require harmonization**: No; the owner explicitly set labels, button copy and placement.
- **Selected and agreed decision**: active target plan gets primary `Active` header label; outgoing paid plan gets warning `Cancels on <Date>` header label; under-button cancellation text is removed; Free card renders no action button; paid card actions are only `Subscribe` or `Cancel Subscription`.
- **UILib reference examples**: `UILib/ecommerce_payments.html` for billing card density, `UILib/buttons.html` for Bootstrap button styles/action states, `UILib/badges_labels.html` for `label label-warning`, `UILib/notifications.html` for modified notification behavior.
- **Component style**: save existing INSPINIA/Bootstrap `ibox`, `label`, `btn`, Font Awesome icons, shared layout and current responsive card grid.
- **Portal UI Conventions**: existing confirmation dialog remains for state-changing POST actions; notifications remain shared stack; no native browser confirm/alert.

## User scenarios and verification

### User history 1 - Scheduled downgrade reads as selected target (Priority: P1)

The user who selects the lower plan at the end of the period sees the chosen lower plan as `Active` and the outgoing paid plan as the ending state.

**Why is this a priority?**: Stripe state is correct, but page state misleads the user.

**Independent verification**: seeded UI/backend state for Gold -> Basic asserts Basic `Active`, Gold warning `Cancels on <Date>`, no under-button cancel label.

**Acceptance scenarios**:

1. **Dano.** active Gold assignment with scheduled Gold -> Basic downgrade, ** when** the user opens `/Billing/Plans`,Basic card shows `Active`, Gold card header shows warning `Cancels on <Date>`, and Gold card has no under-buttoncancellation text.
2. **Dano.** active Basic assignment with scheduled Basic -> Free cancellation, ** When the user opens `/Billing/Plans`,Free card shows `Active`, Basic card header shows warning `Cancels on <Date>`, and Basic card has no under-buttoncancellation text.

### User history 2 - Plan actions use subscription verbs (Priority: P1)

The user sees only understandable subscription actions: paid plans offer `Subscribe` or `Cancel Subscription`; Free has no button.

**Why is this a priority?**: copy must describe customer action, not internal selection/current state.

**Independent verification**: UI/backend checks action labels for Free/current paid/other paid cards and equal card heights.

**Acceptance scenarios**:

1. **Dano.** no active paid subscription or Free active state, ** when the user opens `Subscription`, **then ** Free has no action button and paid plans use `Subscribe`.
2. **Dano.** current paid plan, ** when** the user opens `Subscription`, **then** current paid card action is `Cancel Subscription`; other paid card action is `Subscribe`.
3. **Dano.** any supported card state, when** grid renders, then** card heights remain equal on desktop.

### Border cases

- Stripe provider integration and intent statuses must not change.
- Scheduled target active display must not apply entitlements early; this is presentation only.
- Free card must not submit hidden/no-op forms.
- Missing price mapping still disables paid subscription safely.
- Logs and Debug Panel must not include Stripe secrets, raw payloads, card data or excessive PII.

## Requirements

### Functional requirements

- **FR-001**: Scheduled paid downgrade/cancellation target plan MUST be marked `Active` on `Subscription` immediately for presentation.
- **FR-002**: Outgoing paid plan MUST show `Cancels on <Date>` as a header `label label-warning` style marker.
- **FR-003**: Under-button scheduled cancellation text MUST NOT render.
- **FR-004**: Free card MUST NOT render an action button/form.
- **FR-005**: Paid plan action labels MUST be limited to `Subscribe` and `Cancel Subscription`.
- **FR-006**: Card heights MUST remain equal in the plan grid.

### Authorization and security

- **AUTH-001**: `/Billing/Plans` remains authenticated-only.
- **AUTH-002**: `Billing/Plans/Start` remains POST + antiforgery with server-side target plan validation.
- **AUTH-003**: Stripe webhook signature validation and event idempotency are unchanged.

### Data and models

- **Substances**: existing `BillingCheckoutIntent`, `BillingSubscription`, `UserPlanAssignment`, `Plan`, `PlanBillingPrice`.
- **Changes to ApplicationDbContext/EF Core models**: Nope.
- **Source of business data**: MS SQL via EF Core existing billing tables.
- **Business settings/tariffs/limits**: existing DB-backed provider settings and plan prices.
- **File configuration**: There are no new env/config variables.

### Database and Database Project

- **Affected Database Project Objects**: Nope.
- **Expected schema diff**: Nope.
- **Transfer/backfill/cleanup of data**: No need.
- **Risks of deleting/changing existing data**: Nope.
- **Remote target database for sync**: Not applicable.
- **Checking plan after schema sync**: Not applicable.

## Observations and errors

- **Logated events**: reuse existing billing page view logs; no new provider logging required.
- **Runtime service debug panel**: existing footer Debug Panel unchanged; no new messages required.
- **User errors**: existing TempData notification stack remains.
- **Developer/operational errors**: unresolved provider/config issues remain in existing sanitized diagnostics.

## Criteria for success

- **SC-001**: UI regression proves Gold -> Basic shows Basic `Active` and Gold warning `Cancels on <Date>`.
- **SC-002**: UI regression proves Basic -> Free shows Free `Active`, outgoing Basic warning `Cancels on <Date>`, and Free has no action button.
- **SC-003**: Backend regression proves view model presentation state without changing Stripe/provider statuses.
- **SC-004**: `Portal.Tests` billing regression, `dotnet build Portal/Portal.csproj`, and FIX-022 UI test pass.

## Verification plan

- **Minimum local inspection**: `dotnet build Portal/Portal.csproj --no-restore`.
- **Backend checks**: add/update billing tests under `Portal.Tests/Billing`; run `dotnet test Portal.Tests/Portal.Tests.csproj --filter "FIX022"|FIX021|FB030" --no-restore`.
- **UI checks**: add `Portal.UiTests/FIX-022-subscription-card-downgrade-ui.cs`; use `UiBrowserLauncher`; verify labels/actions and desktop equal heights.
- **Pre-fix UI Verification for Bugfix**: run FIX-022 UI filter before production-code fix and record fail/diagnostics in `quickstart.md`.
- **Post-fix UI Verification for Bugfix**: rerun same filter after fix and record pass/diagnostics.
- **Git branch/commit for bugfix**: branch `FIX-022-subscription-card-downgrade-ui`; commit `fix(FIX-022): subscription-card-downgrade-ui`.
- **Launching UI tests**: check `GET http://localhost:64921/Chats`; if needed run `docker compose -f Util/docker-compose.yml up --build -d`, then `dotnet test Portal.UiTests/Portal.UiTests.csproj --settings Portal.UiTests/portal-ui.local.runsettings --filter FullyQualifiedName~FIX_022_subscription_card_downgrade_ui`.
- **Testing `.env.example`**: Not applicable.
- **Database checks**: confirm no changes under `Database/` or `Portal/Data/ApplicationDbContext.cs`.
- **Feature Backlog Closeout**: Not applicable.

## Assumptions

- Scheduled target `Active` on cards is presentation only and does not grant target-plan entitlements before billing period end.
- Existing Stripe provider state and webhook processing are correct and must remain unchanged.
- Owner wants concise customer-facing labels even when implementation still uses `BillingCheckoutIntent` and `UserPlanAssignment` internally.
