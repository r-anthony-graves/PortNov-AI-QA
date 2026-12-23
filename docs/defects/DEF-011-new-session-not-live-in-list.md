# DEF-011: A new chat session does not appear in the Chat Sessions list until the page is reloaded

| Field | Value |
|---|---|
| Status | New |
| Severity (proposed) | 3, Medium: incorrect behaviour with a simple workaround, reloading the page (test plan section 8.4) |
| Priority (proposed) | 2, Should Fix. Final priority is set at bug triage |
| Component | Portal, Chat Sessions live updates |
| Environment | `https://platform-test.chatby.link` (test), Free plan |
| Found | December 22, 2026 |
| Reproduced | Again on December 22, 2026, at about 17:45 PST |
| Tools | Playwright 1.56.0, Chromium 141, 1920x1080 |
| Test case | TC-38 (AIQO26-717) |
| Reporter | Ray Graves |

## Summary

The Chat Sessions list should add new sessions by itself. A new session appears only after a reload.

## Steps to reproduce

Precondition: signed in to the Portal, with an active public chat link.

1. Open **Chat Sessions** and leave the page open.
2. In a private window, open the public chat link and enter the chat.
3. Watch the list without reloading it.

## Expected result

The new session appears without a reload, normally within 3 seconds.

Source: `FB-011-hybrid-operator-mode/spec.md`, FR-001 and SC-001. TC-38, step 1.

## Actual result

The session does not appear within 10 seconds. It is there after a reload.

## Evidence

Found by an automated check that is no longer in the project. It is kept in Git history: commit `2cdf63d`, `tests/ui/bdd/features/chatby_sessions.feature`, scenario **TC-38 See a new session in the list without reloading**.

```text
AssertionError: assert False
 +  where False = does_new_session_appear('QA BDD live list', [...])
```

## Impact

- An operator who watches the list misses new clients.

## Suggested fix

Check that the chat site can reach the Portal's internal notification endpoint (FR-001d), and that the Portal then sends the update to the open page.

## Notes and limits

- In an earlier run on the same day a new session was tried 7 more times, each with a 10-second wait. It never appeared live.
- The live connection of this page first drops and then connects another way (see `docs/evidence/chatby-exploratory-notes.md`, observation 5). It is not known whether this is related.
- DEF-012 is the same kind of problem in the other direction. They may share a cause.
