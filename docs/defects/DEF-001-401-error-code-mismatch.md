# DEF-001: 401 responses return error code `api_key_invalid`, but the API definition shows `unauthorized`

| Field | Value |
|---|---|
| Status | New |
| Severity (proposed) | 4, Minor: documentation and behaviour disagree (test plan section 8.4) |
| Priority (proposed) | 3, Fix When Have Time. Final priority is set at bug triage |
| Component | ChatBy.Link Management API 1.0.0, authentication errors |
| Environment | `https://platform-test.chatby.link` (test) |
| Found | December 3, 2026 |
| Tools | Postman CLI 1.75.0, curl |
| Reporter | Ray Graves |

## Summary

When the API key is missing or invalid, the API returns HTTP 401 with `"code": "api_key_invalid"`. The published API definition (`/swagger/v1/swagger.json`) shows `"code": "unauthorized"` in its 401 example for all 17 operations. A client or test written from the definition does not recognise the real error.

## Steps to reproduce

1. Send a request without an `Authorization` header:

   ```powershell
   curl.exe -i "https://platform-test.chatby.link/api/v1/chat-templates" -H "Accept: application/json"
   ```

2. Read the `code` field in the response body.
3. Compare it with the 401 example for `GET /api/v1/chat-templates` in Swagger.

The same failure appears in the Postman collection, folder **Negative checks**, request **Missing API key is rejected**:

```text
AssertionError  error code is unauthorized
expected 'api_key_invalid' to deeply equal 'unauthorized'
```

## Expected result (from the API definition)

HTTP 401, `Content-Type: application/problem+json`, with a body like this example:

```json
{
  "type": "about:blank",
  "title": "API key is missing, malformed, revoked, or its account is unavailable.",
  "status": 401,
  "code": "unauthorized",
  "correlationId": "00-safe-correlation-id"
}
```

## Actual result

HTTP 401, `Content-Type: application/problem+json`:

```json
{
  "type": "https://chatby.link/problems/api-key-invalid",
  "title": "Unauthorized",
  "status": 401,
  "instance": "/api/v1/chat-templates",
  "code": "api_key_invalid",
  "message": "The API key is invalid or unavailable.",
  "correlationId": "0HNQD0T2DSSRR:00000001"
}
```

| Field | Definition example | Actual |
|---|---|---|
| `code` | `unauthorized` | `api_key_invalid` |
| `type` | `about:blank` | `https://chatby.link/problems/api-key-invalid` |
| `title` | Long description of the cause | `Unauthorized` |
| `instance`, `message` | Not shown | Present |

## Evidence

All requests were sent on December 3, 2026, at about 20:50 GMT. The invalid keys were made up for this test.

| Case | Request | Status | `code` | `correlationId` |
|---|---|---|---|---|
| No key | `GET /api/v1/chat-templates` | 401 | `api_key_invalid` | `0HNQD0T2DSSRR:00000001` |
| Malformed key | `GET /api/v1/chat-templates` | 401 | `api_key_invalid` | `0HNQD0T2DSSRS:00000001` |
| Correct format, made-up key | `GET /api/v1/chat-templates` | 401 | `api_key_invalid` | `0HNQD0T2DSSRT:00000001` |
| No key | `GET /api/v1/chat-sessions` | 401 | `api_key_invalid` | `0HNQD0T2DSSRU:00000001` |

### Full run of all operations without a key

Later on December 3, 2026, the collection folder **Negative checks** was run against all 17 operations without a key. Log: `results/negative-checks.log`.

| Section | Operations | Returned 401 | Returned `api_key_invalid` instead of `unauthorized` |
|---|---|---|---|
| ChatTemplates | 5 | 5 | 5 |
| ChatLinks | 8 | 8 | 8 |
| ChatSessions | 4 | 4 | 4 |
| **Total** | **17** | **17** | **17** |

68 assertions ran: 51 passed and 17 failed, all on the error code.

## Impact

- A client that branches on `code == "unauthorized"` will not detect an authentication failure by that field. The HTTP status 401 is still correct.
- Contract tests built from the definition fail.

## Suggested fix

The team should decide which value is intended:

- **If `api_key_invalid` is correct:** update the 401 examples in the API definition for all 17 operations, then update the Postman test.
- **If `unauthorized` is correct:** change the API response.

If the definition is meant to be the binding contract, consider raising severity to 3, Medium.

## Notes and limits

- The definition gives the code only in examples. No response schema or list of allowed `code` values was found for these errors.
- All 17 operations were tested without a key. Not tested: a revoked key and an unavailable account. Malformed and made-up keys were tried on one operation only.
- Separate observation: no `WWW-Authenticate` header was seen on these 401 responses. HTTP semantics (RFC 9110, section 15.5.2) require one. Log it separately if the team wants it tracked.
