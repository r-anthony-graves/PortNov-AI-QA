# Data Model: Branded email templates

No new EF entities, Database tables and schema changes are required. Below is a conceptual model that should guide the implementation of renderer and tests.

## BrandedEmailMessage

**Appointment**: Input model of the general email shell.

**Field**:
- `Subject`: Theme bar, delivery service used; must not contain HTML.
- `Preheader`: Short preview text for email clients.
- `Heading`: The main title of the letter.
- `IntroHtml`: secure HTML content area with paragraphs and inline accents.
- `PrimaryActionText`: Optional CTA text.
- `PrimaryActionUrl`: Optional absolute URL for CTA.
- `FallbackLabel`: A fallback block signature, such as "Copy this link".
- `FallbackValue`: URL, code or other fallback text.
- `SecondaryNoteHtml`: Optional Additional Message.
- `SecurityNoteHtml`: Optional security note.
- `FooterText`: footer copy with Product.Name branding.

**Validation/Invariants**:
- `Subject`, `Heading` and content area are not empty.
- All dynamic values must have HTML-encoded prior to entering output.
- `PrimaryActionUrl` and the fallback URL should keep the original value, but output encoded.
- Renderer does not add `<script>`, external CSS or remote assets.

## AccountEmailTemplate

**Appointment**: account confirmation and forgot password emails.

**Field**:
- `Kind`: `EmailConfirmation` or `PasswordReset`.
- `ActionUrl`: confirmation/reset URL.
- `RecipientEmail`: Only the delivery layer is used, not mandatory in the body.
- `ExpiresOrSecurityNote`: text about security and unexpected query.

**Validation/Invariants**:
- Token remains a part of the URL only in body, not in logs.
- Forgot password flow stores an existing behavior in which an unknown email is not disclosed to the user.

## LinkInvitationEmailTemplate

**Appointment**: `Default email invitation` for send-link/chat invitation.

**Existing sources**:
- Runtime constants in `Portal/Services/LinkMessages/LinkMessageTemplateService.cs`.
- Seed script `Database/Scripts/SeedLinkMessageTemplates.sql`.
- Runtime render in `Portal/Services/LinkMessages/LinkMessageRenderer.cs`.

**Field**:
- `Name`: `Default email invitation`.
- `Subject`: system default subject.
- `Body`: branded HTML body with placeholders.
- `Transport`: email.
- `Scope`: system/default or user custom.

**Placeholders**:
- Required: `{{link_url}}`.
- Supported: `{{chat_title}}`, `{{recipient}}`.

**Validation/Invariants**:
- The System/default body always contains `{{link_url}}`.
- User custom templates are not overwritten by an automatic update.
- Placeholder renderer continues to code dynamic values.

## EventNotificationEmailTemplate

**Appointment**: Default email notifications for chat events.

**Existing sources**:
- Generated defaults in `Portal/Services/EventNotifications/EventNotificationSettingsService.cs`.
- Render/sanitization in `Portal/Services/EventNotifications/EventTemplateRenderer.cs`.
- Saved settings in `ChatTemplateEventNotificationSetting`.

**Field**:
- `EventType`: event key.
- `SubjectTemplate`: default or custom theme.
- `BodyTemplate`: branded default body or user body.
- `IsEnabled`: Notice configuration status.

**Validation/Invariants**:
- Default/generated bodies use branded layout.
- Saved user bodies do not change without explicit user action.
- Unsupported placeholders do not pass validation.
- Rendered dynamic values remain HTML-encoded.

## EventRecipientConfirmationEmail

**Appointment**: Email with confirmation code to subscribe to event notifications.

**Field**:
- `RawCode`: One-time code displayed to the user.
- `ExpiresAt`: 15 minutes from creation.
- `RecipientEmail`: delivery target.

**Validation/Invariants**:
- Raw code is not stored or logged beyond the current confirmed flow logic.
- Body uses branded shell and clearly shows expiry.

## UsageLimitEmail

**Appointment**: notification of reaching the usage limit.

**Field**:
- `PlanName`.
- `LimitName`.
- `Consumed`.
- `Limit`.
- `PeriodLabel`.
- `UsageUrl`.
- `RecipientEmail`.

**Validation/Invariants**:
- Body uses branded shell.
- Existing quota calculation, throttling/deduplication and recipient selection are unchanged.
- Preview/log messages do not disclose sensitive data.

## State Transitions

- `LinkInvitationEmailTemplate`: missing system default -> seed inserts branded default; existing system default -> implementation may update only system/default content; user custom -> unchanged.
- `EventNotificationEmailTemplate`: no saved setting -> generated branded default; saved custom setting -> render current saved body.
- `EventRecipientConfirmationEmail`: pending code -> branded confirmation email sent -> confirmed or expired according to existing logic.
- `UsageLimitEmail`: limit reached -> branded alert sent or skipped under existing throttling/eligibility rules.
