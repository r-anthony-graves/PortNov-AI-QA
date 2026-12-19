# Research: Subscription settings UI cleanup

## Decisions

- Keep `/Billing/Plans` route and controller name for compatibility; user-facing text changes to `Subscription`.
- Use current sidebar profile dropdown as `User Settings` container because `UILib/profile.html` and current Portal already use that pattern.
- Hide `Current billing` and `Checkout` panels by removing their markup from the billing page, not by CSS hiding, so tests can assert absence.
- Add `Plan.IsVisible` instead of overloading `IsActive`; hidden test plans remain in DB for history/diagnostics but are not shown or selectable.
- Use Free fallback in `BillingPlanCatalogService` when no active assignment exists; do not create a `UserPlanAssignment` during a read-only page render.

## Risks

- Existing UI tests expecting sidebar `Billing Plans` and current billing panel must be updated to the new contract.
- Local compose DB may not yet have `Plans.IsVisible`; the FIX-013 UI test will add the column defensively before pre/post runs.
- Remote DB schema sync must apply the non-null bit default before the post-deploy visibility backfill.
