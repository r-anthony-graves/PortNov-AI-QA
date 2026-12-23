# DEF-013: The Chat Sessions list does not show when a session started

| Field | Value |
|---|---|
| Status | New |
| Severity (proposed) | 3, Medium: required information is missing from the list (test plan section 8.4) |
| Priority (proposed) | 3, Fix When Have Time. Final priority is set at bug triage |
| Component | Portal, Chat Sessions list |
| Environment | `https://platform-test.chatby.link` (test), Free plan |
| Found | December 22, 2026 |
| Reproduced | Again on December 22, 2026, at about 17:45 PST |
| Tools | Playwright 1.56.0, Chromium 141, 1920x1080 |
| Test case | TC-40 (AIQO26-719) |
| Reporter | Ray Graves |

## Summary

The list must show the started time of each session. It shows only the last activity.

## Steps to reproduce

Precondition: signed in to the Portal, with at least one chat session.

1. Open **Chat Sessions**.
2. Read the column headings.

## Expected result

The list shows both the started time and the last activity time.

Source: `FB-010-session-dashboard/spec.md`, FR-002. TC-40, step 2.

## Actual result

There is no **Started** column.

## Evidence

Found by an automated check that is no longer in the project. It is kept in Git history: commit `2cdf63d`, `tests/ui/bdd/features/chatby_sessions.feature`, scenario **TC-40 See when each session started**.

```text
AssertionError: assert ['Started'] == []
  Left contains one more item: 'Started'
```

## Impact

- An owner cannot see from the list how old a chat is or how long it lasted.

## Suggested fix

Add a **Started** column that uses the same time zone as the last activity.

## Notes and limits

- If the column was removed on purpose, the requirement and TC-40 should be updated instead.
