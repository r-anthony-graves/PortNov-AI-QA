# MVC/UI Contract: Chat Links Tab

## Scope

Portal UI for managing multiple chat links inside an existing chat template edit page. This contract does not describe full public chat UI or password entry.

## Routes

| Route | Method | Auth | Purpose |
|-------|--------|------|---------|
| `/Chats/Edit/{id}` | GET | Authenticated owner | Shows existing chat template editor with `Links` tab |
| `/Chats/Edit/{id}` | POST | Authenticated owner + antiforgery | Saves existing FB-005 template fields |
| `/Chats/{templateId}/Links/Create` | POST | Authenticated owner + antiforgery | Creates random or custom link for template |
| `/Chats/{templateId}/Links/{linkId}/Update` | POST | Authenticated owner + antiforgery | Updates link settings |
| `/Chats/{templateId}/Links/{linkId}/Deactivate` | POST | Authenticated owner + antiforgery | Deactivates link |
| `/Chats/{templateId}/Links/{linkId}/Activate` | POST | Authenticated owner + antiforgery | Reactivates link if allowed |
| `/Chats/{templateId}/Links/{linkId}/Regenerate` | POST | Authenticated owner + antiforgery | Regenerates random identifier; custom regeneration requires explicit custom input |

## Links Tab Fields

### Create/Edit Link

| Field | UI Type | Required | Validation |
|-------|---------|----------|------------|
| ServerBaseUrlId | Dropdown | Yes | Active database-backed server; default `https://chatby.link` selected |
| DisplayName | Text input | No | Max 160 chars |
| IdentifierType | Segmented/select | Yes | Random or Custom |
| Identifier | Text input | Required for Custom | URL-safe, length bounds, reserved values, unique per server |
| UsageMode | Select/radio | Yes | Reusable or SingleUse |
| OpenLimit | Number input | No | Positive int; empty means no numeric limit unless SingleUse |
| PasswordProtected | Checkbox/toggle | Yes | Enables password fields |
| Password | Password input | Required when enabling protection | Not displayed after save |
| IsActive | Checkbox/toggle or row action | Yes | Deactivation does not delete link |

## List Columns

| Column | Content |
|--------|---------|
| Name | Display name or identifier |
| Public URL | `{serverBaseUrl}/{identifier}` with copy action |
| Mode | Random/Custom and Reusable/SingleUse |
| Access | Active, inactive, limit reached, password protected |
| Opens | OpenCount / OpenLimit |
| Updated | UpdatedUtc |
| Actions | Edit, activate/deactivate, regenerate/copy |

## UX States

- Empty state: no links yet, primary action creates first random link.
- Validation failure: inline errors, entered values preserved.
- Custom unavailable: Free/Basic users see disabled custom identifier state with clear message.
- Password saved: show protected state, never show previous password.
- Limit reached: row remains visible; activation disabled or clearly blocked until settings change.

## Security

- All actions require authenticated Identity user.
- Ownership is checked by template owner and link owner.
- Unauthorized direct URLs return not found or access denied without exposing link details.
- POST actions use antiforgery tokens and server-side validation.
