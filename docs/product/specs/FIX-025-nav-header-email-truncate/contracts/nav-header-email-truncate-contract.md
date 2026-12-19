# UI contract: nav-header email truncation

## Scope

Shared authorized sidebar in `Portal/Views/Shared/_Navigation.cshtml`.

## Selectors

- Profile header root: `.nav-header .profile-element`
- Dropdown trigger: `.nav-header .profile-element > a.dropdown-toggle`
- Identity label: `.nav-header .profile-element .font-bold`
- Dropdown menu: `.nav-header .profile-element > .dropdown-menu`

## Rendering

- Current user email length `<= 29`: render full email.
- Current user email length `> 29`: render first 27 characters and append `...`.
- Literal `Username` must not be rendered.
- Existing brand/title and `User settings` text remain unchanged.

## Interaction

- Clicking or keyboard-opening dropdown trigger opens menu.
- `Profile` link remains `/Profile/Main`.
- `Subscription` link remains `/Billing/Plans`.
- `Logout` remains POST form.

## Test

- UI test file: `Portal.UiTests/FIX-025-nav-header-email-truncate.cs`.
- Trait/filter: `FIX025`.
- Browser launch through `UiBrowserLauncher`.
