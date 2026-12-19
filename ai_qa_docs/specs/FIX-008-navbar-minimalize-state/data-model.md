# Data Model: Navbar-minimalize state

No database or EF Core model changes are required.

## Browser state

- `localStorage["collapse_menu"] = "on"`: desktop Portal pages restore `body.mini-navbar`.
- `localStorage["collapse_menu"] = "off"`: desktop Portal pages render the expanded sidebar.

## Database project

- Schema diff: none.
- Database sync: not applicable.
- Data migration/backfill: not applicable.
