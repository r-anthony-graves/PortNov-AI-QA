# DEF-002: Create returns 201 and delete returns 204, but the API definition lists only 200

| Field | Value |
|---|---|
| Status | New |
| Severity (proposed) | 4, Minor: documentation and behaviour disagree (test plan section 8.4) |
| Priority (proposed) | 3, Fix When Have Time. Final priority is set at bug triage |
| Component | ChatBy.Link Management API 1.0.0, chat templates and chat links |
| Environment | `https://platform-test.chatby.link` (test) |
| Found | December 3, 2026 |
| Tools | Postman CLI 1.75.0 |
| Reporter | Ray Graves |

## Summary

Successful create requests return **201 Created** and successful delete requests return **204 No Content**. The API definition (`/swagger/v1/swagger.json`) lists **200** as the only success status for these operations.

## Steps to reproduce

1. Set `apiKey` to a valid management API key.
2. Run the collection **chatby-link-api**.
3. Check the requests in the table below.

## Expected and actual results

| Request | Expected (definition) | Actual |
|---|---|---|
| `POST /api/v1/chat-templates` | 200 | **201 Created** |
| `POST /api/v1/chat-templates/{templateId}/links` | 200 | **201 Created** |
| `DELETE /api/v1/chat-templates/{templateId}/links/{linkId}` | 200 | **204 No Content** |
| `DELETE /api/v1/chat-templates/{templateId}` | 200 | **204 No Content** |

## Evidence

- `results/full-run-2.log`: failures 1, 6, 28 and 29, for example `expected response to have status code 200 but got 201`.
- `results/full-run.log`: template create also returned 201 in the earlier run.
- Test data from run 2: template `6a42d601-c4f6-43d9-8c7d-31a961ac62f0`, link `52915d19-0130-4e16-8769-94e738577f38`. Both were deleted by the run.

## Impact

- A client that treats only 200 as success will read a successful create or delete as a failure. A retried create could then make duplicates.
- A client generated from the definition may not handle 201 or 204.
- Contract tests built from the definition fail.

## Suggested fix

201 and 204 are conventional for create and delete, so the likely fix is to document them in the API definition and update the Postman tests. If 200 is intended, change the API.

## Notes and limits

- Only the four operations above were seen to differ. Update, activate, deactivate and regenerate returned 200 in run 2.
