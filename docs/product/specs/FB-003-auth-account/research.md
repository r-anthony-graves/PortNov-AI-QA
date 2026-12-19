# Research: Authentication and Account

## Decision to leave ASP.NET Core Identity baseline for email/password

**Rationale**: The current implementation already uses `UserManager`, `SignInManager`, standard password hasher, and confirmation token APIs. This is in line with the BRD and the constitution, which prohibits custom password hashing without a separate architectural solution.

**Alternatives considered**:

- Custom password policy/hashing: Rejected as an unnecessary security risk and a violation of the current architecture.
- Rewrite account flow to MVC controller: Rejected because Identity Razor Pages already exist.

## Decision: HTML confirmation email as a separate template helper

**Rationale**: inline HTML/CSS is required for interoperability of email clients. Separate helper is easier to test unit tests without mixing email markup with Razor Page handler.

**Alternatives considered**:

- Leave an inline anchor in `Register.cshtml.cs`: Rejected because the letter looks unprofessional and poorly vetted.
- Razor view rendering for email: Delayed because for one template it adds extra infrastructure.

## Decision: HTML-encode confirmation URL

**Rationale**: Confirmation URL contains query string with userId/token/returnUrl; inserting into HTML without encoding can damage the link or open HTML injection vector.

**Alternatives considered**:

- Trust callback URL from framework: Rejected because it is more secure than HTML output.

## Decision: Email delivery failure rolls back a new user

**Rationale**: If the user is created but the confirmation email is not delivered, the user is stuck in an unconfirmed state without the implemented resend-flow. Deleting a newly created user through the Identity API allows you to repeat the registration without manual intervention.

**Alternatives considered**:

- Leave the user and show the error: rejected due to the risk of blocking the email.
- Immediately implement resend confirmation flow: useful, but more scope; you can add later.

## Decision: Google OAuth via existing Identity external login schema

**Rationale**: `AspNetUserLogins` is already present in the Database project and Identity supports external login linking. No new tables are needed.

**Alternatives considered**:

- Separate table OAuth identities: rejected as a duplication of Identity schema.
- Google-only without linking: Rejected because BRD requires a shared account when email matches.

## Decision: linking only to verified Google email

**Rationale**: Linking to an unconfirmed external email may result in account hijacking. For an MVP, a secure default is to require a verified email claim.

**Alternatives considered**:

- Linking to any email: Rejected due to account takeover risk.
- Always create a new account: Rejected because BRD requires successful login to the same account when email matches.

## Decision: Do not add OAuth/SMTP secrets to tracked files

**Rationale: The Constitution forbids adding secrets to source code. Existing tracked secrets are FB-021 debt, but FB-003 should not make matters worse.

**Alternatives considered**:

- Add Google ClientSecret to `appsettings.json`: Rejected.
- Keep OAuth secret in your database business settings plaintext: rejected; secrets must go through the agreed secret/bootstrap mechanism.
