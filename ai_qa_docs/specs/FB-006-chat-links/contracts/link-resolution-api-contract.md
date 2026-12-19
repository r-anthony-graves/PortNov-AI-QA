# API Contract: Link Resolution

## Scope

Portal-hosted API module used by `ChatWebApp` to resolve public chat link status. In FB-006 this module remains inside `Portal`, but contracts/DTOs/services must be independent from MVC/Razor view models so the module can be extracted later.

## Swagger/OpenAPI

- Swagger/OpenAPI is enabled only when `Portal` runs in development mode.
- Documentation must include the link resolution endpoint and response schema.
- Swagger output must not include secrets, password hashes or private settings examples.

## Endpoint

| Route | Method | Auth | Purpose |
|-------|--------|------|---------|
| `/api/chat-links/resolve` | GET | Public | Resolve status for `{serverBaseUrl}/{identifier}` |

## Request

Query parameters:

| Name | Type | Required | Example | Rules |
|------|------|----------|---------|-------|
| `serverBaseUrl` | string | Yes | `https://chatby.link` | Normalized without trailing slash |
| `identifier` | string | Yes | `dfsiw33202ss` | URL-safe identifier |

Example:

```http
GET /api/chat-links/resolve?serverBaseUrl=https%3A%2F%2Fchatby.link&identifier=dfsiw33202ss
```

## Response

`200 OK` for all normal resolution states. Transport/server errors may use 5xx and must be logged.

```json
{
  "status": "ready",
  "publicUrl": "https://chatby.link/dfsiw33202ss",
  "passwordRequired": false,
  "message": "ready"
}
```

Status values:

| Status | Meaning | Open count increment |
|--------|---------|----------------------|
| `ready` | Link exists, active, not over limit, no password required | Yes |
| `passwordRequired` | Link exists and is otherwise reachable, but has password protection | No |
| `inactive` | Link exists but owner disabled it | No |
| `limitReached` | Link exists but single-use/open limit is exhausted | No |
| `notFound` | No matching active server+identifier pair exists, or safe not-found response is required | No |
| `error` | Recoverable resolution failure for ChatWebApp display | No |

## Privacy and Security Rules

- Endpoint does not require Identity login.
- Response must not include owner id, prompt, required fields, password hash/secret, tariff state or private link settings.
- Not-found and unauthorized/private states should be safe for public display.
- API logs include status, server id/hash-safe server key, identifier hash or normalized identifier only if accepted by logging policy; never passwords.

## Module Boundary

Required implementation boundaries:

- DTOs/contracts live separately from MVC view models.
- Resolution service does not depend on Razor views or `ChatsController`.
- API controller delegates to `ILinkResolutionService`.
- `ChatWebApp` consumes only the API contract, not Portal EF models directly.
