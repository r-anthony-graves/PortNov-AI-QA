# DEF-005: Create responses return an `http://` address in the `Location` header

| Field | Value |
|---|---|
| Status | New |
| Severity (proposed) | 3, Medium: incorrect response header, with a workaround (use the `id` in the body) |
| Priority (proposed) | 2, Should Fix. Final priority is set at bug triage |
| Component | ChatBy.Link Management API 1.0.0, create responses |
| Environment | `https://platform-test.chatby.link` (test) |
| Found | December 3, 2026 |
| Tools | PowerShell 7, curl |
| Reporter | Ray Graves |

## Summary

A request sent over **HTTPS** to create a template or link returns 201 with a `Location` header that starts with **`http://`**.

## Steps to reproduce

1. Send a valid `POST https://platform-test.chatby.link/api/v1/chat-templates` with an API key.
2. Read the `Location` response header.

## Expected result

`Location: https://platform-test.chatby.link/api/v1/chat-templates/{id}`

## Actual result

`Location: http://platform-test.chatby.link/api/v1/chat-templates/7aed3297-ba0a-4636-b2d1-314626d4b9ab`

Creating a link returns the same kind of `http://` address.

## Evidence

- `results/evidence-20261203-152031.md`: `Location` headers for one template and two links.
- PowerShell's `Invoke-WebRequest` refused to follow the header: `Cannot follow an insecure redirection by default`. In that run the new template's id was lost to the client, and the template had to be found and deleted separately.
- A request without a key to the `http://` address returned `301 Moved Permanently` to `https://`.
- The Swagger sign-in redirect also used an `http://` address.

## Impact

- Clients that follow the header make a first request in clear text. If a client also forwards the `Authorization` header, the API key is exposed on the network before the redirect to HTTPS.
- Security-conscious clients refuse the redirect and can lose track of the resource they just created.

## Suggested fix

Build the address with the original `https` scheme. Behind the nginx proxy, this usually means forwarding `X-Forwarded-Proto` and having the application honour it. Consider adding `Strict-Transport-Security`.

## Notes and limits

- No API key was sent over plain HTTP during testing.
- The cause (proxy settings) is a likely explanation, not confirmed.
- No `Strict-Transport-Security` header was seen on an HTTPS 401 response.
