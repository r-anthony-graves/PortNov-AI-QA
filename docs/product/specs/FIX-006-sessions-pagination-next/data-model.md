# Data Model: Sessions pagination Next

## Existing entities

- `ChatSession`: existing owner-scoped session rows displayed by Portal Sessions.
- `ChatTemplate`: existing template metadata used for filtering and row labels.
- `ChatLink`: existing link metadata used for row labels.

## Changes

- EF Core model changes: none.
- `ApplicationDbContext` changes: none.
- Database project changes: none.
- Data migration/backfill: none.

## Validation

The UI test seeds 26 owned sessions for the configured Portal UI user so that default `PageSize=25` creates an active `Next` state. The production code must continue to use existing owner-scoped queries and normalized page parameters.
