# DEF-017: The month view shows two events of a busy day instead of three

| Field | Value |
|---|---|
| Status | New |
| Severity (proposed) | 3, Medium: incorrect display; the hidden events open with one click (test plan section 8.4) |
| Priority (proposed) | 3, Fix When Have Time. Final priority is set at bug triage |
| Component | Portal, Calendars, month view |
| Environment | `https://platform-test.chatby.link` (test), Free plan |
| Found | December 22, 2026 |
| Reproduced | Again on December 22, 2026, at about 17:45 PST |
| Tools | Playwright 1.56.0, Chromium 141, 1920x1080 |
| Test case | TC-54 (AIQO26-736) |
| Reporter | Ray Graves |

## Summary

A day with 5 events should show the first 3 and "+2 more". It shows 2 and "+3 more".

## Steps to reproduce

Precondition: signed in to the Portal, with an active calendar that allows 5 events on one day.

1. Add 5 events on the same day.
2. Open the **Calendar** tab in the month view.
3. Look at that day.

## Expected result

3 events and **+2 more**.

Source: `FB-054-calendar-month-view/spec.md`, FR-012. TC-54, step 3.

## Actual result

2 events and **+3 more**. The result was the same at 4 screen sizes. Clicking the label opens the day with all 5 events.

## Evidence

Found by an automated check that is no longer in the project. It is kept in Git history: commit `2cdf63d`, `tests/ui/bdd/features/chatby_calendars.feature`, scenario **TC-54 Show the first three events of a busy day**.

```text
AssertionError: assert '+3 more' == '+2 more'
```

## Impact

- The owner sees less of a busy day than intended. No event is lost.

## Suggested fix

Check the event limit setting of the calendar component. Some versions count the "+N more" line as one of the rows.

## Notes and limits

- The cause above is a guess. The source code was not available.
