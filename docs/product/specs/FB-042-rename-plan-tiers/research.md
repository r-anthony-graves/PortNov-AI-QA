# Research: Renaming tariffs Free Pro Business

## Decision: canonical rename preserves existing `PlanId`

**Decision**: `Basic` and `Gold` are renamed in-place to `Pro` and `Business` by updating existing `dbo.Plans.Code` and `dbo.Plans.Name` rows where possible. `PlanId` is preserved so `UserPlanAssignments`, `PlanLimits`, `PlanCapabilities`, `PlanBillingPrices`, `BillingCheckoutIntents` and `BillingSubscriptions` keep their existing foreign-key relationships.

**Rationale**: The user asked to rename tiers, not create new tiers. Existing rows are already referenced by assignments, price mappings and billing history; changing only code/name keeps behavior stable and minimizes data movement.

**Alternatives considered**:

- Insert new `Pro`/`Business` rows and move relationships: higher risk, more invasive, easy to miss historical references.
- Keep `Basic`/`Gold` rows hidden and add new rows: creates duplicate tariff identities and breaks the "no runtime aliases" clarification.

## Decision: fail fast on pre-existing active/visible `Pro` or `Business`

**Decision**: The post-deploy seed/backfill must detect pre-existing active/visible `Pro` or `Business` rows before renaming `Basic`/`Gold`. If found, it fails with a clear diagnostic instead of auto-merging, hiding or reassigning rows.

**Rationale**: A pre-existing canonical row creates ambiguity about which `PlanId` owns assignments, price mappings and capabilities. Automatic repair could silently corrupt paid-plan relationships.

**Alternatives considered**:

- Prefer existing `Pro`/`Business`: unsafe without owner review because relationships may be split.
- Keep both as visible aliases: contradicts clarification and leaves confusing UI/runtime state.

## Decision: no runtime aliases after DB rename

**Decision**: After DB rename, runtime code treats `Free`, `Pro`, `Business` as the only canonical plan codes. Active/current `Basic` or `Gold` data is configuration drift, not an accepted alias path. Historical/audit text can still contain old names when it does not drive current entitlement or checkout behavior.

**Rationale**: This prevents old terms from becoming permanent hidden product names and makes post-sync validation crisp: active runtime data must be canonical.

**Alternatives considered**:

- Transitional aliases: less strict but makes task/test scope ambiguous and can mask bad sync.
- Permanent aliases: directly contradicts the desired rename and keeps old naming in business logic.

## Decision: top-tier entitlements use DB-backed capabilities

**Decision**: Runtime behavior that currently special-cases `Gold` should be updated to canonical `Business` only when a direct plan-code distinction is still required; when a capability row exists, use `PlanCapabilities` as the primary source. `CustomLink` should be checked from capabilities rather than a `Gold` shortcut.

**Rationale**: The constitution and BRD require business-managed tariff behavior in MS SQL. Capabilities already encode `CustomLink`, `DialogExport`, `EventEmailNotifications` and `EventWebhooks`; relying on those rows reduces string-code branching and keeps `Business` behavior data-backed.

**Alternatives considered**:

- Replace `Gold` with `Business` in every branch: smaller edit but perpetuates unnecessary top-tier code checks.
- Keep `Gold` as hidden entitlement alias: disallowed by clarification.

## Decision: preserve current prices/actions while renaming code branches

**Decision**: Subscription card action behavior remains based on free vs paid and `SortOrder`; existing paid price labels stay unchanged for the corresponding tier positions. Any code branch that maps `Basic`/`Gold` to current paid labels must be updated to `Pro`/`Business` or otherwise made independent of legacy names without changing Stripe price ids or checkout semantics.

**Rationale**: Pricing and billing lifecycle are explicitly out of scope. The rename should not change what users pay or which checkout action is available.

**Alternatives considered**:

- Redesign price display from Stripe/price metadata now: valuable long-term, but larger than rename scope because current model does not store amount.
- Hide prices until price metadata is expanded: user-visible regression.

## Decision: UI update is copy/data only in existing layouts

**Decision**: Keep existing `/Billing/Plans`, usage/limits and chat-link UI structure. Update plan names, current-plan labels, confirmation copy and custom-link help/error text to `Free`/`Pro`/`Business`; do not add new pages, tabs, cards, nav entries or modal patterns.

**Rationale**: The owner specified the new names, not a new UI. Existing Subscription cards and Chats link form already follow Portal conventions and relevant UILib references.

**Alternatives considered**:

- New pricing/admin page: outside scope and requires separate UI/navigation agreement.
- Marketing-style pricing redesign: not appropriate for current operational Portal surface.

## Decision: active docs and static search must separate current vs historical terms

**Decision**: Update active BRD/backlog/current-feature docs that define the current tariff matrix. Historical completed specs and audit-style references may keep old names only when they describe pre-FB-042 behavior. Static search review must document every remaining `Basic`/`Gold` match as historical, intentionally updated fixture pending replacement, or unrelated terminology such as HTTP Basic authentication or profile `Business Name`.

**Rationale**: The codebase has many historical specs/tests. A blanket text replacement would corrupt history and unrelated terms; a classified static search makes verification precise.

**Alternatives considered**:

- Replace every `Basic`/`Gold` occurrence repository-wide: unsafe and noisy.
- Ignore docs/tests: risks user-facing or active test regressions keeping stale names.
