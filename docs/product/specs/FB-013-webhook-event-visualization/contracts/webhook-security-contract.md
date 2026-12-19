# Contract: Webhook Security And Storage

## Authorization

- Only authenticated Portal users can access webhook settings.
- Users can manage only webhook endpoints/settings for chat templates they own.
- All state-changing actions require antiforgery validation.
- Direct URL access to another owner's template returns non-disclosing failure behavior consistent with existing `ChatsController` ownership rules.

## Protected Secrets

Protected values:

- HMAC secret per endpoint.
- Static custom header values.

Rules:

- Values are protected in DB using application-provided data protection or equivalent reversible protection suitable for outbound sends.
- Raw values are accepted on create/replace only.
- Raw values are never redisplayed after save.
- UI shows masked previews only.
- Logs, delivery attempts, test diagnostics and validation errors must not contain raw values.

## Header Validation

Allowed:

- ordinary custom header names with valid token syntax.

Blocked:

- `Host`
- `Content-Length`
- `Transfer-Encoding`
- `Connection`
- `TE`
- `Trailer`
- `Upgrade`
- `Proxy-Authorization`
- any header name that would override signature/timestamp headers unless explicitly supported by implementation.

## URL Validation

Default production rules:

- URL scheme must be `https`.
- Host must be present and normalized.
- Block loopback, private, link-local, multicast, unspecified, reserved and internal host targets after DNS/IP resolution.
- Block userinfo credentials in URL.
- Block unsafe redirects or re-validate redirect targets before following them.

Local/dev exceptions:

- Allowed only through explicit environment-scoped test/dev behavior.
- Must not be silently enabled for production.
- Must be covered by tests.

## Logging Boundaries

Allowed in logs:

- owner user id;
- chat template id;
- endpoint id;
- event key;
- occurrence key hash/safe key;
- attempt id;
- HTTP status code;
- retry number;
- failure category.

Forbidden in logs:

- full endpoint URL path/query if it may contain secrets;
- raw HMAC secret;
- raw custom header values;
- full JSON payload;
- full response body;
- full collected data JSON;
- public chat link passwords.

## UI Preview Rules

- Endpoint host may be displayed in masked/safe form.
- Response preview is truncated and sanitized.
- Request body preview is omitted or truncated to safe non-sensitive diagnostics.
- Customer PII is not shown in recent attempts unless explicitly part of existing owner-facing session views with owner authorization.
