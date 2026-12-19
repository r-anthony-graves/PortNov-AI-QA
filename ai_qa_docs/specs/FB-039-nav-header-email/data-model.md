# Data model: FB-039 Email of current user in nav-header

## New entities

No new business entities, EF Core models, view models, tables or Database project objects are required.

## Existing Entity: IdentityUser

Purpose: Current authenticated portal account.

Fields used:

- `Email`: The primary display account identifier in sidebar `nav-header`.
- `UserName` / authenticated identity name: fallback only if `Email` is not available.
- `Id`: Not displayed or transmitted to the UI for this feature.

Display rules:

- For authenticated request bold identity line in `.nav-header .profile-element` shows the email of the current Identity user.
- Literal `Username` is not used as fallback.
- The value is taken only from the current authenticated identity context, without user-supplied route/query/form data.
- If email is unavailable, fallback uses an authenticated identity name; if it is unavailable, the label remains non-demo safe value without disclosing other people's data.

## Linkages and limitations

- No links to `UserProfile` are added.
- One rendered sidebar label refers to one current authenticated session.
- Cross-user leakage is not allowed: test coverage must go under a specific email and check its presence.

## Database impact

- `ApplicationDbContext`: unchanged.
- EF migrations: not added.
- `Database/`: unchanged.
- Schema compare/sync: not required; expected schema diff missing.

## PII and observability

Email is PII and only appears in the already-authenticated Portal shell. New runtime logs with user emailNot added. UI-test diagnostics can check rendered text, but should not turn into new production loggingpath.
