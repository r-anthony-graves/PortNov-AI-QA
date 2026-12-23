# DEF-004: An empty update removes a chat link's password and open limit

| Field | Value |
|---|---|
| Status | New |
| Severity (proposed) | 2, High: link protection and a limit are removed (test plan section 8.4) |
| Priority (proposed) | 1, Must Fix. Final priority is set at bug triage |
| Component | ChatBy.Link Management API 1.0.0, chat links |
| Environment | `https://platform-test.chatby.link` (test) |
| Found | December 3, 2026 |
| Tools | Postman CLI 1.75.0, PowerShell script `scripts/capture-evidence.ps1` |
| Reporter | Ray Graves |

## Summary

The API accepts an **empty body** when creating or updating a chat link. An empty update returns **200 OK** and **removes the link's password protection, open limit and display name**. An empty create returns **201 Created** and makes an active, reusable link with no password and no open limit. The definition marks `usageMode` (create and update) and `identifierType` (create) as required, and lists 400 for both operations.

## Steps to reproduce

1. Set `apiKey` to a valid management API key.
2. Create a chat template and note its id.
3. Create a link with `identifierType: Random`, `usageMode: Reusable`, `openLimit: 5`, `passwordProtected: true` and a password.
4. Read the link: `passwordProtected` is `true` and `openLimit` is `5`.
5. Send `PUT /api/v1/chat-templates/{templateId}/links/{linkId}` with `Content-Type: application/json` and the body `{}`.
6. Read the link again.
7. Separately, send `POST /api/v1/chat-templates/{templateId}/links` with the body `{}`.
8. Delete the links and the template.

## Expected result

Steps 5 and 7 return 400 with `"code": "validation_failed"`, and the existing link is unchanged.

## Actual result

Step 5 returns 200. The link changes as follows:

| Field | Before | After the empty update |
|---|---|---|
| `passwordProtected` | `true` | **`false`** |
| `openLimit` | `5` | **`null`** |
| `displayName` | `"QA evidence protected link"` | `null` |
| `isActive` | `true` | `true` |

Step 7 returns 201 and creates this link:

| Field | Value |
|---|---|
| `identifierType` | `random` |
| `usageMode` | `reusable` |
| `openLimit` | `null` |
| `passwordProtected` | `false` |
| `isActive` | `true` |

## Evidence

- `results/evidence-20261203-152031.md`: full requests and responses, including the read before and after the empty update.
- `results/full-run-3.log`: the empty create returned 201 and the empty update returned 200, as in the earlier `results/full-run-2.log`.

| Item (evidence run) | Id |
|---|---|
| Template | `7aed3297-ba0a-4636-b2d1-314626d4b9ab` |
| Link created from the empty body | `6b669bf2-07ae-4808-9a29-8b555452eac6` |
| Protected link updated with the empty body | `ca7cfd11-6ee6-481c-96e4-c80408bd48e8` |

All three were deleted after the test (204).

## Impact

- A client bug that sends an empty body silently takes the password off a protected link and removes its open limit, while the link stays active.
- An empty create produces a working link with no protection instead of an error.

## Suggested fix

Reject requests that omit required fields with 400, and leave the link unchanged. Consider whether an update that omits `passwordProtected` or `openLimit` should ever remove them.

## Notes and limits

- Not tested: opening the public link in a browser after the empty update, to confirm no password is asked for.
- Only an empty body `{}` was tried. A valid update that omits only `passwordProtected` or `openLimit` was not tested.
