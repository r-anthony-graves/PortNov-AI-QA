# Contract: Email Rendering

## Common HTML output

Each system-generated email body included in the `FB-043` scope must:
- return a full HTML document or HTML body suitable for the current email sender;
- contain Product.Name branding, visual structure and tonality adapted from `UILib/email_templates/chatby.html`;
- use email-safe inline styles/table-friendly layout without external CSS, scripts and remote assets;
- have heading, readable body content, footer and, if applicable, primary CTA;
- include the fallback URL/code block for actions that depend on the link or code;
- HTML encode all dynamic values.

## Account Confirmation

**Input**:
- `confirmationUrl`: generated Identity URL.

**Output requirements**:
- subject remains compatible with current tests or is updated with tests
- body contains branded heading to confirm email;
- primary CTA leads to `confirmationUrl`;
- Fallback block contains the same URL.
- The security note explains that the email can be ignored if the registration is not initiated by the user.

## Forgot Password

**Input**:
- `resetUrl`: generated Identity URL.

**Output requirements**:
- subject: branded password reset subject;
- body contains a CTA for reset password;
- Fallback block contains the same URL.
- The security note explains that the email can be ignored if the request is not initiated by the user.
- Flow does not disclose the presence or absence of a user by email.

## Default Email Invitation

**Input**:
- `{{link_url}}`: required placeholder.
- `{{chat_title}}`: optional supported placeholder.
- `{{recipient}}`: optional supported placeholder.

**Output requirements**:
- Template name remains `Default email invitation`;
- default body contains `{{link_url}}`;
- subject/body defaults in C# and `Database/Scripts/SeedLinkMessageTemplates.sql` are agreed;
- `LinkMessageRenderer` continues to validate the required placeholder and encode rendered values.

## Chat Event Email Notifications

**Input**:
- event-specific placeholder values from existing `EventTemplateRenderer`.

**Output requirements**:
- generated/default event bodies use branded layout
- subject templates remain event-specific;
- Unsupported placeholders are not allowed.
- Saved custom bodies are not automatically overwritten.

## Event Recipient Confirmation

**Input**:
- `rawCode`: One-time confirmation code.
- `expiresIn`: 15 minutes.

**Output requirements**:
- subject informs that you need to confirm the subscription to notifications;
- body shows the code block in the branded shell;
- expiry is clearly indicated;
- HTML encoded code is not coded as sensitive value.

## Usage Limit Alert

**Input**:
- plan/limit/quota fields from existing usage service.
- usage settings URL.

**Output requirements**:
- the subject retains the meaning of the current usage alert;
- body uses branded shell;
- CTA or fallback link leads to the usage page
- quota values are displayed readable text;
- Existing recipient selection, eligibility and throttling behavior do not change.

## Database Seed Contract

- `Database/dbo/PostDeployment/SeedSettings.sql` continues to connect `Database/Scripts/SeedLinkMessageTemplates.sql`.
- Seed only updates or pastes system/default email invitation.
- User-scoped or custom email templates should not be overwritten.
- SMS default invitation and webhook templates remain unchanged.

## Test Contract

- `Portal.Tests` checks general renderer and flow-specific output for account, link invitation, event notification, recipient confirmation and usage alert.
- Tests should check branding marker, heading/content, CTA/fallback and encoding dynamic values.
- `Portal.UiTests/FB-043-brand-email-templates.cs` checks the UI entry points that initiate the corresponding email flows and uses `UiBrowserLauncher`.
