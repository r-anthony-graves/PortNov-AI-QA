# DEF-012: A visitor does not see an operator message until they reload the chat

| Field | Value |
|---|---|
| Status | New |
| Severity (proposed) | 2, High: the client does not get the operator's answer, so the chat stalls (test plan section 8.4) |
| Priority (proposed) | 2, Should Fix. Final priority is set at bug triage |
| Component | Public chat (ChatWebApp), operator mode |
| Environment | `https://platform-test.chatby.link` (test), Free plan |
| Found | December 22, 2026 |
| Reproduced | Again on December 22, 2026, at about 17:45 PST |
| Tools | Playwright 1.56.0, Chromium 141, 1920x1080 |
| Test case | TC-38 (AIQO26-717) |
| Reporter | Ray Graves |

## Summary

When an operator pauses the bot and writes to the client, the message does not appear on the client's open chat page. It appears only after the client reloads.

## Steps to reproduce

Precondition: signed in to the Portal, with an active public chat link.

1. In a private window, open the public chat link and enter the chat.
2. In the Portal, open **Chat Sessions** and open that session.
3. Click **Pause bot**.
4. Write `Operator line 1` and send it. The Portal says "Message sent."
5. Watch the client's page without reloading it.

## Expected result

The message appears on the client's page without a reload, normally within 3 seconds.

Source: `FB-011-hybrid-operator-mode/spec.md`, FR-007 and SC-001.

## Actual result

The message does not appear within 10 seconds. After a reload it is shown with the sender **Operator**, so it was saved correctly.

## Evidence

Found by an automated check that is no longer in the project. It is kept in Git history: commit `2cdf63d`, `tests/ui/bdd/features/chatby_sessions.feature`, scenario **TC-38 Show an operator message to the visitor without reloading**.

```text
AssertionError: assert False
 +  where False = does_text_appear('Operator line 1')
```

## Impact

- The bot is paused, so the client sees no answer at all and may leave.
- The operator sees "Message sent." and does not know that the client cannot see it.

## Suggested fix

Check the live connection of the chat page, and the Portal's call to the chat site that should trigger the update.

## Notes and limits

- In an earlier run on the same day an operator message was tried 7 more times, each with a 10-second wait. It never appeared live.
- The live connection of the chat page was seen to fail. The server side was not visible.
- See also DEF-011.
