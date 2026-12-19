# Data Model: Logout links

No database or EF Core model changes are required.

## Existing entities

- `IdentityUser`: existing ASP.NET Core Identity user principal.
- Authentication cookie: existing Identity cookie cleared by `SignInManager<IdentityUser>.SignOutAsync()`.

## Database project

- Schema diff: none.
- Database sync: not applicable.
- Data migration/backfill: not applicable.
