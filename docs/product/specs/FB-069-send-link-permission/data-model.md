# Data Model: Permission checkbox for Send Link

## SendLinkRequestViewModel

Existing model: `Portal/Models/LinkMessages/LinkMessageViewModels.cs`

New/updated fields:

| Field | Type | Source | Validation |
|---|---|---|---|
| `ContactPermissionAcknowledged` | `bool` | Posted checkbox from `Send Link` modal | Must be `true` for POST `/Chats/{id}/Links/{linkId}/Send`; missing/false blocks before provider/quota and before send attempt persistence. |
| `ContactPermissionUserEmail` | `string?` | Server-populated from authenticated Portal user, not rendered as form input | Max 320, stored only after valid acknowledgement. |
| `ContactPermissionIpAddress` | `string?` | Server-populated from `HttpContext.Connection.RemoteIpAddress` / configured forwarded-header result, not rendered as form input | Max 64. Do not log raw value. |
| `ContactPermissionUserAgent` | `string?` | Server-populated from `Request.Headers.UserAgent`, not rendered as form input | Max 512. Do not log raw value. |

Server-stamped constants:

| Value | Source | Notes |
|---|---|---|
| `ContactPermissionText` | server-side constant/resource | Exact current text: `I have permission to contact this recipient`. |
| `ContactPermissionVersion` | server-side constant | Initial value: `send-link-permission-v1`; increment only when legal/UI wording materially changes. |

Rules:

- Client posts only the boolean acknowledgement.
- Controller/service overwrites server-derived audit fields after model binding.
- Server must not trust text/version/IP/User-Agent/email if they appear in a malicious posted payload.

## LinkSendAttempt

Existing entity/table: `Portal/Models/LinkMessages/LinkMessageTemplateModels.cs`, `Database/dbo/Tables/LinkSendAttempts.sql`

New nullable audit fields:

| Field / Column | Type | Required for new provider/quota-processed attempts | Legacy rows |
|---|---|---:|---|
| `ContactPermissionConfirmedUtc` | `DateTime?` / `DATETIME2(7) NULL` | Yes | `NULL` |
| `ContactPermissionText` | `string?` / `NVARCHAR(300) NULL` | Yes | `NULL` |
| `ContactPermissionVersion` | `string?` / `NVARCHAR(40) NULL` | Yes | `NULL` |
| `ContactPermissionUserEmail` | `string?` / `NVARCHAR(320) NULL` | Yes | `NULL` |
| `ContactPermissionIpAddress` | `string?` / `NVARCHAR(64) NULL` | Yes | `NULL` |
| `ContactPermissionUserAgent` | `string?` / `NVARCHAR(512) NULL` | Yes | `NULL` |

Relationships:

- No new tables or FKs.
- Audit fields belong to the same `LinkSendAttempt` as provider/quota/recipient metadata.
- Existing indexes stay unchanged unless planning/reporting later needs audit queries.

Validation:

- `ContactPermissionConfirmedUtc` is set from server UTC clock when a valid acknowledgement is accepted for a send attempt.
- `ContactPermissionText` and `ContactPermissionVersion` are server-stamped and not client-supplied.
- Audit fields are populated for attempts that proceed past permission validation, including provider accepted, provider failed, quota blocked, transport disabled after acknowledgement, and validation failures after acknowledgement.
- Missing acknowledgement creates no `LinkSendAttempt` and persists no recipient PII.

State transitions:

```text
Modal opened
  -> checkbox unchecked, Send disabled
  -> checkbox checked, Send enabled if other existing validation allows
  -> POST submitted
      -> acknowledgement false/missing: no attempt, ValidationFailed response
      -> acknowledgement true: create/update LinkSendAttempt with audit fields
          -> existing statuses: Pending, ProviderAccepted, ProviderFailed, QuotaBlocked, ValidationFailed, TransportDisabled
```

Data retention/backfill:

- No backfill for existing `LinkSendAttempts`; old rows remain `NULL`.
- No destructive data changes.
- Audit fields are PII-adjacent and should follow existing `LinkSendAttempt` retention/history behavior.
