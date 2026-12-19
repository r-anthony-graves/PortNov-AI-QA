# Research: Logout links

## Root cause

`_TopNavbar.cshtml` uses a Razor Pages form tag helper from a shared MVC partial:

`asp-area="Identity" asp-page="/Account/Logout" asp-route-returnUrl="@Url.Page("/", new { area = "" })"`

On `Chats/Edit`, the reported browser URL `/Chats/Edit?page=%2F` indicates the generated action can resolve against the current MVC route and emit `page=/` as a query parameter instead of targeting the Identity Razor Page. `_Navigation.cshtml` has an additional defect: `User settings -> Logout` is only `href="#"` and never performs sign-out.

## Decision

Use a small MVC POST endpoint for Portal chrome logout:

- `POST /Account/Logout`
- `[Authorize]`
- `[ValidateAntiForgeryToken]`
- `SignInManager<IdentityUser>.SignOutAsync()`
- Local redirect to `/` by default, with local-return-url guard if a return URL is supplied

This keeps Portal layout controls inside MVC route generation and leaves scaffolded Identity Razor Pages unchanged.

## Alternatives considered

- Hardcode `/Identity/Account/Logout`: rejected because it keeps logout controls coupled to Razor Pages route generation and duplicates the current fragile path.
- GET logout link: rejected because logout is state-changing and must remain CSRF-protected.
- JavaScript-only logout: rejected because a normal POST form is simpler, accessible and already matches Portal conventions.
