# Research: FB-056 Dashboard Abandoned sessions KPI

## Decision: `Abandoned sessions` uses the `Completion rate` denominator

**Rationale**: Owner asked for the same display pattern as `Completion rate`. Existing `Completion rate` is based on sessions started in the selected Dashboard period. Using the same started-session cohort makes the two percentages directly comparable and avoids mixing started-period and activity-period semantics.

**Alternatives considered**:

- Use `LastActivityUtc` activity cohort: rejected because it would not match `Completion rate` and would make the second KPI hard to compare with the first.
- Use all historical sessions: rejected because Dashboard filters would no longer bound the KPI.

## Decision: Count abandoned through the existing Dashboard status mapping

**Rationale**: FB-056 is Dashboard-only and must not infer or mutate session lifecycle state. Counting sessions whose existing Dashboard UI status maps to `Abandoned` keeps the KPI aligned with owner-facing status semantics and avoids duplicating lifecycle rules in the KPI.

**Alternatives considered**:

- Count only raw `Status = AbandonedPlaceholder`: acceptable as an implementation detail only if equivalent to the Dashboard status mapper for covered states. The plan prefers the mapper to preserve `Needs attention` priority and future status semantics.
- Recompute stale active sessions from timeout: rejected for this KPI because it reintroduces lifecycle inference into a presentation feature and could drift from FB-055 status transition behavior.

## Decision: Reuse the existing metric-card view model and layout

**Rationale**: Current Dashboard cards already support title, primary value, secondary text, icon and tone. `Abandoned sessions` fits that contract without a new component. Reusing the card loop preserves Bootstrap/INSPINIA density and the `UILib/metrics.html` compact KPI pattern.

**Alternatives considered**:

- Add a fifth card: rejected by owner; spec requires replacing `Median time`.
- Add a new Dashboard section: rejected because the requirement is specifically a top-row KPI.
- Introduce a new partial/component: not needed unless implementation discovers repeated card markup outside this view.

## Decision: Empty and zero states mirror `Completion rate`

**Rationale**: No started sessions means the denominator is absent, so the KPI must use the same unknown/no-data convention as `Completion rate`. When started sessions exist but none are abandoned, a real `0%` communicates a valid outcome.

**Alternatives considered**:

- Always show `0%`: rejected because it would make no-data and zero-abandoned indistinguishable.
- Hide the card when no data exists: rejected because it would shift the KPI row and break the agreed four-card order.

## Decision: Feature-specific backend and UI tests

**Rationale**: The feature changes backend aggregation and visible UI ordering. Backend tests should cover percent/count math, no-data, zero-abandoned and owner scope. UI tests should cover rendered order, absence of `Median time`, desktop/mobile layout and use `UiBrowserLauncher`.

**Alternatives considered**:

- Only update FB-019 tests: rejected because new backlog feature coverage should be traceable to `FB056`.
- UI-only verification: rejected because percent/count math is easier and more stable to validate at service level.
