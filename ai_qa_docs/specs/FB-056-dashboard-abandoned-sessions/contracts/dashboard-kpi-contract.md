# Contract: Dashboard Top KPI Row

## Scope

This contract describes the owner-facing `Portal -> Dashboard` top KPI row after FB-056. It is a UI/read-model contract, not a public API.

## Entry Point

- Route: existing `GET /Home/Main`
- Filters: existing Dashboard query parameters remain unchanged:
  - `Period`
  - `DateFrom`
  - `DateTo`

## Top KPI Order

The top KPI row MUST render exactly these four metric cards in order:

1. `Completion rate`
2. `Abandoned sessions`
3. `Active chats`
4. `Average time`

`Median time` MUST NOT appear in the top KPI row.

## Metric Keys

The existing metric-card test/data contract should expose stable keys:

- `completion-rate`
- `abandoned-sessions`
- `active-chats`
- `average-completion-time`

If the view continues to use the existing `data-fb019-kpi` attribute, the new abandoned card should use `data-fb019-kpi="abandoned-sessions"`. A feature-specific UI test may also assert by visible heading/order.

## `Abandoned sessions` Semantics

### Denominator

Use the same selected-period started-session cohort as `Completion rate`.

### Numerator

Count sessions in that cohort whose existing Dashboard status mapping resolves to `Abandoned`.

### Display

When started sessions exist:

- Primary value: whole-number percent, for example `25%`.
- Secondary text: count/total, for example `1 of 4 sessions abandoned`.

When no started sessions exist:

- Primary value follows `Completion rate` no-data convention, expected `--`.
- Secondary text follows `Completion rate` no-data convention, expected `No sessions started in this period`.

When started sessions exist but abandoned count is zero:

- Primary value: `0%`.
- Secondary text: `0 of N sessions abandoned`.

## Invariants

- Dashboard owner scope must be preserved.
- Existing filter behavior must be preserved.
- `Active chats` and `Average time` values must remain behaviorally unchanged.
- No session lifecycle state may be changed by rendering or querying this KPI.
- No Database schema or runtime setting change is part of this contract.

## Verification

- Backend service tests validate numerator, denominator, rounding, zero/no-data states and owner scope.
- Playwright UI tests validate card order, visible text, absence of `Median time`, desktop/mobile no-overlap and browser launch through `UiBrowserLauncher`.
