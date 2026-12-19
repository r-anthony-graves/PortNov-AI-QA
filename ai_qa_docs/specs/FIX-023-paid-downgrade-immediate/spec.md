# Fix specification: Paid downgrade applies immediately

**Feature Branch**: `FIX-023-paid-downgrade-immediate`
**Created.**: 2026-05-24
**Status**: Completed 2026-05-24
**Input description**: “The logic of switching between subscriptions is now at odds with how Stripe does it. Free -Paid and paid upgrades do not need to be changed. Downgrade Gold -> Basic tariff should be executed immediately because Stripe immediatelychanging subscriptions. Scheduled `Cancels on ...` is only valid for paid -> Free/cancel subscription. We need to secure the Gold chain.Basic -> Free: Stripe immediately applies Basic, and then the cancellation of Basic is planned at the end of the payment cycle.

## Purpose and boundaries

- **Purpose of the user script**: Portal billing lifecycle to Stripe semantics: paid-to-paid downgrade applies after provider confirmation immediately, and paid-to-free remains cancellation at period end.
- **Outside the region**: Free -> paid checkout, paid upgrade flow, pricing, Stripe customer portal, invoice/receipt UI, DB schema.
- **User roles affected**: Authorized Portal user on the `Subscription` page; developer/operator through the Runtime Debug Panel
- **BRD compliance**: `docs/Product.Name-BRD.md`, subscription billing MVP.
- **backlog correspondence**: `docs/Feature-Backlog.md`, `FB-030` and `FB-029`; lifecycle behavior associated with future `FB-033`.
- **Backlog closeout**: Not applicable to bugfix.
- **Bug Backlog Compliance**: `docs/Bug-Backlog.md`, item `FIX-023`, closed after pre/post UI trace, backend tests, build/no-schema/security checks and final commit.
- **Git workflow**: dedicated branch `FIX-023-paid-downgrade-immediate` created prior to changing the tests/production- code; final commit `fix(FIX-023): paid-downgrade-immediate`.
- **MVP/US market/out-of-scope check**: The correct change of subscription is included in the MVP self-service billing.

## Current defect

- **Observable behavior**: Gold -> Basic is created as a scheduled downgrade, UI shows outgoing Gold `Cancels on ...`, and pending scheduled change blocks further Basic -> Free chain.
- **Expected behaviour**: Gold -> Basic is sent to Stripe as paid subscription change and after provider confirmationThe scheduled `Cancels on ...` is used only for paid -> Free. After confirmed Gold -> BasicThe user can press `Cancel Subscription` to schedule Basic -> Free at the end of the period.
- **Reproducibility**: deterministic through seeded checkout/subscription states and mocked Stripe subscription change service.
- **Influence on the user/business**: The user sees an incorrect subscription status and cannot execute the expected subscription management chain.
- **Probable area of failure**: `Portal/Services/Billing/BillingCheckoutIntentService.cs`, `Portal/Services/Billing/StripeSubscriptionChangeService.cs`, webhook application path, `BillingPlanCatalogService` blocking/display logic, `Portal.UiTests`.
- **Pre-fix UI evidence**: add `Portal.UiTests/FIX-023-paid-downgrade-immediate.cs`, which seed-it Gold, runs Gold -> Basic through UI with mocked/localprovider-equivalent state where possible or nearest diagnostic trace and asserts Basic becomes active without Gold`Cancels on ...`; before correction, trace must show scheduled/pending behavior.

## UI, navigation and coordination

- **Pages affected**: existing `/Billing/Plans` (`Subscription`).
- **Shapes affected**: existing POST `Billing/Plans/Start`.
- **Affected tables/lists**: plan card grid.
- **Changes to sidebar/topbar/breadcrumbs/profile/search**: Nope.
- **UI alternatives that require harmonization**: Lifecycle state behind existing Subscription UI from FIX-022.
- **Selected and agreed decision**: paid-to-paid downgrade uses the same immediate/provider-confirmed behavior class as paid upgrade; paid-to-Free remains scheduled cancellation and continues to show warning `Cancels on <Date>`.
- **UILib reference examples**: `UILib/ecommerce_payments.html`, `UILib/buttons.html`, `UILib/badges_labels.html` remain the references inherited from FIX-022; new UI pattern is not introduced.
- **Component style**: existing INSPINIA/Bootstrap `ibox`, `label`, `btn`, Font Awesome.
- **Portal UI Conventions**: existing confirmation dialog and notification flow remain; no native browser confirm/alert.

## User scenarios and verification

### User History 1 - Gold to Basic applies immediately (Priority: P1)

The user with Gold selects Basic and after Stripe/provider confirmation sees Basic as the current active paid plan, without scheduled cancellation label on Gold.

**Why is this a priority?**: This is the main mismatch with Stripe semantics.

**Independent verification**: backend test creates Gold -> Basic paid downgrade and mocked Stripe result returns provider-confirmed state; assert intent/application updates assignment to Basic and catalog has Basic `Active`, no Gold warning.

**Acceptance scenarios**:

1. **Dano.** active Gold assignment and Stripe active subscription, ** when ** the user selects Basic, ** then ** Portal creates paid subscription change, not scheduled cancellation.
2. **Dano.** provider confirms Gold -> Basic, ** when** `/Billing/Plans` renders, **then** Basic shows `Active`, Gold has no `Cancels on ...`, and there is no blocking pending scheduled downgrade.

### Gold to Basic to Free Chain Works (Priority: P1)

After a successful Gold -> Basic immediate downgrade, the user can cancel the subscription by receiving a scheduled Basic -> Free cancellation at period end.

**Why is this a priority?**: owner explicitly named blocked chain as current defect.

**Independent verification**: backend test applies Gold -> Basic, then starts Basic -> Free and asserts scheduled cancellation is created for Basic; UI test confirms Basic active, then after scheduled cancel Free active presentation and Basic warning.

**Acceptance scenarios**:

1. **Dano.** confirmed Basic after Gold -> Basic, ** when** the user selects cancel subscription, **then** Stripe schedules cancellation and Portal stores scheduled paid-to-Free intention.
2. **Dano.** Free is presentation `Active`, Basic shows warning `Cancels on <Date>`, and no old Gold pending state blocks this action.

### Border cases

- Free -> paid checkout remains Stripe Checkout and is not changed.
- Paid upgrade remains provider-confirmed immediate paid subscription change and is not regressed.
- Only paid-to-Free uses `ScheduledDowngrade` / period-end cancellation.
- Duplicate scheduled paid-to-Free selection remains blocked.
- Logs/debug messages must remain sanitized and contain no Stripe secrets/raw payload/card data.

## Requirements

### Functional requirements

- **FR-001**: Paid-to-paid downgrade Gold -> Basic MUST be represented as provider-confirmed immediate subscription change, not period-end scheduled cancellation.
- **FR-002**: Paid-to-Free MUST remain period-end scheduled cancellation.
- **FR-003**: After confirmed Gold -> Basic, `UserPlanAssignment` MUST switch to Basic and active intents MUST NOT block Basic -> Free.
- **FR-004**: `/Billing/Plans` MUST not show `Cancels on ...` for Gold -> Basic after confirmation.
- **FR-005**: Gold -> Basic -> Free chain MUST create scheduled cancellation only for Basic -> Free.

### Authorization and security

- **AUTH-001**: `/Billing/Plans` remains authenticated-only.
- **AUTH-002**: `Billing/Plans/Start` remains POST + antiforgery and server-side target plan validation.
- **AUTH-003**: Stripe webhook signature/idempotency handling remains unchanged.

### Data and models

- **Substances**: existing `BillingCheckoutIntent`, `BillingSubscription`, `UserPlanAssignment`, `Plan`, `PlanBillingPrice`.
- **Changes to ApplicationDbContext/EF Core models**: Nope.
- **Source of business data**: MS SQL via EF Core existing billing tables.
- **Business settings/tariffs/limits**: existing DB-backed provider settings/prices.
- **File configuration**: There are no new env/config variables.

### Database and Database Project

- **Affected Database Project Objects**: Nope.
- **Expected schema diff**: Nope.
- **Transfer/backfill/cleanup of data**: No need.
- **Risks of deleting/changing existing data**: Nope.
- **Remote target database for sync**: Not applicable.
- **Checking plan after schema sync**: Not applicable.

## Observations and errors

- **Logated events**: reuse existing billing intent/subscription change logs.
- **Runtime service debug panel**: existing sanitized messages unchanged unless tests reveal a new misleading pending message.
- **User errors**: existing notification stack and confirmation dialog remain.
- **Developer/operational errors**: provider/config failures remain in existing sanitized diagnostics.

## Criteria for success

- **SC-001**: Backend regression proves Gold -> Basic is not `ScheduledDowngrade`/period-end.
- **SC-002**: Backend regression proves confirmed Gold -> Basic applies Basic and then Basic -> Free can be scheduled.
- **SC-003**: UI regression proves `/Billing/Plans` shows Basic active after Gold -> Basic and does not show Gold `Cancels on ...`.
- **SC-004**: Existing Free -> paid and paid upgrade tests remain green.

## Verification plan

- **Minimum local inspection**: `dotnet build Portal/Portal.csproj --no-restore`.
add/update `Portal.Tests/Billing` for paid downgrade timing, provider confirmation, and Gold -> Basic -> Free chain; run `FIX023|FIX020|FIX021|FIX022|FB030|FIX017`.
- **UI checks**: add `Portal.UiTests/FIX-023-paid-downgrade-immediate.cs`; use `UiBrowserLauncher`; verify no scheduled Gold label and chain cancellation UI.
- **Pre-fix UI Verification for Bugfix**: run FIX-023 UI filter before production-code fix and record failing/diagnostic trace in `quickstart.md`.
- **Post-fix UI Verification for Bugfix**: rerun same filter after fix and record pass/diagnostics.
- **Git branch/commit for bugfix**: branch `FIX-023-paid-downgrade-immediate`; commit `fix(FIX-023): paid-downgrade-immediate`.
- **Launching UI tests**: check `GET http://localhost:64921/Chats`; if needed run `docker compose -f Util/docker-compose.yml up --build -d`, then `dotnet test Portal.UiTests/Portal.UiTests.csproj --settings Portal.UiTests/portal-ui.local.runsettings --filter FullyQualifiedName~FIX_023_paid_downgrade_immediate`.
- **Testing `.env.example`**: Not applicable.
- **Database checks**: confirm no changes under `Database/` or `Portal/Data/ApplicationDbContext.cs`.
- **Feature Backlog Closeout**: Not applicable.

## Assumptions

- Stripe applies paid-to-paid price changes immediately for this MVP configuration; paid-to-Free cancellation remains period-end.
- Provider confirmation for paid-to-paid downgrade can reuse the paid upgrade confirmation/application path.
- No DB schema change is needed because existing enum values can represent immediate provider-confirmed subscription changes.
