# Security and Limits Contract: Dialog Export

## Authorization

- All routes require authenticated ASP.NET Core Identity user.
- Export data is scoped by `ChatSession.OwnerUserId == currentUserId`.
- Direct URL/form tampering with user id, owner id, session ids, template ids, page size or format must not expose cross-owner sessions.
- Anonymous requests follow existing Identity challenge behavior.

## Entitlement

- Capability key: `DialogExport`.
- Seed values:
  - Free: disabled
  - Basic: enabled
  - Gold: enabled
- Download is blocked before file generation when capability is disabled.
- UI must show a clear disabled/upgrade state for disabled users.

## Limit

- System limit key: `DialogExport.MaxSessions`.
- Seed value: `100`.
- Unit: `sessions`.
- Export requests with more than 100 matching sessions are rejected before file generation.
- Empty result sets are rejected before file generation.

## Antiforgery and Validation

- Download action uses POST with antiforgery token.
- Server validates all form/query values; client-side validation is helper only.
- Unsupported formats are rejected.
- `From` > `To` is rejected.
- `From`/`To` are UTC calendar dates and `To` includes the whole selected UTC day.

## Logging

Allowed in logs:

- event name;
- current user id;
- selected format;
- sanitized filter summary without raw search text;
- result count;
- failure category;
- request/correlation id.

Forbidden in logs:

- transcript body;
- collected business JSON values;
- raw search text;
- session token hashes;
- attachment content;
- stored object keys;
- secrets/passwords/provider credentials.

## Filenames

- Use fixed prefix `dialog-export`.
- Include UTC generation timestamp.
- Do not include raw user input, template names, search text, email, customer names or unsafe characters.

Examples:

- `dialog-export-20260518T120000Z.json`
- `dialog-export-20260518T120000Z.zip`
- `dialog-export-20260518T120000Z.xlsx`
- `dialog-export-20260518T120000Z.pdf`

## Failure Behavior

- Entitlement disabled: redirect/page state with safe warning.
- Empty result: warning, no file.
- More than 100 sessions: warning, no file.
- Generation exception: safe error notification and PII-safe Serilog event.
- Cross-owner/tampered request: no data disclosure; safe rejection or empty owner-scoped result.
