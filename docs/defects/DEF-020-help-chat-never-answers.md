# DEF-020: The help chat does not answer any question

| Field | Value |
|---|---|
| Status | New |
| Severity (proposed) | 2, High: the feature is unusable (test plan section 8.4) |
| Priority (proposed) | 2, Should Fix. Final priority is set at bug triage |
| Component | Portal, support chat |
| Environment | `https://platform-test.chatby.link` (test), Free plan |
| Found | December 22, 2026 |
| Reproduced | Again on December 22, 2026, at about 17:45 PST |
| Tools | Playwright 1.56.0, Chromium 141, 1920x1080 |
| Test case | TC-58 (AIQO26-740) |
| Reporter | Ray Graves |

## Summary

Every question sent to the help chat ends with "Support chat is temporarily unavailable. Please try again."

## Steps to reproduce

Precondition: signed in to the Portal.

1. Open the help chat in the lower-left corner.
2. Send `What does this page do?`
3. Wait for an answer.

## Expected result

A support answer appears below the question.

Source: `FB-046-support-chat-rag/spec.md`, FR-002. TC-58, step 5.

## Actual result

No answer. The help chat shows "Support chat is temporarily unavailable. Please try again."

## Evidence

Found by an automated check that is no longer in the project. It is kept in Git history: commit `2cdf63d`, `tests/ui/bdd/features/chatby_layout.feature`, scenario **TC-58 Get an answer from the help chat**.

```text
AssertionError: Support chat is temporarily unavailable. Please try again.
assert False
 +  where False = does_answer_appear()
```

## Impact

- Users get no help from the chat.
- The opening text says the chat can create a support ticket. That path is probably blocked too.

## Suggested fix

Check that the Portal can reach the support bot, and check its address, key and model settings (`Bot__BaseUrl`, `Bot__Model`).

## Notes and limits

- Every attempt on December 22, 2026 failed, between about 14:55 and 17:45 PST. Other days were not checked, so this could be a temporary outage.
- Creating a ticket was not tried, because it would send a real email to the helpdesk.
