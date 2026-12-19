# UI contract: nav-header email

## The Domain

Shared authorized sidebar in `Portal/Views/Shared/_Navigation.cshtml`.

## Selector contract

- Profile header root: `.nav-header .profile-element`.
- Dropdown trigger: `.nav-header .profile-element > a.dropdown-toggle`.
- Identity label: `.nav-header .profile-element .font-bold`.
- Settings label: `.nav-header .profile-element .text-muted`.
- Dropdown menu: `.nav-header .profile-element > .dropdown-menu`.

## Rendering contract

- Identity label displays the current authenticated user's email.
- Identity label does not display literal `Username`.
- Settings label continues to display `User settings` with caret.
- Brand logo/title remain unchanged.

## Interaction contract

- Clicking the dropdown trigger opens the existing dropdown menu.
- `Profile` continues to point to `/Profile/Main`.
- `Subscription` continues to point to `/Billing/Plans`.
- `Logout` remains the existing POST form action and is not converted to a GET link.

## Security/privacy contract

- Display value is derived from the current authenticated Identity context.
- No route/query/form value can select another user's email for the sidebar.
- No new production logs are added for the rendered email.

## Test contract

- Feature-specific UI test file: `Portal.UiTests/FB-039-nav-header-email.cs`.
- Trait/filter: `FB039`.
- Browser launch: only through `UiBrowserLauncher`.
- Minimum assertions: rendered email equals `PORTAL_UI_EMAIL`, `Username` absent, dropdown opens, profile/subscription/logout actions still visible.
