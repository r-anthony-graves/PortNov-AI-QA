# Contract: Logout Route

## POST /Account/Logout

Logs out the current authenticated Portal user from the shared Portal chrome.

### Request

- Method: `POST`
- Authentication: required
- Antiforgery: required
- Form fields:
  - `returnUrl` optional local URL; defaults to `/`

### Response

- On success: Identity sign-out cookie changes and local redirect to `returnUrl` or `/`.
- Non-local `returnUrl`: ignored and replaced with `/`.

### UI producers

- `Portal/Views/Shared/_TopNavbar.cshtml`
- `Portal/Views/Shared/_Navigation.cshtml`

Both producers render a normal POST form with antiforgery token and a submit button styled as the existing logout control.
