# Data Model: Authentication and Account

## IdentityUser

**Appointment**: The main user account of Portal.

**Fields used by FB-003**:

- `Id`: Unique Identity User Identity.
- `Email`: user email.
- `NormalizedEmail`: Normalized email for lookup.
- `UserName`: email/password accounts equal to email.
- `EmailConfirmed`: must be `true` before password login.
- `PasswordHash` is controlled only by ASP.NET Core Identity.

**Validation / rules**:

- Email is mandatory and must pass email validation on the registration form.
- Password is created and verified only through Identity APIs.
- Until a successful confirmation email is sent, a newly-created user is considered incomplete and must be deleted when delivery failure occurs.

## AspNetUserLogins

**Appointment**: Identity user interface with external provider login.

**Fields used by FB-003**:

- `LoginProvider`: `Google`.
- `ProviderKey`: provider user id from Google.
- `ProviderDisplayName`: display label provider.
- `UserId`: FK on `IdentityUser`.

**Validation / rules**:

- External login linking is only allowed for Google identity with verified email.
- If the verified Google email matches the existing `IdentityUser.Email`, the external login will link to the existing user.
- If the external login is already linked, the associated user is logged in.

## UserProfile

**Appointment**: Local Portal profile created after email confirmation.

**Fields used by FB-003**:

- `Id`: surrogate key.
- `UserId`: Communication with `IdentityUser`.
- `FirstName`, `LastName`: not filled with current auth flow.

**Validation / rules**:

- It is created only after a successful confirmation email.
- Once created, the user is added to the `user` role.
- Reopening confirmation link should not create duplicate profile/role membership; if the current behavior does not provide idempotence, the task should add guard.

## AspNetRoles / AspNetUserRoles

**Appointment**: `user` for the basic authenticated user.

**Rules**:

- The `user` role is created through the Identity Role Store.
- Role assignment is performed after successful confirmation email.

## Email Confirmation Message

**Appointment**: HTML body confirmation letters.

**Attributes**:

- Subject: `Confirm your Product.Name email`.
- HTML body: full document, heading, CTA button, fallback URL, safety note.
- Confirmation URL: HTML-encoded before output.

**Lifecycle**:

1. User submits valid registration form.
2. Identity user is created.
3. Confirmation token and callback URL are generated.
4. HTML message is built and sent.
5. On send success user sees confirmation instruction page.
6. On send failure created user is deleted, failure is logged, registration shows error.

## State Transitions

```text
Anonymous
  -> RegisteredUnconfirmed (Identity user created, email not confirmed)
  -> ConfirmedUser (email confirmed, UserProfile created, role user assigned)
  -> AuthenticatedSession (successful login)
```

```text
GoogleExternalIdentity
  -> LinkedExistingUser (verified email matches local user)
  -> NewConfirmedGoogleUser (verified email has no existing user; local password absent)
  -> RejectedExternalLogin (email missing or unverified)
```
