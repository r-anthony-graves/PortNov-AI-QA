# DEF-003: Chat template validation errors have no `code` field

| Field | Value |
|---|---|
| Status | New |
| Severity (proposed) | 3, Medium: incorrect error response, with a workaround (use the HTTP status) |
| Priority (proposed) | 3, Fix When Have Time. Final priority is set at bug triage |
| Component | ChatBy.Link Management API 1.0.0, chat template validation |
| Environment | `https://platform-test.chatby.link` (test) |
| Found | December 3, 2026 |
| Tools | Postman CLI 1.75.0 |
| Reporter | Ray Graves |

## Summary

When a chat template is created or updated without its required fields, the API correctly returns **400**, but the response body has no `code` field. The definition's 400 example shows `"code": "validation_failed"`.

## Steps to reproduce

1. Set `apiKey` to a valid management API key.
2. Send `POST /api/v1/chat-templates` with `Content-Type: application/json` and the body `{}`.
3. Read the response body.
4. Repeat with `PUT /api/v1/chat-templates/{templateId}` and the body `{}`, using a template you own.

The definition marks `title`, `dialogInitiator` and `systemPrompt` as required for both.

## Expected result (from the definition's example)

```json
{
  "type": "about:blank",
  "title": "Request validation failed.",
  "status": 400,
  "code": "validation_failed",
  "correlationId": "00-safe-correlation-id"
}
```

## Actual result

| Check | `POST` | `PUT` |
|---|---|---|
| HTTP status is 400 | Pass | Pass |
| `Content-Type` is `application/problem+json` | Pass | Pass |
| Body `status` is 400 | Pass | Pass |
| Body `code` is present | **Fail** (missing) | **Fail** (missing) |

Response body for `POST` (the `PUT` body is the same apart from `traceId`):

```json
{
  "type": "https://tools.ietf.org/html/rfc9110#section-15.5.1",
  "title": "One or more validation errors occurred.",
  "status": 400,
  "errors": {
    "Title": [
      "The Title field is required.",
      "The field Title must be a string with a minimum length of 1 and a maximum length of 160."
    ],
    "SystemPrompt": [
      "The SystemPrompt field is required.",
      "The field SystemPrompt must be a string or array type with a minimum length of '1'."
    ]
  },
  "traceId": "00-8ef10bdf2e88f83086acaf4b0f84323c-f2a45cecf734d956-00"
}
```

The body has neither `code` nor `correlationId`. It also reports no error for `dialogInitiator`, which the definition marks as required.

Full requests and responses: `results/evidence-20261203-152031.md`.

## Evidence

`results/full-run-2.log`, failures 2 to 5, requests **Create chat template without required fields** and **Update chat template without required fields**:

```text
error follows the problem+json contract: expected undefined to be a string
error code is validation_failed: expected undefined to deeply equal 'validation_failed'
```

The create request also failed the same way in `results/full-run.log`.

## Impact

A client cannot identify a validation failure by `code`, although the other error responses seen in these runs (401) include one.

## Suggested fix

Return `"code": "validation_failed"` and a `correlationId` on validation errors, or change the definition to describe the real body.

## Notes and limits

- Whether `dialogInitiator` is rejected when it is the only missing field was not tested.
- Only an empty body `{}` was tried.
- The definition shows the code in an example only; no response schema for this error was found.
