# Research: Subscription debug messages cleanup

## Decision: Keep Subscription page customer-facing and move internal reasons to Debug Panel

**Rationale**: The owner explicitly required that `Another billing change is pending`, `Plan is not connected to Stripe` and `Checkout is currently unavailable` appear only in Debug Panel. This matches Portal UI Conventions: customer operation results should use notifications, but internal diagnostics should not become notifications or page banners.

**Alternatives considered**:
- Keep under-button help text: rejected because it exposes internal billing implementation.
- Use notification stack: rejected because these are passive diagnostics, not operation results.
- Add a separate debug page: rejected because `FB-038` already provides the shared footer panel.

## Decision: Current plan remains visible via border plus `Active` header badge

**Rationale**: Clarification selected option A: remove only separate messages under buttons. Follow-up owner input requires the header badge to read `Active`; `Current plan` may remain as a disabled action label, while the current card gets a green border.

**Alternatives considered**:
- Border only: rejected because it makes the current state less explicit.
- Header badge only and no action label: possible but unnecessary churn for existing card actions.

## Decision: Use existing `IServiceDebugMessageSink` for Subscription diagnostics

**Rationale**: `ServiceDebugMessageSink.AddAsync(...)` already scopes messages by current authenticated login, enforces `ServiceDebugPanel__LoginPattern`, stores messages runtime-only and publishes live updates. The billing catalog flow has current request context and is the right place to emit pending/missing-price/checkout-unavailable diagnostics.

**Alternatives considered**:
- Serilog only: insufficient for in-page runtime inspection requested by owner.
- Database-backed diagnostic records: rejected by `FB-038` runtime-only boundary.
- TempData or visible notifications: rejected as customer-facing leakage.

## Decision: Add Stripe webhook debug messages only after account mapping

**Rationale**: Stripe webhooks arrive server-to-server without a current browser user. Messages must be routed only when the event maps to a Portal account through existing `BillingCustomer`, `BillingSubscription`, `BillingProviderEvent.UserId` or metadata-backed user mapping. Unmapped/invalid events stay in Serilog/provider events and do not go to arbitrary users.

**Alternatives considered**:
- Broadcast webhook diagnostics to all debug users: rejected for privacy and account isolation.
- Store webhook debug messages in DB for later display: rejected by runtime-only panel contract.
- Emit messages before signature validation: rejected because invalid payloads are not account-trusted.

## Decision: No schema or env changes

**Rationale**: Existing billing tables contain provider event/account mapping, and existing `ServiceDebugPanel__LoginPattern` controls debug visibility. No new business setting, table, column or secret is needed.

**Alternatives considered**:
- Add a debug preference/flag to the database: rejected because access is already controlled by `FB-038`.
- Add raw webhook storage: rejected by `FB-037` and security constraints.

## Decision: Verification uses backend diagnostics tests plus feature-specific UI pre/post trace

**Rationale**: UI tests prove the visible Subscription cleanup. Backend tests are the safer way to verify account-scoped debug sink calls for webhook processing without depending on external Stripe or fragile live webhook timing.

**Alternatives considered**:
- UI-only webhook check: rejected as brittle and slow.
- Manual Stripe dashboard webhook test: useful as platform diagnostic, not required for local closeout.
