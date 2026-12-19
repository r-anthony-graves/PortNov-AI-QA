# MVC/UI contract: user profile settings

## Navigation

- Login point: existing user dropdown `User settings -> Profile`.
- The existing href `/Profile/Main` remains valid.
- No new top-level sidebar item is added; global search and topbar workflow remain unchanged.
- Portal shell layout for authorized users only uses `_Layout`, `_Navigation`, `_TopNavbar`, `_Footer`.

## Routes

| Method | Route | Appointment |
|---|---|---|
| GET | `/Profile/Main` | Download the contact information form of the current authenticated user |
| POST | `/Profile/Main` | Validate and save current authenticated user contact information |

Requirements:

- Controller has a `[Authorize]`.
- POST has `[ValidateAntiForgeryToken]`.
- Neither route nor form parameter can override the target `UserId`; the owner is always the current Identity user.
- Anonymous users go through the usual Identity login redirect.

## Page layout

- Page heading: `Profile`.
- Breadcrumb: `Home` -> `Profile`.
- Main content: `wrapper wrapper-content animated fadeInRight`.
- One `ibox` with the title `Contact Information`.
- Primary action: `Save` button with Font Awesome save icon if it matches the local button style.
- Tabs and confirmation dialog are not used.

## Fields of form

Contact fields:

- `First Name`: text input, optional, max 150.
- `Last Name`: text input, optional, max 150.
- `Business Name`: text input, optional, max 200.

Mailing address block:

- `Street`: text input, optional, max 200.
- `City`: text input, optional, max 100.
- `State`: text input or compact select if implemented only by existing Bootstrap, optional, max 50.
- `ZIP`: text input, optional, ZIP/ZIP+4 validation when filled, max 10.
- `Country`: text input or existing Bootstrap select, optional, max 100; default display may be `United States`.

Billing behavior:

- Checkbox label: `Billing address is the same as mailing address`.
- When checkbox is enabled, a billing address block is disabled or hidden, and saving considers an effective billing address to be equal to a mailing address.
- When checkbox is turned off, billing address fields are displayed/edited with the same field definitions as the mailing address.
- When saved with the included checkbox stored separate billing columns are cleared and `BillingAddressSameAsMailing = true`.

## Validation

- Server-side validation is authoritative.
- Client-side behavior can improve usability, but cannot be the only enforcement.
- Inline validation messages are displayed next to the fields via Bootstrap/ASP.NET validation helpers.
- A non-valid POST returns the form with stored input values.
- Persistence/database errors show safe page-level model error or notification without raw PII.

## Notifications

- Successful saving uses `TempData["StatusMessage"]`, which renders `_NotificationStack.cshtml`.
- Recoverable errors use `TempData["ErrorMessage"]` or ModelState errors.
- Page-width success banners, native `alert()` and `window.confirm()` do not use.

## Security and logging

- Read/save only for the current user profile.
- There is no direct editing of profile id or user id.
- Logs can include user id/profile id and operation status.
- Logs must not contain raw names, business name, street/city/ZIP/country, full address payload or antiforgery tokens.

## Contract for UI tests

Playwright tests of this feature are placed in `Portal.UiTests/FB-035-user-profile-settings.cs`.

Coverage:

- Execute navigate/login in an authorized Portal shell.
- Open `User settings -> Profile`.
- Check `Profile` heading and `Contact Information` ibox.
- Save the valid structured mailing/billing profile and check the success notification.
- Reload the page and check persisted values.
- Switch same-as-mailing and check that billing controls disabled/hidden.
- Send a non-valid ZIP or overlength field and check inline validation.
- Check desktop and mobile viewport: no horizontal overflow, primary action visible.

Browser launch:

- Use `Portal.UiTests/UiBrowserLauncher.cs`.
- Do not call `playwright.Chromium.LaunchAsync(...)` directly in a specific feature test.
