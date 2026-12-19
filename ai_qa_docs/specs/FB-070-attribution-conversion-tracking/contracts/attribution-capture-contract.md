# Contract: Attribution Capture and Binding

## Scope

Capture paid traffic attribution parameters on `app.chatby.link` Portal app routes before authentication and bind the saved attribution snapshot to the new Identity user/account only after a successful registration flow.

No visible Portal UI, hidden attribution form fields, sidebar navigation or dashboard is added by this contract.

## Capture input

### Allowed query parameters

- `utm_source`
- `utm_medium`
- `utm_campaign`
- `utm_content`
- `utm_term`
- `gclid`
- `gbraid`
- `wbraid`
- `fbclid`
- `landing_cta`
- `landing_cta_location`

All other query parameters are ignored for attribution storage.

### Route behavior

- Applies to Portal app routes, including `/Identity/Account/Register`, `/Identity/Account/Login`, external login confirmation routes and post-registration/onboarding redirects.
- Static assets are not required to participate.
- If a request contains no allowed attribution parameters, existing cookie state remains unchanged.
- If the cookie is invalid/tampered/expired, it is discarded and the request continues.

## Cookie behavior

Name is implementation-defined under an `AttributionConstants` class. Cookie content must be protected with ASP.NET Core Data Protection.

Required cookie attributes:

- HttpOnly.
- Secure when request/environment uses HTTPS.
- SameSite=Lax.
- Expires at `LastSeenAtUtc + retentionDays`, default 90 days.

The serialized state must include:

- `FirstTouch` attribution fields.
- `LastTouch` attribution fields.
- `FirstLandingUrl`.
- `FirstReferrer`.
- `LastLandingUrl`.
- `FirstSeenAtUtc`.
- `LastSeenAtUtc`.

## First/last-touch rules

- First observed non-expired attribution touch sets both first-touch and last-touch fields.
- Later observed attribution touch updates only last-touch fields, `LastLandingUrl` and `LastSeenAtUtc`.
- `FirstLandingUrl`, `FirstReferrer` and `FirstSeenAtUtc` remain stable until cookie expiration or tamper discard.
- Anonymous state expires 90 days after the latest observed attribution touch unless DB-backed retention setting changes.

## Sanitization rules

- Trim values and reject or strip control characters.
- Bound values according to [data-model.md](../data-model.md).
- Store sanitized landing/referrer URLs only; remove auth tokens, secrets and sensitive query keys before persistence.
- Never store raw email, password, auth cookie, Stripe secret, payment method data, transcript text or arbitrary query string dumps.

## Binding contract

### Email/password registration

Bind attribution and record registration conversion only after:

1. Identity user creation succeeds.
2. Confirmation email send succeeds.
3. Registration/account bootstrap flow is accepted and the user is redirected to the existing post-registration page.

Do not bind or record `account_registered` when:

- Model validation fails.
- Identity user creation fails.
- Confirmation email send fails and the user is deleted/rolled back.
- `/Identity/Account/ConfirmEmail` later confirms the email.

### External OAuth registration

For Google OAuth or future external login registration, bind at the equivalent point where a new Identity user/account has been created and accepted by the external-login confirmation flow.

### Empty attribution

If no valid anonymous state exists, registration still succeeds. The implementation may create an empty `AccountAttribution` row or let the conversion event carry empty attribution, but event creation and dedupe must still work.

## Observability

Log safe categories for:

- attribution captured;
- cookie invalid/expired;
- attribution bind succeeded/skipped;
- sanitized value rejected/truncated.

Logs must avoid raw cookie values, full email, raw referrer query strings and secrets.
