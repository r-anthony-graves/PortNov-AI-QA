# DEF-010: The public chat accepts a message of 2001 characters

| Field | Value |
|---|---|
| Status | New |
| Severity (proposed) | 2, High: a limit is not enforced (test plan section 8.4) |
| Priority (proposed) | 2, Should Fix. Final priority is set at bug triage |
| Component | Public chat (ChatWebApp), messages |
| Environment | `https://platform-test.chatby.link` (test), Free plan |
| Found | December 22, 2026 |
| Reproduced | Again on December 22, 2026, at about 17:45 PST |
| Tools | Playwright 1.56.0, Chromium 141, 1920x1080 |
| Test case | TC-28 (AIQO26-707) |
| Reporter | Ray Graves |

## Summary

The documented maximum message length is 2000 characters. The public chat accepts a message of 2001 characters, and the assistant answers it.

## Steps to reproduce

Precondition: an active public chat link. One message of the monthly limit is used.

1. Open the public chat link in a private window and enter the chat.
2. Send a message of exactly 2001 characters.
3. Wait for an answer.

## Expected result

The message is refused with a clear error, and the assistant does not answer.

Source: `FB-007-basic-chatwebapp/spec.md`, FR-009, and `data-model.md`: `ChatMessage.MaxLength` is 2000.

## Actual result

The message is accepted and the assistant answers it.

## Evidence

Found by an automated check that is no longer in the project. It is kept in Git history: commit `2cdf63d`, `tests/ui/bdd/features/chatby_public_chat.feature`, scenario **TC-28 Reject a message of 2001 characters**.

```text
A reply appeared, although none was expected:
assert not True
 +  where True = does_reply_appear()
```

## Impact

- Longer messages cost more AI processing than planned.
- The site is public, so anyone with a link can send them.

## Suggested fix

Check the length on the server against `ChatMessage.MaxLength`, and show the limit in the message box.

## Notes and limits

- The limit is a database setting. If it is set higher on the test site, this is not a defect. Please confirm the value first.
- The real upper limit was not searched for, to save the monthly message allowance.
