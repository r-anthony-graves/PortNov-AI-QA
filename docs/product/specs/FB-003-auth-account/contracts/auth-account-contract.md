# Contract: Authentication and Account

## Registration Contract

**Actor**: anonymous visitor.

**Input fields**:

- `Email`: required, email format.
- `Password`: required, Identity password rules.
- `ConfirmPassword`: required, must match `Password`.

**Success behavior**:

- Create Identity user with `EmailConfirmed = false`.
- Generate confirmation token through Identity.
- Send HTML confirmation email with encoded confirmation URL.
- Redirect to existing `Identity/Account/ConfirmRegister` page.

**Failure behavior**:

- Validation errors return to Register page.
- Duplicate email returns Identity validation error without revealing sensitive data beyond normal registration feedback.
- Email delivery failure logs technical error without token/secret; newly-created user is deleted; user sees registration error.

## Email Confirmation Contract

**Actor**: user opening confirmation link.

**Input**:

- `userId`
- `code`
- optional `returnUrl`

**Success behavior**:

- `EmailConfirmed` becomes true.
- `UserProfile` is created if absent.
- Role `user` is assigned if absent.
- User sees success message and can proceed to login.

**Failure behavior**:

- Invalid/missing token or user id returns safe error page/message.
- No duplicate `UserProfile` or duplicate role membership should be created on repeated link open.

## Password Login Contract

**Actor**: registered user.

**Input fields**:

- `Email`: required.
- `Password`: required.
- `RememberMe`: optional.

**Success behavior**:

- Confirmed local-password user receives authenticated session and redirect to requested `returnUrl` or default route.

**Failure behavior**:

- Invalid password returns neutral login error.
- Unconfirmed email does not sign in.
- Google-only account attempting password login receives safe "use Google sign-in" guidance once Google OAuth slice is implemented.

## Google OAuth Contract

**Actor**: anonymous visitor using Google sign-in.

**Provider requirements**:

- Provider: Google.
- Email claim required.
- Email must be verified.
- ClientId/ClientSecret must come from approved secret/bootstrap configuration, not tracked files.

**Success behavior**:

- Existing external login signs in linked user.
- Verified Google email matching existing local user links Google login to that user.
- Verified Google email without existing user creates Identity user without local password and links external login.

**Failure behavior**:

- Missing/unverified email is rejected with safe message.
- Provider errors are logged without provider tokens.
- Linking conflicts are rejected and logged without exposing account details.

## Observability Contract

**Log events**:

- Registration user created.
- Confirmation email sent.
- Confirmation email failed.
- Email confirmed.
- Password login succeeded/failed.
- Google OAuth succeeded/failed.
- Google OAuth linked to existing user.

**PII/secrets policy**:

- Do not log passwords, confirmation tokens, provider tokens, SMTP credentials, OAuth client secrets.
- Email may be logged only where currently necessary for operational diagnosis; prefer user id after account creation.
