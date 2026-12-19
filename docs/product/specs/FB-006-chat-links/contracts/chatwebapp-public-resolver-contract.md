# ChatWebApp Contract: Public Link Resolver

## Scope

Minimal public resolver page/handler for FB-006. It exists only to make link management testable end-to-end before FB-007 full chat UI.

## Public Route

| Route | Method | Audience | Expected Result |
|-------|--------|----------|-----------------|
| `/{identifier}` | GET | End client/tester | Resolve current request server base URL + identifier and render safe status |

`ChatWebApp` derives `serverBaseUrl` from the incoming request scheme/host and sends it with `identifier` to Portal link resolution API.

## States

| API Status | ChatWebApp Display |
|------------|--------------------|
| `ready` | Safe ready/placeholder state for future chat entry |
| `passwordRequired` | Password-required placeholder; no password entry in FB-006 |
| `inactive` | Link unavailable message |
| `limitReached` | Link no longer available message |
| `notFound` | Generic not found/unavailable message |
| `error` | Generic temporary error message |

## Rules

- No registration or login required for end client.
- No full chat UI, messages, AI orchestration, transcript, upload or session creation.
- No password validation in FB-006.
- Page must not expose Portal owner data, prompt, required fields or private settings.
- Errors must be logged without secrets or PII.
